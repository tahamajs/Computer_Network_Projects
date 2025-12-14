
### 1. Constructor: `Player::Player(const QPixmap &sprite, int playerId, QGraphicsItem *parent)`

```cpp
Player::Player(const QPixmap &sprite, int playerId, QGraphicsItem *parent)
    : GameObject(sprite, parent), m_playerId(playerId)
{
    setScale(SCALE_FACTOR);
    applyPlayerEffects();
    initializeAnimations();
}
```

* **Purpose:** Initializes a new Player object.
* **What It Does:**
  * Calls the parent constructor (`GameObject(sprite, parent)`) to initialize the sprite and parent.
  * Stores the unique player ID in `m_playerId`.
  * Sets the scale of the player sprite using a constant `SCALE_FACTOR`.
  * Applies visual effects (e.g., colorization) based on the player ID by calling `applyPlayerEffects()`.
  * Loads and initializes animations (for different directions and the dead state) by calling `initializeAnimations()`.

---

### 2. `bool Player::isDead() const`

```cpp
bool Player::isDead() const {
    return (getHealth() <= 0);
}
```

* **Purpose:** Checks whether the player is considered dead.
* **What It Does:**
  * Returns `true` if the player's health (retrieved by `getHealth()`) is less than or equal to zero.
  * Otherwise, returns `false`.

---

### 3. `void Player::applyPlayerEffects()`

```cpp
void Player::applyPlayerEffects()
{
    if (m_playerId != 1) {
        QGraphicsColorizeEffect *effect = new QGraphicsColorizeEffect();
        effect->setColor(Qt::red);
        effect->setStrength(1.0);
        setGraphicsEffect(effect);
    }
}
```

* **Purpose:** Applies a visual effect to the player.
* **What It Does:**
  * Checks if the player is not player 1.
  * If so, creates a red colorize effect (using `QGraphicsColorizeEffect`) and applies it to the player.
  * This visually differentiates other players from player 1.

---

### 4. `void Player::initializeAnimations()`

```cpp
void Player::initializeAnimations()
{
    QStringList directions = {"down", "up", "left", "right", "dead"};
    for (const QString &dir : directions) {
        QList<QPixmap> frames = Animation::loadFrames(":/assets/player_" + dir + "%1.png", FRAME_COUNT);
        addAnimation(new Animation(dir, frames, FRAME_DURATION, this));
    }
}
```

* **Purpose:** Loads and sets up animations for various player states.
* **What It Does:**
  * Defines a list of animation states: moving in four directions and a "dead" state.
  * For each state, loads a series of image frames using a helper function (`Animation::loadFrames`).
  * Creates an Animation object with the loaded frames, a set frame duration, and adds it to the player's animation list via `addAnimation()`.

---

### 5. `void Player::die()`

```cpp
void Player::die()
{
    if (m_isDead) return;
    m_isDead = true;
    playAnimation("dead");
    setFlag(QGraphicsItem::ItemIsFocusable, false);
    setEnabled(false);
    QTimer::singleShot(DEATH_ANIMATION_DURATION, this, [this]() {
        if (scene())
            scene()->removeItem(this);
        delete this;
    });
}
```

* **Purpose:** Handles the death of the player.
* **What It Does:**
  * Checks if the player is already dead; if so, exits.
  * Sets the internal flag `m_isDead` to `true`.
  * Plays the "dead" animation.
  * Disables focus and interaction by unsetting focus flags and disabling the item.
  * Uses `QTimer::singleShot` to schedule removal of the player from the scene and deletion after a defined death animation duration.

---

### 6. `void Player::keyPressEvent(QKeyEvent *event)`

```cpp
void Player::keyPressEvent(QKeyEvent *event)
{
    if (m_isDead) { event->ignore(); return; }
    if (event->key() == Qt::Key_Space) {
        emit bombPlacedSignal(m_playerId);
        placeBomb();
        return;
    }
    updateDirectionState(event->key(), true);
    QGraphicsPixmapItem::keyPressEvent(event);
}
```

* **Purpose:** Processes key press events for player actions.
* **What It Does:**
  * If the player is dead, the event is ignored.
  * Checks if the space bar is pressed:
    * Emits a signal (`bombPlacedSignal`) with the player ID.
    * Calls `placeBomb()` to place a bomb.
  * Otherwise, updates directional state (for movement) by calling `updateDirectionState()` with the key code and `true` for pressed.
  * Passes the event to the base class (`QGraphicsPixmapItem::keyPressEvent`) to ensure default behavior.

---

### 7. `void Player::keyReleaseEvent(QKeyEvent *event)`

```cpp
void Player::keyReleaseEvent(QKeyEvent *event)
{
    if (m_isDead) { event->ignore(); return; }
    updateDirectionState(event->key(), false);
    QGraphicsPixmapItem::keyReleaseEvent(event);
}
```

* **Purpose:** Processes key release events.
* **What It Does:**
  * If the player is dead, the event is ignored.
  * Calls `updateDirectionState()` with the key code and `false` (indicating key release) to update movement flags.
  * Calls the base class implementation for default behavior.

---

### 8. `void Player::updateDirectionState(int key, bool isPressed)`

```cpp
void Player::updateDirectionState(int key, bool isPressed)
{
    switch (key) {
    case Qt::Key_W: m_moveUp = isPressed; break;
    case Qt::Key_S: m_moveDown = isPressed; break;
    case Qt::Key_A: m_moveLeft = isPressed; break;
    case Qt::Key_D: m_moveRight = isPressed; break;
    }
    m_isMoving = m_moveUp || m_moveDown || m_moveLeft || m_moveRight;
}
```

