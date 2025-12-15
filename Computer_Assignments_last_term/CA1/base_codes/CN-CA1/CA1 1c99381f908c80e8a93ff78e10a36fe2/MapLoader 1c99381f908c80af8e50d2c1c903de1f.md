# MapLoader

```cpp
#ifndef MAPLOADER_H
#define MAPLOADER_H

#include "block.h"
#include "breakableblock.h"
#include "player.h"
#include "game.h"

#include <QGraphicsScene>
#include <QString>
#include <QSize>
#include <QChar>
#include <QPixmap>
#include <QFile>
#include <QTextStream>
#include <QDebug>
#include <cmath>

class Block;
class BreakableBlock;
class Player;
class Game;

namespace MapConstants {
static constexpr QChar BLOCK_CHAR      = QChar('B');
static constexpr QChar BREAKABLE_CHAR  = QChar('H');
static constexpr QChar PLAYER1_CHAR    = QChar('1');
static constexpr QChar PLAYER2_CHAR    = QChar('2');
static constexpr QChar IGNORE_CHAR     = QChar('X');
static constexpr qreal CELL_SCALE      = 0.5;
}

class MapLoader
{
public:
    explicit MapLoader() = default;
    bool loadMap(const QString &filePath, QGraphicsScene *scene, const QSize &viewSize, int numCols, int numRows, Game *game);
    Block* createBlock(qreal x, qreal y);
    BreakableBlock* createBreakableBlock(qreal x, qreal y);

private:
    void parseMapLine(const QString &line, int row, qreal cellSize, QGraphicsScene *scene, Game *game);
    Player* createPlayer(int playerId);
};

#endif // MAPLOADER_H

```

```cpp
#include "../include/maploader.h"

bool MapLoader::loadMap(const QString &filePath, QGraphicsScene *scene, const QSize &viewSize, int numCols, int numRows, Game *game)
{
    QFile file(filePath);
    if (!file.open(QIODevice::ReadOnly | QIODevice::Text)) {
        qDebug() << "Error: Could not open map file:" << filePath;
        return false;
    }
    const qreal cellSize = qMin(viewSize.width() / static_cast<qreal>(numCols), viewSize.height() / static_cast<qreal>(numRows));
    QTextStream in(&file);
    int row = 0;
    while (!in.atEnd()) {
        parseMapLine(in.readLine(), row, cellSize, scene, game);
        ++row;
    }
    file.close();
    return true;
}

void MapLoader::parseMapLine(const QString &line, int row, qreal cellSize, QGraphicsScene *scene, Game *game)
{
    int col = 0;
    for (const QChar &symbol : line) {
        const qreal x = col * cellSize * MapConstants::CELL_SCALE;
        const qreal y = row * cellSize * MapConstants::CELL_SCALE;
        switch (symbol.unicode()) {
        case MapConstants::BLOCK_CHAR.unicode():
            scene->addItem(createBlock(x, y));
            break;
        case MapConstants::BREAKABLE_CHAR.unicode():
            scene->addItem(createBreakableBlock(x, y));
            break;
        case MapConstants::PLAYER1_CHAR.unicode():
        case MapConstants::PLAYER2_CHAR.unicode(): {
            Player *player = createPlayer(symbol.digitValue());
            player->setPos(x, y);
            scene->addItem(player);
            if (game)
                game->players.append(player);
            break;
        }
        case MapConstants::IGNORE_CHAR.unicode():
            break;
        default:
            qDebug() << "Warning: Unknown symbol:" << symbol << "at row:" << row << "col:" << col;
        }
        ++col;
    }
}

Block* MapLoader::createBlock(qreal x, qreal y)
{
    Block *block = new Block();
    block->setPos(x, y);
    return block;
}

BreakableBlock* MapLoader::createBreakableBlock(qreal x, qreal y)
{
    BreakableBlock *breakableBlock = new BreakableBlock();
    breakableBlock->setPos(x, y);
    return breakableBlock;
}

Player* MapLoader::createPlayer(int playerId)
{
    static const QPixmap idleSprite(":/assets/player_down2.png");
    return new Player(idleSprite, playerId);
}

```

