
### **Overview**

The `GameObject` class serves as a base class for any in-game graphical objects that use animations. It inherits from both `QObject` (for signal-slot functionality) and `QGraphicsPixmapItem` (to display pixmap graphics in a QGraphicsScene). It holds and manages animations through a collection (likely a QMap) that maps animation names to `Animation` objects. The class provides functions to add, play, stop animations, and update the displayed frame when an animation advances.

---

### **Constructor: GameObject::GameObject(...)**

```cpp
GameObject::GameObject(const QPixmap &sprite, QGraphicsItem *parent)
    : QObject(), QGraphicsPixmapItem(sprite, parent), m_currentAnimation(nullptr)
{
    setFlag(QGraphicsItem::ItemIsFocusable, false);
}
```

* **Purpose:**

  Initializes the game object with a sprite (image) and an optional parent graphics item.
* **Key Points:**

  * **Base Classes Initialization:**

    The constructor calls the default `QObject` constructor and initializes the `QGraphicsPixmapItem` with the given sprite and parent.
  * **Member Initialization:**

    `m_currentAnimation` is set to `nullptr` indicating no animation is active initially.
  * **Item Flag:**

    The object is set not to be focusable (`ItemIsFocusable` is false), meaning it won’t capture keyboard events by default.

---

### **Function: addAnimation(Animation *animation)**

```cpp
void GameObject::addAnimation(Animation *animation)
{
    if (!animation) return;
    m_animations.insert(animation->getName(), animation);
    connect(animation, &Animation::frameChanged, this, &GameObject::updateFrame);
}
```

* **Purpose:**

  Adds an animation to the object’s collection.
* **Key Points:**

  * **Null Check:**

    Immediately returns if the passed `animation` pointer is null.
  * **Storing the Animation:**

    Inserts the animation into `m_animations` (a container keyed by the animation name, retrieved via `animation->getName()`).
  * **Signal-Slot Connection:**

    Connects the animation’s `frameChanged` signal to this object’s `updateFrame()` slot.

    This means every time the animation advances to a new frame, `updateFrame()` will be triggered to update the displayed pixmap.

---

### **Function: playAnimation(const QString &name)**

```cpp
void GameObject::playAnimation(const QString &name)
{
    auto it = m_animations.find(name);
    if (it == m_animations.end()) {
        qWarning() << "Animation" << name << "not found!";
        return;
    }
  
    if (m_currentAnimation) {
        m_currentAnimation->stop();
    }
  
    m_currentAnimation = it.value();
    m_currentAnimation->reset();
    m_currentAnimation->start();
    setPixmap(m_currentAnimation->currentFrame());
}
```

* **Purpose:**

  Starts playing an animation with the specified name.
* **Key Points:**

  * **Lookup:**

    Searches `m_animations` for the animation with the given name.

    If not found, logs a warning and exits.
  * **Stopping Previous Animation:**

    If an animation is already playing (i.e., `m_currentAnimation` is not null), it stops it.
  * **Setting the New Animation:**

    Updates `m_currentAnimation` to the found animation.
  * **Reset and Start:**

    Resets the animation (so it starts from its beginning) and then starts it.
  * **Updating the Display:**

    Immediately sets the pixmap of the GameObject to the first frame of the new animation using `setPixmap()`.

---

### **Function: stopAnimation()**

```cpp
void GameObject::stopAnimation()
{
    if (m_currentAnimation) {
        m_currentAnimation->stop();
        m_currentAnimation = nullptr;
    }
}
```

* **Purpose:**

  Stops any currently playing animation.
* **Key Points:**

  * Checks if there is an active animation (i.e., `m_currentAnimation` is not null).
  * If so, calls `stop()` on the animation to halt it.
  * Sets `m_currentAnimation` to `nullptr` to indicate that no animation is active.

---

### **Function: updateFrame()**

```cpp
void GameObject::updateFrame()
{
    if (m_currentAnimation) {
        setPixmap(m_currentAnimation->currentFrame());
    }
}
```

* **Purpose:**

  Updates the displayed frame of the GameObject.
* **Key Points:**

  * This slot is called when the current animation’s frame changes (because it was connected in `addAnimation()`).
  * It checks if there is an active animation.
  * Calls `currentFrame()` on the active animation to get the new pixmap and updates the GameObject’s pixmap using `setPixmap()`.

---

### **Overall Summary**

* **Design:**

  The `GameObject` class is built to manage animated graphics. It stores multiple animations and allows switching between them. Each time an animation updates its frame, `updateFrame()` is called to refresh the object's display.
* **Usage:**

  * **Adding an Animation:**

    Call `addAnimation()` with a valid Animation pointer.
  * **Playing an Animation:**

    Call `playAnimation()` with the name of the desired animation.
  * **Stopping Animation:**

    Use `stopAnimation()` to halt any active animation.
  * **Automatic Updates:**

    When the animation advances a frame, `updateFrame()` ensures that the GameObject's pixmap reflects the current frame of the animation.
