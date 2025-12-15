## **1. Constructor: Bomb::Bomb(QGraphicsItem *parent)**

```cpp
Bomb::Bomb(QGraphicsItem *parent)
    : GameObject(QPixmap(":/assets/bomb1.png"), parent),
      m_explosionPath(":/assets/bomb%1.png")
{
    QList<QPixmap> explosionFrames = Animation::loadFrames(m_explosionPath, FRAME_COUNT);
    Animation *explosionAnim = new Animation("explode", explosionFrames, 250, this);
    addAnimation(explosionAnim);
    playAnimation("explode");
    m_explosionTimer = new QTimer(this);
    m_explosionTimer->setSingleShot(true);
    connect(m_explosionTimer, &QTimer::timeout, this, &Bomb::explode);
    m_explosionTimer->start(EXPLOSION_DELAY);
}
```

* **Purpose:**

  Constructs a new Bomb object with a default image, sets up its explosion animation, and starts a timer that will trigger the explosion after a delay.
* **Steps Explained:**

  * **Initialization of Base Class:**

    Calls the `GameObject` constructor with an initial bomb image (`":/assets/bomb1.png"`) and a parent QGraphicsItem.
  * **Setting the Explosion Path:**

    Stores the explosion image pattern in `m_explosionPath`. This pattern (with `%1`) will be used to load a sequence of explosion frames.
  * **Loading Explosion Frames:**

    Uses `Animation::loadFrames` with the explosion path and a constant `FRAME_COUNT` to load a list of QPixmaps representing the explosion animation.
  * **Creating Explosion Animation:**

    Instantiates an `Animation` object named `"explode"` with the loaded frames, a frame duration of 250 milliseconds, and sets the Bomb as its parent.
  * **Registering and Starting the Animation:**

    Calls `addAnimation()` to add the new animation to the bomb’s collection and immediately starts it via `playAnimation("explode")`.
  * **Explosion Timer Setup:**

    Creates a single-shot `QTimer` (`m_explosionTimer`) that, after `EXPLOSION_DELAY` milliseconds, will emit a timeout signal.
  * **Connection:**

    Connects the timer’s `timeout` signal to the `explode()` slot.
  * **Timer Start:**

    Starts the timer, which will later trigger the explosion.

---

## **2. Method: Bomb::explode()**

```cpp
void Bomb::explode() {
    QList<QRectF> explosionAreas;
    spawnCenterExplosion(explosionAreas);
    propagateExplosionDirection(QPointF(-1, 0), Left, EndLeft, explosionAreas);
    propagateExplosionDirection(QPointF(1, 0), Right, EndRight, explosionAreas);
    propagateExplosionDirection(QPointF(0, -1), Up, EndUp, explosionAreas);
    propagateExplosionDirection(QPointF(0, 1), Down, EndDown, explosionAreas);
    applyDamageToPlayers(explosionAreas);
    QTimer::singleShot(BOMB_REMOVAL_DELAY, this, &Bomb::deleteLater);
}
```

* **Purpose:**

  Handles the explosion event for the bomb.
* **Steps Explained:**

  * **Prepare a List for Explosion Areas:**

    Declares a `QList<QRectF>` to store the rectangular areas affected by the explosion.
  * **Spawn Center Explosion:**

    Calls `spawnCenterExplosion(explosionAreas)` to create an explosion effect at the bomb’s position and record that area.
  * **Propagate Explosions in Four Directions:**

    Calls `propagateExplosionDirection()` for left, right, up, and down directions.

    * The method is passed:
      * An offset (`QPointF(-1, 0)` for left, etc.).
      * Two ExplosionType parameters (one for normal propagation and one for the end of the explosion).
      * The list of explosion areas to be extended.
  * **Apply Damage:**

    Calls `applyDamageToPlayers(explosionAreas)` to iterate over players in the scene and apply damage if they are within any of the explosion areas.
  * **Schedule Bomb Removal:**

    Schedules deletion of the bomb object after a delay (`BOMB_REMOVAL_DELAY`) using a single-shot timer and `deleteLater()`. This ensures the bomb is removed from the scene after the explosion completes.

---

## **3. Method: Bomb::spawnCenterExplosion(QList &explosionAreas) const**

```cpp
void Bomb::spawnCenterExplosion(QList<QRectF> &explosionAreas) const {
    ExplosionEffect *centerExp = new ExplosionEffect(pos(), Center, parentItem());
    scene()->addItem(centerExp);
    explosionAreas.append(QRectF(pos(), QSizeF(TILE_SIZE, TILE_SIZE)));
}
```

* **Purpose:**

  Spawns the explosion effect at the center (bomb’s position).
* **Steps Explained:**

  * **Create ExplosionEffect:**

    Instantiates an `ExplosionEffect` object at the bomb’s current position.

    The type of explosion is set to `Center` and the parent item is used.
  * **Add to Scene:**

    The explosion effect is added to the scene.
  * **Record Explosion Area:**

    Appends a `QRectF` (a rectangle) representing the bomb’s tile area (with dimensions `TILE_SIZE x TILE_SIZE`) to the `explosionAreas` list.

---

## **4. Method: Bomb::propagateExplosionDirection(...)**