## **1. loadMap(...)**

```cpp
bool MapLoader::loadMap(const QString &filePath, QGraphicsScene *scene, const QSize &viewSize, int numCols, int numRows, Game *game)
{
    QFile file(filePath);
    if (!file.open(QIODevice::ReadOnly | QIODevice::Text)) {
        qDebug() << "Error: Could not open map file:" << filePath;
        return false;
    }
    const qreal cellSize = qMin(viewSize.width() / static_cast<qreal>(numCols), viewSize.height() / static_cast<qreal>(numRows));
    QTextStream in(&file);
    int row = 0;
    while (!in.atEnd()) {
        parseMapLine(in.readLine(), row, cellSize, scene, game);
        ++row;
    }
    file.close();
    return true;
}

```

**Purpose:**

Loads a map from a file and creates corresponding in-game objects (blocks, breakable blocks, players) in the given QGraphicsScene.

**Step-by-Step Explanation:**

- **File Opening:**
    - A `QFile` object is created using the provided file path.
    - The file is opened in read-only text mode.
    - If the file cannot be opened, an error message is printed with `qDebug()`, and the function returns `false`.
- **Calculating Cell Size:**
    - The cell size is determined by taking the minimum of two ratios:
        - The width of the view divided by the number of columns.
        - The height of the view divided by the number of rows.
    - This ensures that the cells fit within the view while preserving the aspect ratio.
- **Reading the File Line by Line:**
    - A `QTextStream` is created to read from the file.
    - A `row` counter is initialized to zero.
    - The loop continues until the end of the file:
        - Each line is read.
        - The `parseMapLine()` function is called with the current line, the current row number, the computed cell size, the scene, and a pointer to the game.
        - The row counter is incremented after each line.
- **Closing the File:**
    - After processing all lines, the file is closed.
    - The function returns `true`, indicating the map was successfully loaded.

---

## **2. parseMapLine(...)**

```cpp
void MapLoader::parseMapLine(const QString &line, int row, qreal cellSize, QGraphicsScene *scene, Game *game)
{
    int col = 0;
    for (const QChar &symbol : line) {
        const qreal x = col * cellSize * MapConstants::CELL_SCALE;
        const qreal y = row * cellSize * MapConstants::CELL_SCALE;
        switch (symbol.unicode()) {
        case MapConstants::BLOCK_CHAR.unicode():
            scene->addItem(createBlock(x, y));
            break;
        case MapConstants::BREAKABLE_CHAR.unicode():
            scene->addItem(createBreakableBlock(x, y));
            break;
        case MapConstants::PLAYER1_CHAR.unicode():
        case MapConstants::PLAYER2_CHAR.unicode(): {
            Player *player = createPlayer(symbol.digitValue());
            player->setPos(x, y);
            scene->addItem(player);
            if (game)
                game->players.append(player);
            break;
        }
        case MapConstants::IGNORE_CHAR.unicode():
            break;
        default:
            qDebug() << "Warning: Unknown symbol:" << symbol << "at row:" << row << "col:" << col;
        }
        ++col;
    }
}

```

**Purpose:**

Processes a single line of the map file, interpreting each character as a symbol for a specific type of game object (e.g., block, breakable block, player).

**Step-by-Step Explanation:**

- **Column Initialization:**
    - A column counter (`col`) is set to zero.
- **Iterating Over Each Character:**
    - The function loops through each character (`symbol`) in the provided line.
    - For each symbol:
        - The x and y coordinates for the object are calculated using:
            - The column index multiplied by the cell size and a scaling factor (`MapConstants::CELL_SCALE`).
            - The row index multiplied similarly.
