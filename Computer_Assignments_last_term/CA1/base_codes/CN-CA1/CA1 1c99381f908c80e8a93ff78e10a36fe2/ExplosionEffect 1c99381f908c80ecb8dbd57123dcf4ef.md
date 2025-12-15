# ExplosionEffect

```cpp
#ifndef EXPLOSIONEFFECT_H
#define EXPLOSIONEFFECT_H

#include "gameobject.h"
#include "animation.h"
#include <QPixmap>
#include <QTimer>

enum ExplosionType {
    Center,
    Left,
    Right,
    Up,
    Down,
    EndLeft,
    EndRight,
    EndUp,
    EndDown
};

class ExplosionEffect : public GameObject {
    Q_OBJECT

public:
    explicit ExplosionEffect(const QPointF &position, ExplosionType type, QGraphicsItem *parent = nullptr);

private slots:
    void removeEffect();

private:
    void setupExplosionAnimation();
    QString getFramePathForType(ExplosionType type) const;

    ExplosionType m_type;
    static constexpr int FrameCount = 2;
    static constexpr int FrameDurationMs = 100;
    static constexpr int EffectRemovalDelayMs = 300;
};

#endif // EXPLOSIONEFFECT_H

```

```cpp
#include "../include/explosioneffect.h"

ExplosionEffect::ExplosionEffect(const QPointF &position, ExplosionType type, QGraphicsItem *parent)
    : GameObject(QPixmap(), parent),
    m_type(type)
{
    setPos(position);
    setupExplosionAnimation();
    QTimer::singleShot(EffectRemovalDelayMs, this, &ExplosionEffect::removeEffect);
}

void ExplosionEffect::setupExplosionAnimation() {
    QString framePath = getFramePathForType(m_type);
    Animation *expAnim = new Animation("exp", Animation::loadFrames(framePath, FrameCount), FrameDurationMs, this);
    addAnimation(expAnim);
    playAnimation("exp");
}

QString ExplosionEffect::getFramePathForType(ExplosionType type) const {
    switch (type) {
    case Center:
        return ":/assets/center_exp%1.png";
    case Left:
    case Right:
        return ":/assets/x_exp%1.png";
    case Up:
    case Down:
        return ":/assets/y_exp%1.png";
    case EndLeft:
        return ":/assets/left_exp%1.png";
    case EndRight:
        return ":/assets/right_exp%1.png";
    case EndUp:
        return ":/assets/up_exp%1.png";
    case EndDown:
        return ":/assets/down_exp%1.png";
    default:
        return ":/assets/center_exp%1.png";
    }
}

void ExplosionEffect::removeEffect() {
    deleteLater();
}

```

## **1. Constructor: ExplosionEffect::ExplosionEffect(...)**

```cpp
ExplosionEffect::ExplosionEffect(const QPointF &position, ExplosionType type, QGraphicsItem *parent)
    : GameObject(QPixmap(), parent),
      m_type(type)
{
    setPos(position);
    setupExplosionAnimation();
    QTimer::singleShot(EffectRemovalDelayMs, this, &ExplosionEffect::removeEffect);
}

```

- **Purpose:**
    
    Initializes an ExplosionEffect object with a given position and explosion type.
    
- **Key Steps:**
    - **Base Class Initialization:**
        
        The ExplosionEffect inherits from GameObject. Here, it calls the GameObject constructor with an empty QPixmap (as the pixmap will be provided by the animation) and the given parent.
        
    - **Type Storage:**
        
        The explosion type (of enum type `ExplosionType`) is stored in the member variable `m_type`. This type determines which explosion animation to use.
        
    - **Positioning:**
        
        `setPos(position)` sets the position of the explosion effect in the scene.
        
    - **Animation Setup:**
        
        Calls `setupExplosionAnimation()` to load and start the proper explosion animation based on `m_type`.
        
    - **Effect Removal Scheduling:**
        
        Uses `QTimer::singleShot()` with a delay defined by `EffectRemovalDelayMs` (a constant that specifies how long the effect should be visible). When the timer expires, it calls the `removeEffect()` slot to clean up the effect (i.e., remove it from the scene and delete it).
        

---

## **2. Method: setupExplosionAnimation()**

