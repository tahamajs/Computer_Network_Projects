
## **Constructor: Game::Game(...)**

```cpp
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

    networkUpdateTimer->setInterval(100); 
    connect(networkUpdateTimer, &QTimer::timeout, this, &Game::broadcastGameState);
    networkUpdateTimer->start();
}
```

* **Purpose:**

  Initializes the Game object.
* **Key Steps:**

  * **Member Initialization:**

    Creates a new `GameView`, timers (`gameTimer` and `networkUpdateTimer`), and a `MapLoader`.
  * **HUD Setup:**

    Loads a background image to determine the HUD’s width, then creates a new HUD using the scene from `m_gameView`.
  * **Timer Setup:**

    Calls `connectGameTimer()` to set up the main game timer (which runs at ~60 FPS).
  * **Network Broadcast Timer:**

    Sets the network update timer interval to 100 milliseconds, connects its timeout signal to `broadcastGameState()`, and starts it. This timer is used to periodically broadcast the full game state (used for synchronization).

---

## **Destructor: Game::~Game()**

```cpp
Game::~Game()
{
    delete mapLoader;
}
```

* **Purpose:**

  Cleans up dynamically allocated resources when the Game object is destroyed.
* **Key Steps:**

  Deletes the `mapLoader`. (Note: Depending on your ownership model, you might need to clean up additional objects.)

---

## **Function: connectGameTimer()**

```cpp
void Game::connectGameTimer()
{
    connect(gameTimer, &QTimer::timeout, this, &Game::update);
    gameTimer->setInterval(1000 / 60);
}
```

* **Purpose:**

  Sets up the main game timer that triggers the game’s update loop.
* **Key Steps:**

  * Connects the `timeout` signal of `gameTimer` to the `update()` function.
  * Sets the timer interval to roughly 16.67 milliseconds (i.e., 60 frames per second).

---

## **Function: start()**

```cpp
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
```

* **Purpose:**

  Starts the game once all initialization is complete.
* **Key Steps:**

  * Calls `loadMap()` to load the game map.
  * Calls `setFocusOnPlayer()` to ensure a player is ready to receive input.
  * Starts the main game timer.
  * Connects signals from each Player (such as bomb placement and damage events) to corresponding Game slots for further handling.

---

## **Function: loadMap()**

```cpp
void Game::loadMap()
{
    if (!mapLoader->loadMap(":/assets/map.txt", m_gameView->scene(),
                            m_gameView->view()->size(), 31, 13, this)) {
        qDebug() << "Map loading failed!";
    }
}
```

* **Purpose:**

  Loads the game map from a file.
* **Key Steps:**

  * Uses `mapLoader` to load a map file (":/assets/map.txt") into the game’s scene.
  * Passes the view size and tile dimensions (31 columns, 13 rows) as parameters.
  * Logs an error message if the map fails to load.

---

## **Function: setFocusOnPlayer()**

```cpp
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
```

* **Purpose:**

  Ensures that one player (the local player) is set to receive input.
* **Key Steps:**

  * Iterates over the players list to find the player matching `selectedPlayer`.
  * If not found, defaults to the first player in the list.
  * Sets the found player as focusable and gives it focus so that it receives key events.

---

## **Function: update()**

```cpp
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
```

* **Purpose:**

  The main game loop update function, called ~60 times per second.
* **Key Steps:**

  * Checks if any item in the scene is focused; if not, calls `setFocusOnPlayer()`.
  * Removes any deleted players from the players list.
  * For each player:
    * Saves the old health and previous position.
    * For the local player, calculates a predicted position (for smoothing or delay compensation) and stores it.
    * Calls `updateMovement()` on each player (to update their position based on input or interpolation).
    * For the local player, if the position has changed, sends a "move" update over the network.
  * Updates the HUD (e.g., health bars) based on the current players’ states.

---

## **Function: placeBomb(int playerId)**

```cpp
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
```

* **Purpose:**

  Handles the bomb placement action for a player.
* **Key Steps:**

  * Iterates through players to find the one with the matching ID.
  * Uses `QMetaObject::invokeMethod` to call the `placeBomb()` method on the player.
  * If the local player placed the bomb, calls `sendPlayerData()` to notify other clients.

---

## **Function: handleNetworkData(const QByteArray &data)**