- **Switch Statement Based on Symbol:**
    - **BLOCK_CHAR:**
        
        If the symbol matches the constant for a non-breakable block, the function calls `createBlock(x, y)` and adds the returned Block item to the scene.
        
    - **BREAKABLE_CHAR:**
        
        If the symbol corresponds to a breakable block, it creates one with `createBreakableBlock(x, y)` and adds it to the scene.
        
    - **PLAYER1_CHAR / PLAYER2_CHAR:**
        
        If the symbol indicates a player (either player 1 or player 2), it:
        
        - Creates a Player object using `createPlayer(symbol.digitValue())`.
            
            Here, `digitValue()` converts the character to an integer (e.g., '1' becomes 1).
            
        - Sets the player's position to (x, y).
        - Adds the player to the scene.
        - If the `game` pointer is valid, the new player is appended to the game's player list.
    - **IGNORE_CHAR:**
        
        If the symbol is a special character that should be ignored, nothing is done.
        
    - **Default Case:**
        
        For any unknown symbol, a warning is printed with its location (row and column).
        
- **Increment Column Counter:**
    - After processing a symbol, the column counter is incremented.

---

## **3. createBlock(qreal x, qreal y)**

```cpp
Block* MapLoader::createBlock(qreal x, qreal y)
{
    Block *block = new Block();
    block->setPos(x, y);
    return block;
}

```

**Purpose:**

Creates a new Block object at a specified (x, y) position.

**Step-by-Step Explanation:**

- **Block Creation:**
    - A new Block object is instantiated.
- **Positioning:**
    - The block's position is set using `setPos(x, y)`.
- **Return:**
    - The function returns the pointer to the newly created Block.

---

## **4. createBreakableBlock(qreal x, qreal y)**

```cpp
BreakableBlock* MapLoader::createBreakableBlock(qreal x, qreal y)
{
    BreakableBlock *breakableBlock = new BreakableBlock();
    breakableBlock->setPos(x, y);
    return breakableBlock;
}

```

**Purpose:**

Creates a new BreakableBlock object at a specified (x, y) position.

**Step-by-Step Explanation:**

- **BreakableBlock Creation:**
    - A new BreakableBlock object is instantiated.
- **Positioning:**
    - The breakable block’s position is set using `setPos(x, y)`.
- **Return:**
    - The function returns the pointer to the newly created BreakableBlock.

---

## **5. createPlayer(int playerId)**

```cpp
Player* MapLoader::createPlayer(int playerId)
{
    static const QPixmap idleSprite(":/assets/player_down2.png");
    return new Player(idleSprite, playerId);
}

```

**Purpose:**

Creates a new Player object with a default sprite and a given player ID.

**Step-by-Step Explanation:**

- **Static Sprite:**
    - A static QPixmap named `idleSprite` is defined and loaded from a file (":/assets/player_down2.png").
        
        This ensures that the same sprite is reused for every new player, avoiding reloading the image multiple times.
        
- **Player Creation:**
    - A new Player object is created using the idle sprite and the provided playerId.
- **Return:**
    - The function returns the pointer to the newly created Player.

---

## **Overall Summary**

- **Map Loading Process:**
    - **loadMap():** Opens a map file, calculates cell size based on view dimensions, reads the file line by line, and calls `parseMapLine()` for each line.
    - **parseMapLine():** Processes each line of the map file, interpreting characters as symbols for blocks, breakable blocks, players, or ignored spaces. It calculates positions based on row and column indices and a cell size.
- **Object Creation Helpers:**
    - **createBlock():** Instantiates and positions a Block.
    - **createBreakableBlock():** Instantiates and positions a BreakableBlock.
    - **createPlayer():** Instantiates a Player with a default sprite and a given player ID.
- **Integration with Game:**
    - When a player symbol is encountered, the player is created, positioned, added to the scene, and (if available) appended to the game’s player list.
    - The resulting scene now contains all the objects defined by the map file, ready for gameplay.