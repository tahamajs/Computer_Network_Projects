# BreakableBlock

```cpp
#ifndef BREAKABLEBLOCK_H
#define BREAKABLEBLOCK_H

#include "block.h"
#include "animation.h"

#include <QTimer>
#include <QPixmap>
#include <QDebug>
#include <QGraphicsScene>

class BreakableBlock : public Block {
    Q_OBJECT

public:
    explicit BreakableBlock(QGraphicsItem *parent = nullptr);

public slots:
    void destroyBlock();

private:
    void setupBlock();
    void scheduleBlockRemoval(int delayMs);

    static constexpr int FrameCount = 3;
    static constexpr int FrameDurationMs = 200;
};

#endif // BREAKABLEBLOCK_H

```

```cpp
#include "../include/breakableblock.h"

BreakableBlock::BreakableBlock(QGraphicsItem *parent)
    : Block(parent)
{
    setupBlock();
}

void BreakableBlock::setupBlock() {
    setPixmap(QPixmap(":/assets/breakable_block.png"));
    QList<QPixmap> breakFrames = Animation::loadFrames(":/assets/breakable_block%1.png", FrameCount);
    Animation *breakAnimation = new Animation("break", breakFrames, FrameDurationMs, this);
    addAnimation(breakAnimation);
}

void BreakableBlock::destroyBlock() {
    playAnimation("break");
    const int totalDurationMs = FrameCount * FrameDurationMs;
    scheduleBlockRemoval(totalDurationMs);
}

void BreakableBlock::scheduleBlockRemoval(int delayMs) {
    QTimer::singleShot(delayMs, this, [this]() {
        if (scene()) {
            scene()->removeItem(this);
        }
        delete this;
    });
}

```

### *1. Constructor: BreakableBlock::BreakableBlock(QGraphicsItem parent)*

```cpp
BreakableBlock::BreakableBlock(QGraphicsItem *parent)
    : Block(parent)
{
    setupBlock();
}

```

- **Purpose:**
    
    Initializes a new BreakableBlock object.
    
- **Key Points:**
    - **Inheritance:**
        
        The constructor calls the base class (`Block`) constructor, passing along the parent QGraphicsItem.
        
    - **Setup:**
        
        Immediately calls `setupBlock()`, which configures the visual appearance and animations for the block.
        

---

### **2. Function: setupBlock()**

```cpp
void BreakableBlock::setupBlock() {
    setPixmap(QPixmap(":/assets/breakable_block.png"));
    QList<QPixmap> breakFrames = Animation::loadFrames(":/assets/breakable_block%1.png", FrameCount);
    Animation *breakAnimation = new Animation("break", breakFrames, FrameDurationMs, this);
    addAnimation(breakAnimation);
}

```

- **Purpose:**
    
    Configures the initial look of the block and sets up its break animation.
    
- **Key Steps:**
    - **Setting the Default Pixmap:**
        
        Calls `setPixmap()` with an image loaded from the resource path `":/assets/breakable_block.png"`. This image represents the intact breakable block.
        
    - **Loading Animation Frames:**
        
        Uses `Animation::loadFrames()` to load a list of pixmaps for the break animation.
        
        - The string pattern `":/assets/breakable_block%1.png"` and the constant `FrameCount` determine how many frames and which files are loaded.
    - **Creating the Animation Object:**
        
        Instantiates a new `Animation` object with:
        
        - The name `"break"`.
        - The list of break frames.
        - A frame duration specified by `FrameDurationMs` (the number of milliseconds each frame is shown).
        - `this` pointer as the parent for proper memory management.
    - **Registering the Animation:**
        
        Calls `addAnimation(breakAnimation)` to add this animation to the block’s collection of animations (so it can later be played when needed).
        

---

### **3. Function: destroyBlock()**

```cpp
void BreakableBlock::destroyBlock() {
    playAnimation("break");
    const int totalDurationMs = FrameCount * FrameDurationMs;
    scheduleBlockRemoval(totalDurationMs);
}

```

- **Purpose:**
    
    Initiates the destruction of the block.
    
- **Key Steps:**
    - **Play Break Animation:**
        
        Calls `playAnimation("break")` to start the break animation that was set up in `setupBlock()`. This visually shows the block breaking.
        
    - **Calculate Animation Duration:**
        
        Computes the total duration of the break animation by multiplying the number of frames (`FrameCount`) by the duration of each frame (`FrameDurationMs`).
        
    - **Schedule Removal:**
        
        Calls `scheduleBlockRemoval(totalDurationMs)` to remove the block from the scene after the animation finishes. This ensures the block is removed only after the break animation has been fully played.
        

---

### **4. Function: scheduleBlockRemoval(int delayMs)**

```cpp
void BreakableBlock::scheduleBlockRemoval(int delayMs) {
    QTimer::singleShot(delayMs, this, [this]() {
        if (scene())
            scene()->removeItem(this);
        delete this;
    });
}

```

- **Purpose:**
    
    Schedules the removal and deletion of the block after a specified delay.
    
- **Key Steps:**
    - **Single-Shot Timer:**
        
        Uses `QTimer::singleShot()` to set up a one-time timer that waits for `delayMs` milliseconds.
        
    - **Lambda Function:**
        
        When the timer expires, the lambda function is executed:
        
        - **Remove from Scene:**
            
            Checks if the block is still in a scene using `scene()` and removes it with `scene()->removeItem(this)`.
            
        - **Memory Cleanup:**
            
            Deletes the block by calling `delete this;`, ensuring that the block is properly removed from memory.
            
- **Result:**
    
    The block is removed and deleted after the break animation has finished, keeping the scene clean.
    

---

### **Overall Summary**

- **Initialization & Setup:**
    
    The BreakableBlock is initialized via its constructor, which calls `setupBlock()`. This function sets the block’s default appearance and registers the break animation by loading a sequence of images.
    
- **Destruction Process:**
    
    When the block needs to be destroyed, `destroyBlock()` is called. This method:
    
    - Plays the break animation.
    - Computes the total animation duration.
    - Schedules the block’s removal from the scene and deletion after the animation completes.
- **Delayed Removal:**
    
    `scheduleBlockRemoval()` uses a single-shot timer and a lambda function to safely remove and delete the block from the scene after a delay, ensuring that the visual effect (break animation) is fully played.