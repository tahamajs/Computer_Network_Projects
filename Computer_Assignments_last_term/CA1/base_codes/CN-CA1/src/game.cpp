#include "game.h"
#include "maploader.h"
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>
#include <QMetaMethod>
#include <QDebug>
#include <QPixmap>
#include <iostream>
#include "gameobject.h"  


Game::Game(int selectedPlayer, const QString &protocol, QObject *parent)
    : QObject(parent)
    , m_gameView(new GameView(this))
    , gameTimer(new QTimer(this))
    , networkUpdateTimer(new QTimer(this))
    , mapLoader(new MapLoader())
    , hud(nullptr)
    , players()
    , selectedPlayer(selectedPlayer)
    , protocol(protocol)
    , networkManager(nullptr)
{
    qDebug() << "Game started with selected player:" << selectedPlayer
             << "and protocol:" << protocol;
    m_gameView->initialize();

    QPixmap bgImage(":/assets/Background.png");
    QSize bgSize = bgImage.size();
    hud = new HUD(m_gameView->scene(), bgSize.width());

    connectGameTimer();

    if (protocol == "UDP") {

        fullStateTimer = new QTimer(this);
        fullStateTimer->setInterval(3000);
        connect(fullStateTimer, &QTimer::timeout, this, &Game::broadcastFullState);
        fullStateTimer->start();
    }
    


}

Game::~Game()
{
    delete mapLoader;
}

void Game::connectGameTimer()
{
    connect(gameTimer, &QTimer::timeout, this, &Game::update);
    gameTimer->setInterval(1000 / 60);
}

void Game::start()
{
    loadMap();
    setFocusOnPlayer();
    gameTimer->start();

    for (const QPointer<Player>& p : players) {
        if (!p) continue;

        connect(p, &Player::bombPlacedSignal, this, &Game::onBombPlaced);
        connect(p, &Player::damageTakenSignal, this, &Game::onDamageTaken);
    }
}

void Game::loadMap()
{
    if (!mapLoader->loadMap(":/assets/map.txt", m_gameView->scene(),
                            m_gameView->view()->size(), 31, 13, this)) {
        qDebug() << "Map loading failed!";
    }
}

void Game::setFocusOnPlayer()
{
    Player *focusPlayer = nullptr;
    for (const QPointer<Player> &player : players) {
        if (player && player->getPlayerId() == selectedPlayer) {
            focusPlayer = player;
            break;
        }
    }

    if (!focusPlayer && !players.isEmpty())
        focusPlayer = players.first();
    if (focusPlayer) {
        focusPlayer->setFlag(QGraphicsItem::ItemIsFocusable, true);
        focusPlayer->setFocus();
    }
}

void Game::update()
{
    if (!m_gameView->scene()->focusItem()) {
        setFocusOnPlayer();
    }

    players.removeIf([](const QPointer<Player> &player) {
        return player.isNull();
    });

    for (const auto &player : players) {
        if (!player)
            continue;

        int oldHealth = player->getHealth();
        bool wasDeadBefore = player->isDead();

        QPointF previousPos = player->pos();

        if (player->getPlayerId() == selectedPlayer) {
            QPointF predictedPos = player->predictMovement();
            player->setPredictedPosition(predictedPos);
        }

        player->updateMovement();

        if (player->getPlayerId() == selectedPlayer) {
            QPointF newPos = player->pos();
            if (newPos != previousPos) {
                sendPlayerData(player->getPlayerId(), "move");
            }

        }
    }

    hud->updateHealth(players);
}

void Game::placeBomb(int playerId)
{
    for (const auto &player : players) {
        if (player && player->getPlayerId() == playerId) {
            QMetaObject::invokeMethod(player, "placeBomb");

            if (playerId == selectedPlayer) {

                sendPlayerData(playerId, "placeBomb");
            }
            break;
        }
    }
}

void Game::handleNetworkData(const QByteArray &data)
{
    qDebug() << "Game received network data:" << data;

    QJsonDocument doc = QJsonDocument::fromJson(data);
    if (doc.isNull() || !doc.isObject()) {
        qDebug() << "Invalid JSON data received";
        return;
    }

    QJsonObject json = doc.object();
    if (!json.contains("playerId") || !json.contains("action")) {
        qDebug() << "Missing required fields in JSON data";
        return;
    }

    int pId = json["playerId"].toInt();
    QString action = json["action"].toString();

    if (pId == selectedPlayer) {
        return;
    }

    updatePlayerState(pId, action, json);
}