```cpp
void ExplosionEffect::setupExplosionAnimation() {
    QString framePath = getFramePathForType(m_type);
    Animation *expAnim = new Animation("exp", Animation::loadFrames(framePath, FrameCount), FrameDurationMs, this);
    addAnimation(expAnim);
    playAnimation("exp");
}

```

- **Purpose:**
    
    Sets up and starts the explosion animation for the effect.
    
- **Key Steps:**
    - **Frame Path Determination:**
        
        Calls `getFramePathForType(m_type)` to get the appropriate file path template for the animation frames, based on the explosion type (e.g., center, left, up, etc.).
        
    - **Loading Frames:**
        
        Uses the static method `Animation::loadFrames()` with the determined frame path and a constant `FrameCount` (number of frames in the explosion animation) to load a list of QPixmap frames.
        
    - **Animation Object Creation:**
        
        Creates a new Animation object named `"exp"` using the loaded frames, a frame duration defined by `FrameDurationMs` (the time each frame is shown), and passes `this` as its parent.
        
    - **Registering the Animation:**
        
        Calls `addAnimation(expAnim)` (inherited from GameObject) to add the new animation to the effect’s collection.
        
    - **Starting the Animation:**
        
        Immediately starts the explosion animation by calling `playAnimation("exp")`.
        

---

## **3. Method: getFramePathForType(ExplosionType type) const**

```cpp
QString ExplosionEffect::getFramePathForType(ExplosionType type) const {
    switch (type) {
    case Center:
        return ":/assets/center_exp%1.png";
    case Left:
    case Right:
        return ":/assets/x_exp%1.png";
    case Up:
    case Down:
        return ":/assets/y_exp%1.png";
    case EndLeft:
        return ":/assets/left_exp%1.png";
    case EndRight:
        return ":/assets/right_exp%1.png";
    case EndUp:
        return ":/assets/up_exp%1.png";
    case EndDown:
        return ":/assets/down_exp%1.png";
    default:
        return ":/assets/center_exp%1.png";
    }
}

```

- **Purpose:**
    
    Returns the appropriate file path template for explosion animation frames based on the explosion type.
    
- **Key Steps:**
    - **Switch Statement:**
        
        Examines the provided `type`:
        
        - **Center:**
            
            Returns the template for a center explosion (e.g., `":/assets/center_exp%1.png"`).
            
        - **Left and Right:**
            
            Both return the same template, likely for horizontal explosions (e.g., `":/assets/x_exp%1.png"`).
            
        - **Up and Down:**
            
            Both return the template for vertical explosions (e.g., `":/assets/y_exp%1.png"`).
            
        - **End Directions:**
            
            Returns distinct templates for the ends of explosion chains (e.g., `":/assets/left_exp%1.png"`, etc.).
            
        - **Default Case:**
            
            Falls back to the center explosion template if an unknown type is provided.
            
- **Usage:**
    
    This method allows the explosion effect to select the correct visual assets for different parts of an explosion, ensuring that the appearance is consistent with its direction and location in the explosion propagation.
    

---

## **4. Method: removeEffect()**

```cpp
void ExplosionEffect::removeEffect() {
    deleteLater();
}

```

- **Purpose:**
    
    Removes the explosion effect from the scene and schedules it for deletion.
    
- **Key Steps:**
    - **deleteLater():**
        
        Calls `deleteLater()`, which marks the object for deletion once control returns to the event loop. This is a safe way to delete QObjects that might still be in use (e.g., connected to signals).
        
- **Usage:**
    
    This method is called after the explosion effect has been visible for the duration specified by `EffectRemovalDelayMs` (via the single-shot timer in the constructor). It ensures that the effect cleans itself up without causing immediate deletion problems.
    

---

## **Overall Summary**

- **ExplosionEffect Creation:**
    
    When a Bomb explodes, an ExplosionEffect is created at a specified position and with a given explosion type.
    
- **Animation Setup:**
    
    The effect determines which explosion frames to use by calling `getFramePathForType()`. It then loads these frames, creates an Animation object, registers it with the object, and starts the animation.
    
- **Automatic Removal:**
    
    A single-shot timer is started in the constructor that calls `removeEffect()` after a delay (set by `EffectRemovalDelayMs`), ensuring the effect is removed from the scene after playing.
    
- **Usage in the Game:**
    
    ExplosionEffect objects are added to the scene by the Bomb class during explosion propagation. They provide a visual representation of the explosion and self-destruct after a brief period.