```cpp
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
```

* **Purpose:**

  Processes incoming network messages.
* **Key Steps:**

  * Parses the JSON data received.
  * Checks that required fields (`playerId` and `action`) exist.
  * Skips processing if the message originated from the local player (to prevent echo).
  * Calls `updatePlayerState()` to update the state of the corresponding remote player.

---

## **Function: updatePlayerState(int playerId, const QString &action, const QJsonObject &data)**

```cpp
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
}
```

* **Purpose:**

  Updates a remote player’s state based on a network message.
* **Key Steps:**

  * Finds the target player using `playerId`.
  * Depending on the `action`:
    * **"placeBomb":** Calls the player's `placeBomb()` and emits a `bombPlaced` signal.
    * **"move":**
      * Reads the new position from JSON and reconciles it with the player's predicted position if needed.
      * Updates the player’s position and emits a `playerMoved` signal.
      * Updates directional flags and calls `updateDirectionAnimation()` to set the correct animation.
    * **"takeDamage":** Updates the player's health and emits a `playerDamaged` signal.
    * **"dead":** Calls the player’s `die()` method.
    * **"sync":** Calls `reconcileGameState()` to update full game state information.

---

## **Function: reconcileGameState(const QJsonObject &stateData)**

```cpp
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
                    // Update health if necessary (using a setter, if available)
                }
            }
        }
    }
}
```

* **Purpose:**

  Reconciles (synchronizes) the entire game state based on a "sync" message.
* **Key Steps:**

  * Checks if the JSON contains an array of players.
  * Iterates through each player’s state and updates each remote player’s position (and health, if desired).
  * Skips the local player so as not to override local state.

---

## **Function: broadcastGameState()**

```cpp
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
```

* **Purpose:**

  Constructs and broadcasts the full game state to all connected clients.
* **Key Steps:**

  * Only executed if the local player is the host (i.e., `selectedPlayer == 1`).
  * Constructs a JSON object containing the state (position, health, etc.) of every player.
  * Converts the JSON object to a QByteArray and sends it out using the network manager (TCP or UDP).

---

## **Function: setNetworkManager(QObject *manager)**

```cpp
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
```

* **Purpose:**

  Sets the network manager (either TCP or UDP) for the game and hooks up its dataReceived signal.
* **Key Steps:**

  * Stores the passed network manager in the `networkManager` member.
  * Depending on the protocol, casts it to the appropriate type.
  * Connects the network manager’s `dataReceived` signal to the Game’s `handleNetworkData()` slot.

---

## **Function: sendPlayerData(int playerId, const QString &action)**

```cpp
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
```

* **Purpose:**

  Sends a JSON message over the network to describe a specific action (e.g., move, takeDamage, placeBomb) performed by a player.
* **Key Steps:**

  * Creates a JSON object containing the player's ID and the action.
  * For a "move" action, it adds the player's position and direction flags (by dynamically invoking methods to check directional movement).
  * For a "takeDamage" action, it includes the player’s current health.
  * Converts the JSON object into a QByteArray and sends it using the appropriate network manager.

---

## **Function: onBombPlaced(int playerId)**

```cpp
void Game::onBombPlaced(int playerId)
{
    if (playerId == selectedPlayer) {
        sendPlayerData(playerId, "placeBomb");
    }
}
```

* **Purpose:**

  A slot triggered when a bomb is placed.
* **Key Steps:**

  * Checks if the bomb placement is from the local player.
  * If so, calls `sendPlayerData()` with the "placeBomb" action to notify remote clients.

---

## **Function: onDamageTaken(int playerId, int damage)**

```cpp
void Game::onDamageTaken(int playerId, int damage)
{
    if (playerId == selectedPlayer) {
        sendPlayerData(playerId, "takeDamage");
    }
}
```

* **Purpose:**

  A slot triggered when the local player takes damage.
* **Key Steps:**

  * Verifies that the damage event is for the local player.
  * Sends a "takeDamage" network message to update remote players about the new health status.

---

These explanations cover every function in your Game class. Each function plays a role in:

* Initializing and running the game loop.
* Managing the game state (players, HUD, map, etc.).
* Processing local and remote events.
* Handling network communication (sending and receiving JSON messages) for synchronization between game clients.