void Game::updatePlayerState(int playerId, const QString &action, const QJsonObject &data)
{
    Player *targetPlayer = nullptr;
    for (const auto &player : players) {
        if (player && player->getPlayerId() == playerId) {
            targetPlayer = player;
            break;
        }
    }

    if (!targetPlayer) {
        qDebug() << "Player not found for ID:" << playerId;
        return;
    }

    if (action == "placeBomb") {
        targetPlayer->placeBomb();
        emit bombPlaced(playerId);
    }
    else if (action == "move") {
        if (data.contains("position")) {
            QJsonObject posObj = data["position"].toObject();
            qreal x = posObj["x"].toDouble();
            qreal y = posObj["y"].toDouble();
            QPointF actualPos(x, y);

            if (targetPlayer->getPlayerId() == selectedPlayer) {
                QPointF predictedPos = targetPlayer->getPredictedPosition();
                if (predictedPos != actualPos) {
                    qDebug() << "Reconciliation: Correcting position for player" << playerId;
                    targetPlayer->setPos(actualPos);
                }
            } else {
                targetPlayer->setPos(actualPos);
            }

            emit playerMoved(playerId, actualPos);
        }

        if (data.contains("directions")) {
            QJsonObject dirObj = data["directions"].toObject();
            bool moveUp = dirObj["up"].toBool();
            bool moveDown = dirObj["down"].toBool();
            bool moveLeft = dirObj["left"].toBool();
            bool moveRight = dirObj["right"].toBool();

            targetPlayer->setDirectionStates(moveUp, moveDown, moveLeft, moveRight);
            targetPlayer->updateDirectionAnimation();
        }
    }
    else if (action == "takeDamage") {
        if (data.contains("damage")) {
            int damage = data["damage"].toInt();
            targetPlayer->takeDamage(damage);
            emit playerDamaged(playerId, damage);
        } else if (data.contains("health")) {
            int newHealth = data["health"].toInt();
            int oldHealth = targetPlayer->getHealth();
            int damage = oldHealth - newHealth;
            targetPlayer->takeDamage(damage);
            emit playerDamaged(playerId, damage);
        }
    }
    else if (action == "dead") {
        targetPlayer->die();
    }
    else if (action == "sync") {
        reconcileGameState(data);
    }
    else if (action == "fullSync") {
        qDebug() << "Received fullSync action for player" << playerId;
        reconcileGameState(data);
        
        if (data.contains("breakableBlocks")) {
            QJsonArray blocksArray = data["breakableBlocks"].toArray();
            updateBreakableBlocksFromData(blocksArray);
        }
    }
    
    
    
}

void Game::reconcileGameState(const QJsonObject &stateData)
{
    if (stateData.contains("players")) {
        QJsonArray playersArray = stateData["players"].toArray();

        for (const QJsonValue &playerValue : playersArray) {
            QJsonObject playerObj = playerValue.toObject();
            int pId = playerObj["playerId"].toInt();

            if (pId == selectedPlayer) {
                continue;
            }

            Player *targetPlayer = nullptr;
            for (const auto &player : players) {
                if (player && player->getPlayerId() == pId) {
                    targetPlayer = player;
                    break;
                }
            }

            if (targetPlayer) {
                if (playerObj.contains("position")) {
                    QJsonObject posObj = playerObj["position"].toObject();
                    qreal x = posObj["x"].toDouble();
                    qreal y = posObj["y"].toDouble();
                    targetPlayer->setPos(x, y);
                }

                if (playerObj.contains("health")) {
                    int newHealth = playerObj["health"].toInt();
                }

            }
        }
    }
}

void Game::broadcastGameState()
{
    if (!networkManager) return;

    if (selectedPlayer != 1) {
        return;
    }

    QJsonObject gameState;
    gameState["action"] = "sync";
    gameState["playerId"] = selectedPlayer;

    QJsonArray playersArray;
    for (const auto &player : players) {
        if (!player) continue;

        QJsonObject playerObj;
        playerObj["playerId"] = player->getPlayerId();

        QJsonObject posObj;
        posObj["x"] = player->pos().x();
        posObj["y"] = player->pos().y();
        playerObj["position"] = posObj;

        playerObj["health"] = player->getHealth();

        playersArray.append(playerObj);
    }
    gameState["players"] = playersArray;

    QByteArray data = QJsonDocument(gameState).toJson();

    if (protocol == "TCP") {
        static_cast<TCPManager*>(networkManager)->sendData(data);
    } else if (protocol == "UDP") {
        static_cast<UDPManager*>(networkManager)->sendData(data);
    }
}

