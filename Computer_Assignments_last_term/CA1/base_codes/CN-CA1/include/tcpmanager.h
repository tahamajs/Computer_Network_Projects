#ifndef TCPMANAGER_H
#define TCPMANAGER_H

#include <QTcpServer>
#include <QTcpSocket>
#include <QThread>

class TCPManager : public QThread
{
    Q_OBJECT
public:
    explicit TCPManager(QObject *parent = nullptr);
    void run() override;
    
    void startServer(quint16 port);
    void connectToServer(const QString &host, quint16 port);
    void sendData(const QByteArray &data);

signals:
    void dataReceived(const QByteArray &data);

private slots:
    void onNewConnection();
    void onReadyRead();
    void onDisconnected();

private:
    QTcpServer *m_server = nullptr;
    QTcpSocket *m_clientSocket = nullptr;
    QList<QTcpSocket*> m_clients;
};

#endif // TCPMANAGER_H
