#include "udpmanager.h"
#include <QDebug>

UDPManager::UDPManager(QObject *parent) : QThread(parent)
{
}

void UDPManager::run() {
    exec();
}

void UDPManager::bindSocket(quint16 port) {
    if (!m_socket) {
        m_socket = new QUdpSocket;
        connect(m_socket, &QUdpSocket::readyRead, this, &UDPManager::onReadyRead);
    }
    if (!m_socket->bind(QHostAddress::Any, port))
        qDebug() << "Failed to bind UDP socket on port:" << port;
    else
        qDebug() << "UDP socket bound on port:" << port;
}

void UDPManager::setPeer(const QString &host, quint16 port) {
    m_peerAddress = QHostAddress(host);
    m_peerPort = port;

}

void UDPManager::sendData(const QByteArray &data) {
    if (m_socket && !m_peerAddress.isNull()) {
        m_socket->writeDatagram(data, m_peerAddress, m_peerPort);
    }
    
}

void UDPManager::onReadyRead() {
    while (m_socket && m_socket->hasPendingDatagrams()) {
        QByteArray buffer;
        buffer.resize(int(m_socket->pendingDatagramSize()));
        m_socket->readDatagram(buffer.data(), buffer.size());
        emit dataReceived(buffer);
    }
}