void Game::setNetworkManager(QObject *manager)
{
    networkManager = manager;
    if (!networkManager) return;

    if (protocol == "TCP") {
        auto tcp = qobject_cast<TCPManager*>(networkManager);
        if (tcp) {
            connect(tcp, &TCPManager::dataReceived,
                    this, &Game::handleNetworkData);
        }
    } else if (protocol == "UDP") {
        auto udp = qobject_cast<UDPManager*>(networkManager);
        if (udp) {
            connect(udp, &UDPManager::dataReceived,
                    this, &Game::handleNetworkData);
        }
    }
}

void Game::sendPlayerData(int playerId, const QString &action)
{
    if (!networkManager) return;

    QJsonObject json;
    json["playerId"] = playerId;
    json["action"] = action;

    Player *sourcePlayer = nullptr;
    for (const auto &player : players) {
        if (player && player->getPlayerId() == playerId) {
            sourcePlayer = player;
            break;
        }
    }

    if (sourcePlayer) {
        if (action == "move") {
            QJsonObject posObj;
            posObj["x"] = sourcePlayer->pos().x();
            posObj["y"] = sourcePlayer->pos().y();
            json["position"] = posObj;

            if (sourcePlayer->metaObject()->indexOfMethod("isMovingUp()") != -1 &&
                sourcePlayer->metaObject()->indexOfMethod("isMovingDown()") != -1 &&
                sourcePlayer->metaObject()->indexOfMethod("isMovingLeft()") != -1 &&
                sourcePlayer->metaObject()->indexOfMethod("isMovingRight()") != -1)
            {
                bool moveUp = false, moveDown = false;
                bool moveLeft = false, moveRight = false;

                QMetaObject::invokeMethod(sourcePlayer, "isMovingUp",
                                          Qt::DirectConnection,
                                          Q_RETURN_ARG(bool, moveUp));
                QMetaObject::invokeMethod(sourcePlayer, "isMovingDown",
                                          Qt::DirectConnection,
                                          Q_RETURN_ARG(bool, moveDown));
                QMetaObject::invokeMethod(sourcePlayer, "isMovingLeft",
                                          Qt::DirectConnection,
                                          Q_RETURN_ARG(bool, moveLeft));
                QMetaObject::invokeMethod(sourcePlayer, "isMovingRight",
                                          Qt::DirectConnection,
                                          Q_RETURN_ARG(bool, moveRight));

                QJsonObject dirObj;
                dirObj["up"] = moveUp;
                dirObj["down"] = moveDown;
                dirObj["left"] = moveLeft;
                dirObj["right"] = moveRight;
                json["directions"] = dirObj;
            }
        }
        else if (action == "takeDamage") {
            json["health"] = sourcePlayer->getHealth();
        }
    }

    QByteArray data = QJsonDocument(json).toJson();
    if (protocol == "TCP") {
        static_cast<TCPManager*>(networkManager)->sendData(data);
    } else if (protocol == "UDP") {
        static_cast<UDPManager*>(networkManager)->sendData(data);
    }
}
void Game::onBombPlaced(int playerId)
{
    if (playerId == selectedPlayer) {
        sendPlayerData(playerId, "placeBomb");
    }
}

void Game::onDamageTaken(int playerId, int damage)
{
    if (playerId == selectedPlayer) {
        sendPlayerData(playerId, "takeDamage");
    }
}
QJsonArray Game::getBlocksData()
{
    QJsonArray blocksArray;

    for (QGraphicsItem* item : m_gameView->scene()->items()) {
        if (auto block = dynamic_cast<Block*>(item)) {
            QJsonObject blockObj;
            blockObj["type"] = "Block";
            blockObj["x"] = block->pos().x();
            blockObj["y"] = block->pos().y();
            blocksArray.append(blockObj);
        }
        else if (auto breakable = dynamic_cast<BreakableBlock*>(item)) {
            QJsonObject breakableObj;
            breakableObj["type"] = "BreakableBlock";
            breakableObj["x"] = breakable->pos().x();
            breakableObj["y"] = breakable->pos().y();
            blocksArray.append(breakableObj);
        }
    }

    return blocksArray;
}