```cpp
void Bomb::propagateExplosionDirection(const QPointF &offset, ExplosionType normalType, ExplosionType endType, QList<QRectF> &explosionAreas) const {
    QList<QPointF> validTiles;
    for (int i = 1; i <= EXPLOSION_RANGE; ++i) {
        const QPointF tilePos = pos() + (offset * i * TILE_SIZE);
        bool blocked = false;
        QList<QGraphicsItem*> itemsInTile = scene()->items(QRectF(tilePos, QSizeF(TILE_SIZE, TILE_SIZE)));
        for (QGraphicsItem *item : itemsInTile) {
            if (Block *block = dynamic_cast<Block*>(item)) {
                if (BreakableBlock *bBlock = dynamic_cast<BreakableBlock*>(block))
                    bBlock->destroyBlock();
                blocked = true;
                break;
            }
        }
        if (blocked)
            break;
        validTiles.append(tilePos);
    }
    for (int i = 0; i < validTiles.size(); ++i) {
        const ExplosionType type = (i == validTiles.size() - 1) ? endType : normalType;
        ExplosionEffect *expEff = new ExplosionEffect(validTiles[i], type, parentItem());
        scene()->addItem(expEff);
        explosionAreas.append(QRectF(validTiles[i], QSizeF(TILE_SIZE, TILE_SIZE)));
    }
}
```

* **Purpose:**

  Propagates the explosion effect in one direction (left, right, up, or down) from the bomb’s position.
* **Steps Explained:**

  * **Determine Valid Tiles:**
    * Iterates from 1 to `EXPLOSION_RANGE` to calculate each tile’s position in the given direction.
    * For each tile:
      * Computes the tile position as the bomb’s position plus the offset multiplied by the tile index and `TILE_SIZE`.
      * Retrieves items in the tile’s area using `scene()->items()`.
      * Checks each item:
        * If an item is a Block, and if it is a BreakableBlock, it calls `destroyBlock()` on it.
        * Marks the tile as blocked and breaks out of the loop (stops propagation in this direction).
      * If not blocked, the tile position is added to the `validTiles` list.
  * **Spawn Explosion Effects:**
    * Iterates over all valid tile positions.
    * Chooses the explosion type:
      * For the last tile in the list, uses the `endType` (to mark the end of the explosion).
      * For all others, uses the `normalType`.
    * Creates an `ExplosionEffect` at each valid tile position with the chosen type and adds it to the scene.
    * Appends a rectangle (representing that tile area) to the `explosionAreas` list.

---

## **5. Method: Bomb::applyDamageToPlayers(const QList &explosionAreas) const**

```cpp
void Bomb::applyDamageToPlayers(const QList<QRectF> &explosionAreas) const {
    for (QGraphicsItem *item : scene()->items()) {
        if (Player *player = dynamic_cast<Player*>(item)) {
            if (!player->isEnabled())
                continue;
            const QRectF playerRect = player->sceneBoundingRect();
            for (const QRectF &area : explosionAreas) {
                if (area.intersects(playerRect)) {
                    player->takeDamage(1);
                    break;
                }
            }
        }
    }
}
```

* **Purpose:**

  Checks all items in the scene to see if any players are within any of the explosion areas, and applies damage if so.
* **Steps Explained:**

  * **Iterate Over Scene Items:**

    Loops through each item in the scene.
  * **Identify Players:**

    Uses `dynamic_cast` to determine if the item is a `Player`.
  * **Skip Disabled Players:**

    If a player is not enabled (e.g., already dead or otherwise inactive), the loop continues.
  * **Collision Check:**

    Retrieves the player's bounding rectangle (`sceneBoundingRect()`) and checks for intersection with each rectangle in `explosionAreas`.
  * **Apply Damage:**

    If an intersection is detected, calls `takeDamage(1)` on the player (applying 1 unit of damage) and breaks out of the inner loop for that player.

---

## **6. Method: Bomb::shape() const**

```cpp
QPainterPath Bomb::shape() const {
    return QPainterPath();
}
```

* **Purpose:**

  Returns the collision shape of the Bomb.
* **Explanation:**

  * In this implementation, an empty `QPainterPath` is returned, meaning that the bomb does not define any collision shape.
  * This might be intentional if collisions are handled differently (e.g., via explosion areas) or if the bomb itself should not block movement.

---

## **Overall Summary**

* **Bomb Initialization:**

  The constructor sets the initial bomb image, loadas an explosion animation, starts playing it, and sets a timer to trigger the explosion after a delay.
* **Explosion Process:**

  When the timer fires, the `explode()` method is called:

  * It creates a central explosion effect.
  * It propagates explosion effects in four directions (left, right, up, and down), stopping when encountering obstacles.
  * It applies damage to players intersecting any of the explosion areas.
  * Finally, it schedules the bomb for removal from the scene.
* **Explosion Propagation:**

  The propagation method calculates valid explosion tiles in a given direction and spawns explosion effects accordingly.
* **Damage Application:**

  The bomb checks all scene items to see if any players overlap with the explosion areas and applies damage.
* **Collision Shape:**

  The bomb does not define a collision shape via `shape()`, likely because it relies on its explosion logic for interactions.
