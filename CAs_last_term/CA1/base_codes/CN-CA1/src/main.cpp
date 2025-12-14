#include <QApplication>
#include "../include/game.h"
#include "../include/settingsdialog.h"
#include "../include/tcpmanager.h"
#include "../include/udpmanager.h"
#include <iostream>


int main(int argc, char *argv[])
{
    QApplication app(argc, argv);

    SettingsDialog settingsDialog;
    if (settingsDialog.exec() == QDialog::Accepted) {
        int selectedPlayer = settingsDialog.getSelectedPlayer();
        QString selectedProtocol = settingsDialog.getSelectedProtocol();

        Game game(selectedPlayer, selectedProtocol);

        if (selectedProtocol == "TCP") {
            TCPManager *tcpManager = new TCPManager;
            if (selectedPlayer == 1) {
                tcpManager->startServer(1234);

            } else {
                tcpManager->connectToServer("192.168.247.201", 1234);
            }
            
            QObject::connect(tcpManager, &TCPManager::dataReceived,
                             &game, &Game::handleNetworkData);
            tcpManager->start();
            
            game.setNetworkManager(tcpManager);
        } else { 
            UDPManager *udpManager = new UDPManager;
            if (selectedPlayer == 1) {
                udpManager->bindSocket(1233);
                udpManager->setPeer("192.168.247.26", 1236);

            } else {
                udpManager->bindSocket(1236); 
                udpManager->setPeer("192.168.247.201", 1233);
            }
            QObject::connect(udpManager, &UDPManager::dataReceived,
                             &game, &Game::handleNetworkData);
            udpManager->start();
            game.setNetworkManager(udpManager);
        }
        std::cout << "Connected to server" << std::endl;

        game.start();
        return app.exec();
    }
    return 0;
}