void Game::broadcastFullState()
{
    if (!networkManager || protocol != "UDP" || selectedPlayer != 1)
        return;

    QJsonObject fullState;
    fullState["action"] = "fullSync";
    fullState["playerId"] = selectedPlayer;

    QJsonArray playersArray;
    for (const auto &player : players) {
        if (!player)
            continue;
        QJsonObject playerObj;
        playerObj["playerId"] = player->getPlayerId();
        playerObj["health"]   = player->getHealth();

        QJsonObject posObj;
        posObj["x"] = player->pos().x();
        posObj["y"] = player->pos().y();
        playerObj["position"] = posObj;

        playersArray.append(playerObj);
    }
    fullState["players"] = playersArray;

    QJsonArray breakableBlocksArray = getBreakableBlocksData();
    fullState["breakableBlocks"] = breakableBlocksArray;

    QByteArray data = QJsonDocument(fullState).toJson();

    qDebug() << "Broadcasting full state (BreakableBlocks):" << QString(data);

    static_cast<UDPManager*>(networkManager)->sendData(data);
}

QJsonArray Game::getGameObjectsData()
{
    QJsonArray objectsArray;

    for (QGraphicsItem *item : m_gameView->scene()->items()) {
        GameObject *gameObj = dynamic_cast<GameObject*>(item);
        if (gameObj) {
            QJsonObject obj;
            
            obj["id"] = static_cast<qint64>(reinterpret_cast<quintptr>(gameObj));
            
            QJsonObject posObj;
            posObj["x"] = gameObj->pos().x();
            posObj["y"] = gameObj->pos().y();
            obj["position"] = posObj;


            objectsArray.append(obj);
        }
    }
    return objectsArray;
}

#include <cmath>  

QGraphicsItem* Game::findBlockAtPosition(qreal x, qreal y, const QString &type)
{
    for (QGraphicsItem* item : m_gameView->scene()->items()) {
        if (type == "Block" && dynamic_cast<Block*>(item)) {
            if (std::fabs(item->pos().x() - x) < 1.0 && std::fabs(item->pos().y() - y) < 1.0)
                return item;
        } else if (type == "BreakableBlock" && dynamic_cast<BreakableBlock*>(item)) {
            if (std::fabs(item->pos().x() - x) < 1.0 && std::fabs(item->pos().y() - y) < 1.0)
                return item;
        }
    }
    return nullptr;
}

void Game::updateBreakableBlocksFromData(const QJsonArray &blocksArray)
{
    const qreal tolerance = 1.0;

    for (const QJsonValue &value : blocksArray) {
        QJsonObject blockObj = value.toObject();
        QString type = blockObj["type"].toString();
        if (type != "BreakableBlock")
            continue;

        qreal x = blockObj["x"].toDouble();
        qreal y = blockObj["y"].toDouble();

        BreakableBlock* existingBlock = nullptr;
        for (QGraphicsItem* item : m_gameView->scene()->items()) {
            if (auto breakable = dynamic_cast<BreakableBlock*>(item)) {
                if (std::fabs(breakable->pos().x() - x) < tolerance &&
                    std::fabs(breakable->pos().y() - y) < tolerance) {
                    existingBlock = breakable;
                    break;
                }
            }
        }
        qDebug() << "serfserf  serf " << x << y;


        if (existingBlock) {
            existingBlock->setPos(x, y);
            qDebug() << "Updated BreakableBlock at" << x << y;
        } else {
            BreakableBlock* newBlock = mapLoader->createBreakableBlock(x, y);
            m_gameView->scene()->addItem(newBlock);
            qDebug() << "Created new BreakableBlock at" << x << y ;
        }
    }
}

QJsonArray Game::getBreakableBlocksData()
{
    QJsonArray blocksArray;

    for (QGraphicsItem* item : m_gameView->scene()->items()) {
        if (auto breakable = dynamic_cast<BreakableBlock*>(item)) {
            QJsonObject blockObj;
            blockObj["type"] = "BreakableBlock";
            blockObj["x"] = breakable->pos().x();
            blockObj["y"] = breakable->pos().y();
            blocksArray.append(blockObj);
        }
    }
    return blocksArray;
}
