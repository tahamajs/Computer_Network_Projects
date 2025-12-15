#include "../include/tcpmanager.h"
#include <QTcpSocket>
#include <QDebug>

TCPManager::TCPManager(QObject *parent) : QThread(parent)
{
}

void TCPManager::run() {
    exec(); 
}

void TCPManager::startServer(quint16 port) {
    if (!m_server) {
        m_server = new QTcpServer;
        connect(m_server, &QTcpServer::newConnection, this, &TCPManager::onNewConnection);
    }
    if (!m_server->listen(QHostAddress::Any, port))
        qDebug() << "Server could not start on port:" << port;
    else
        qDebug() << "Server started on port:" << port;


}

void TCPManager::connectToServer(const QString &host, quint16 port) {
    if (!m_clientSocket) {
        m_clientSocket = new QTcpSocket;
        connect(m_clientSocket, &QTcpSocket::readyRead, this, &TCPManager::onReadyRead);
        connect(m_clientSocket, &QTcpSocket::disconnected, this, &TCPManager::onDisconnected);
    }
    m_clientSocket->connectToHost(host, port);
}

void TCPManager::sendData(const QByteArray &data) {
    if (m_clientSocket && m_clientSocket->state() == QAbstractSocket::ConnectedState) {
        m_clientSocket->write(data);
    }
    for (QTcpSocket *client : m_clients) {
        if (client->state() == QAbstractSocket::ConnectedState) {
            client->write(data);
        }
    }
}

void TCPManager::onNewConnection() {


    QTcpSocket *client = m_server->nextPendingConnection();
    connect(client, &QTcpSocket::readyRead, this, &TCPManager::onReadyRead);
    connect(client, &QTcpSocket::disconnected, this, &TCPManager::onDisconnected);
    m_clients.append(client);
    qDebug() << "New TCP client connected.";

}

void TCPManager::onReadyRead() {
    QTcpSocket *socket = qobject_cast<QTcpSocket*>(sender());
    if (socket) {
        QByteArray data = socket->readAll();
        emit dataReceived(data);
    }


}

void TCPManager::onDisconnected() {

    
    QTcpSocket *socket = qobject_cast<QTcpSocket*>(sender());
    if (socket) {
        m_clients.removeAll(socket);
        socket->deleteLater();
        qDebug() << "TCP client disconnected.";
    }
}
