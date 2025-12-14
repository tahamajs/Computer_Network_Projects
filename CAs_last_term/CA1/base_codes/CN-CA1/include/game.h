#ifndef GAME_H
#define GAME_H

#include <QObject>
#include <QTimer>
#include <QList>
#include <QPointer>
#include <QJsonObject>
#include <QJsonDocument>
#include <QJsonArray>
#include <QPointF>
#include "gameview.h"
#include "hud.h"
#include "player.h"
#include "tcpmanager.h"
#include "udpmanager.h"

class MapLoader;

class Game : public QObject {
    Q_OBJECT
public:
    explicit Game(int selectedPlayer, const QString &protocol, QObject *parent = nullptr);
    ~Game();

    void start();
    void setNetworkManager(QObject *manager);
    void broadcastGameState();

signals:
    void bombPlaced(int playerId);
    void playerMoved(int playerId, const QPointF &newPos);
    void playerDamaged(int playerId, int damage);

public slots:
    void update();
    void handleNetworkData(const QByteArray &data);
    void placeBomb(int playerId);
private slots:
    void onBombPlaced(int playerId);
    void onDamageTaken(int playerId, int damage);

private:
    void connectGameTimer();
    void loadMap();
    void setFocusOnPlayer();
    void updatePlayerState(int playerId, const QString &action, const QJsonObject &data);
    void reconcileGameState(const QJsonObject &stateData);
    void sendPlayerData(int playerId, const QString &action);
    QJsonArray getBlocksData();
    void broadcastFullState();
    QJsonArray getGameObjectsData();
    void updateBreakableBlocksFromData(const QJsonArray &blocksArray);
    QJsonArray getBreakableBlocksData();
    QGraphicsItem* findBlockAtPosition(qreal x, qreal y, const QString &type);

    
    GameView *m_gameView;
    QTimer *gameTimer;
    QTimer *networkUpdateTimer;
    MapLoader *mapLoader;
    HUD *hud;
    QList<QPointer<Player>> players;
    int selectedPlayer;
    QString protocol;
    QTimer *fullStateTimer;  

    QObject *networkManager;
    
    friend class MapLoader;
};

#endif 
