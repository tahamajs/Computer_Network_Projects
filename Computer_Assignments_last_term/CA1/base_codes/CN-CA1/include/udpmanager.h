#ifndef UDPMANAGER_H
#define UDPMANAGER_H

#include <QThread>
#include <QUdpSocket>
#include <QHostAddress>

class UDPManager : public QThread
{
    Q_OBJECT
public:
    explicit UDPManager(QObject *parent = nullptr);
    void run() override;
    
    void bindSocket(quint16 port);
    void setPeer(const QString &host, quint16 port);
    void sendData(const QByteArray &data);

signals:
    void dataReceived(const QByteArray &data);

private slots:
    void onReadyRead();

private:
    QUdpSocket *m_socket = nullptr;
    QHostAddress m_peerAddress;
    quint16 m_peerPort = 0;
};

#endif // UDPMANAGER_H
