
## **1. Constructor: HUD::HUD(QGraphicsScene* scene, int sceneWidth)* *

```cpp
HUD::HUD(QGraphicsScene* scene, int sceneWidth) {
    m_healthDisplayP1 = createHealthDisplay("Player 1: ", Qt::blue, QPointF(0, HealthDisplayOffset));
    m_healthDisplayP2 = createHealthDisplay("Player 2: ", Qt::red,
                                            QPointF(sceneWidth - HealthDisplayP2Offset, HealthDisplayOffset));
    scene->addItem(m_healthDisplayP1);
    scene->addItem(m_healthDisplayP2);
}
```

* **Purpose:**

  Sets up the health display elements for both players and adds them to the game’s graphics scene.
* **Key Steps:**

  * **Creating Health Displays:**

    * For Player 1:
      * Calls `createHealthDisplay()` with the default text "Player 1: ", the text color blue, and a starting position at `(0, HealthDisplayOffset)` (where `HealthDisplayOffset` is a constant that defines a vertical offset).
    * For Player 2:
      * Calls `createHealthDisplay()` with the default text "Player 2: ", the text color red, and a position calculated as `(sceneWidth - HealthDisplayP2Offset, HealthDisplayOffset)`.

        This positions Player 2’s health display near the right edge of the scene.
  * **Adding to Scene:**

    * Once created, both health display items (of type `QGraphicsTextItem`) are added to the scene using `scene->addItem()`.
  * **Outcome:**

    The HUD now shows two text items—one for each player’s health—that will be updated later.

---

## **2. Function: createHealthDisplay(...)**

```cpp
QGraphicsTextItem* HUD::createHealthDisplay(const QString &defaultText, const QColor &textColor, const QPointF &position) {
    QFont font("Arial", 8);
    font.setBold(true);

    auto *shadowEffect = new QGraphicsDropShadowEffect();
    shadowEffect->setColor(Qt::black);
    shadowEffect->setBlurRadius(1);
    shadowEffect->setOffset(1, 1);

    QGraphicsTextItem *item = new QGraphicsTextItem(defaultText);
    item->setDefaultTextColor(textColor);
    item->setFont(font);
    item->setPos(position);
    item->setGraphicsEffect(shadowEffect);
    item->setZValue(1);
    return item;
}
```

* **Purpose:**

  Creates and configures a text item used to display a player’s health.
* **Key Steps:**

  * **Font Configuration:**

    * A `QFont` is created with the font family "Arial" and size 8.
    * The font is set to bold to make the text stand out.
  * **Drop Shadow Effect:**

    * A `QGraphicsDropShadowEffect` is instantiated.
    * The shadow color is set to black.
    * A blur radius of 1 and an offset of (1, 1) are applied to give the text a subtle shadow.
  * **Text Item Creation:**

    * A new `QGraphicsTextItem` is created using the provided default text.
    * The text color is set to the provided color (`textColor`).
    * The font is applied.
    * The text item’s position is set to the provided `position`.
    * The shadow effect is attached to the text item.
    * The Z-value is set to 1 to ensure it is rendered on top of other items.
  * **Return:**

    The configured `QGraphicsTextItem` is returned so it can be stored and later added to the scene.

---

## **3. Function: updateHealth(const QList`<QPointer>` &players)**

```cpp
void HUD::updateHealth(const QList<QPointer<Player>> &players) {
    QString textP1, textP2;
    for (const QPointer<Player> &player : players) {
        if (player) {
            if (player->getPlayerId() == 1)
                textP1 = QString("Player 1: %1").arg(player->getHealth());
            else if (player->getPlayerId() == 2)
                textP2 = QString("Player 2: %1").arg(player->getHealth());
        }
    }
    m_healthDisplayP1->setPlainText(textP1);
    m_healthDisplayP2->setPlainText(textP2);
}
```

* **Purpose:**

  Updates the health display for each player based on their current health.
* **Key Steps:**

  * **Initialize Text Strings:**

    Two `QString` variables (`textP1` and `textP2`) are created to hold the text for Player 1 and Player 2, respectively.
  * **Iterate Over Players:**

    * Loops through the list of players (each stored as a `QPointer<Player>` to safely handle object deletion).
    * For each valid (non-null) player:
      * If the player's ID is 1, constructs a string that displays "Player 1: " followed by the player’s current health.
      * If the player's ID is 2, similarly constructs a string for Player 2.
  * **Updating Text Items:**

    * The health display for Player 1 (`m_healthDisplayP1`) is updated using `setPlainText(textP1)`.
    * Similarly, the display for Player 2 (`m_healthDisplayP2`) is updated with `setPlainText(textP2)`.
  * **Outcome:**

    The HUD now reflects the current health of each player on the screen.

---

## **Overall Summary**

* **HUD Setup (Constructor):**

  When the HUD is created, it sets up two text items—one for each player—using `createHealthDisplay()`, and adds them to the game scene. Their positions and colors (blue for Player 1 and red for Player 2) are set so that they are easily visible.
* **Creating a Health Display (createHealthDisplay()):**

  This helper function creates a configured `QGraphicsTextItem` with a bold Arial font, a drop shadow effect, and a specific position and color. This item will display the player’s health.
* **Updating Health (updateHealth()):**

  As the game runs, the HUD’s `updateHealth()` method is called to update the text of the health displays. It loops through the list of players, constructs text strings with their current health, and updates the text items accordingly.