* **Purpose:** Updates the internal movement flags based on key events.
* **What It Does:**
  * Uses a `switch` statement to check which key was pressed or released:
    * For W, A, S, D keys, sets the corresponding boolean flags (`m_moveUp`, `m_moveLeft`, etc.) to `isPressed`.
  * Sets the overall movement flag `m_isMoving` based on whether any directional flag is active.

---

### 9. `void Player::updateMovement()`

```cpp
void Player::updateMovement()
{
    if (m_isDead) return;
    qreal dx = (m_moveLeft ? -m_speed : 0) + (m_moveRight ? m_speed : 0);
    qreal dy = (m_moveUp ? -m_speed : 0) + (m_moveDown ? m_speed : 0);
    if (dx != 0 && dy != 0) { dx *= DIAGONAL_FACTOR; dy *= DIAGONAL_FACTOR; }
    if (dx == 0 && dy == 0) { stopAnimation(); return; }
    QPointF newPos = pos() + QPointF(dx, dy);
    setPos(newPos);
    for (QGraphicsItem *item : collidingItems()) {
        if (dynamic_cast<Block*>(item)) { setPos(pos() - QPointF(dx, dy)); stopAnimation(); return; }
    }
    playAnimation((std::abs(dy) >= std::abs(dx)) ? (dy < 0 ? "up" : "down") : (dx < 0 ? "left" : "right"));
}
```

* **Purpose:**

  Updates the player’s position based on the current directional flags.
* **What It Does:**

  * Exits if the player is dead.
  * Calculates horizontal (`dx`) and vertical (`dy`) displacements based on active flags and a speed constant (`m_speed`).
  * If moving diagonally (both `dx` and `dy` nonzero), scales both by a `DIAGONAL_FACTOR` to maintain consistent speed.
  * If no movement is required (both `dx` and `dy` are zero), stops any animation.
  * Computes a new position (`newPos`) by adding the displacements to the current position.
  * Sets the player’s position to `newPos`.
  * Checks for collisions with any `Block` objects; if a collision is detected, reverts the movement and stops the animation.
  * Finally, chooses and plays an animation based on the dominant movement direction (up, down, left, or right).

---

### 10. `void Player::placeBomb()`

```cpp
void Player::placeBomb()
{
    if (!scene()) return;
    QPointF center = pos() + boundingRect().center();
    qreal tileX = std::floor(center.x() / TILE_SIZE) * TILE_SIZE;
    qreal tileY = std::floor(center.y() / TILE_SIZE) * TILE_SIZE;
    Bomb *bomb = new Bomb();
    bomb->setPos(tileX, tileY);
    bomb->setZValue(zValue() - 1);

    for (QGraphicsItem *item : scene()->items(bomb->boundingRect().translated(bomb->pos()))) {
        if (dynamic_cast<Block*>(item)) {
            delete bomb;
            return;
        }
    }
    scene()->addItem(bomb);
}
```

* **Purpose:**

  Creates and places a bomb in the game.
* **What It Does:**

  * First checks if the scene exists.
  * Calculates the center of the player and then determines the tile position by flooring the center coordinates divided by a tile size.
  * Creates a new `Bomb` object and sets its position to align with the grid.
  * Sets the bomb’s z-value to be behind the player.
  * Checks if there’s a collision with a `Block` in the bomb’s intended area; if so, deletes the bomb and aborts.
  * If the location is clear, adds the bomb to the scene.

---

### 11. `void Player::takeDamage(int damage)`

```cpp
void Player::takeDamage(int damage)
{
    if (m_isDead) return;
    m_health -= damage;

    emit damageTakenSignal(m_playerId, damage);

    if (m_health <= 0) die();
}
```

* **Purpose:**

  Applies damage to the player.
* **What It Does:**

  * Checks if the player is already dead and returns if so.
  * Decreases the player’s health by the given damage amount.
  * Emits a signal (`damageTakenSignal`) to notify that damage has been taken (useful for network or HUD updates).
  * If health drops to zero or below, calls the `die()` method.

---

### 12. `void Player::setDirectionStates(bool up, bool down, bool left, bool right)`

```cpp
void Player::setDirectionStates(bool up, bool down, bool left, bool right)
{
    m_moveUp = up;
    m_moveDown = down;
    m_moveLeft = left;
    m_moveRight = right;
    m_isMoving = up || down || left || right;
}
```

* **Purpose:**

  Directly sets the movement direction flags.
* **What It Does:**

  * Updates the four booleans representing movement in each direction.
  * Recalculates the overall movement flag (`m_isMoving`) as true if any of the directional flags are active.

---

### 13. `void Player::updateDirectionAnimation()`

```cpp
void Player::updateDirectionAnimation()
{
    if (m_moveUp && !m_moveDown && !m_moveLeft && !m_moveRight)
        playAnimation("up");
    else if (m_moveDown && !m_moveUp && !m_moveLeft && !m_moveRight)
        playAnimation("down");
    else if (m_moveLeft && !m_moveRight)
        playAnimation("left");
    else if (m_moveRight && !m_moveLeft)
        playAnimation("right");
    else
        stopAnimation();
}
```

* **Purpose:**

  Updates the player's current animation based on the directional flags.
* **What It Does:**

  * Checks the current state of directional flags:
    * If only `m_moveUp` is true, plays the "up" animation.
    * If only `m_moveDown` is true, plays the "down" animation.
    * If only `m_moveLeft` is true, plays the "left" animation.
    * If only `m_moveRight` is true, plays the "right" animation.
  * If none or conflicting directions are active, stops the animation.

---
