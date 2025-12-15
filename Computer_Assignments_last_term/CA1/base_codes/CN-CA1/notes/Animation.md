
### **1. Constructor: Animation::Animation(...)**

```cpp
Animation::Animation(const QString& name,
                     const QList<QPixmap>& frames,
                     int frameDurationMs,
                     QObject* parent)
    : QObject(parent),
      m_frames(frames),
      m_frameDurationMs(frameDurationMs),
      m_currentFrameIndex(0),
      m_timer(std::make_unique<QTimer>(this)),
      m_name(name)
{
    validateFrames();
    setupTimer();
}
```

* **Purpose:**

  Initializes a new Animation object.
* **Key Steps:**

  * **Base Class Initialization:**

    Calls `QObject(parent)` to allow signal/slot functionality.
  * **Member Initializations:**

    * `m_frames` stores the list of pixmap frames for the animation.
    * `m_frameDurationMs` holds the duration (in milliseconds) that each frame is displayed.
    * `m_currentFrameIndex` is initialized to 0 so that the animation starts from the first frame.
    * `m_timer` is created using `std::make_unique<QTimer>(this)`, which will drive the frame updates.
    * `m_name` stores the animation’s name.
  * **Validation and Timer Setup:**

    * `validateFrames()` is called to check if the animation has any frames.
    * `setupTimer()` sets up the timer to call `advanceFrame()` periodically.

---

### **2. Method: start()**

```cpp
void Animation::start()
{
    if (!m_frames.isEmpty() && !m_timer->isActive()) {
        m_timer->start(m_frameDurationMs);
    }
}
```

* **Purpose:**

  Begins the animation.
* **Key Points:**

  * Checks if there are any frames in the animation and if the timer is not already running.
  * If both conditions are met, starts the timer with an interval defined by `m_frameDurationMs`.

    Each timeout will trigger a frame advance.

---

### **3. Method: stop()**

```cpp
void Animation::stop()
{
    m_timer->stop();
}
```

* **Purpose:**

  Stops the animation by stopping the timer.
* **Key Point:**

  Once stopped, the timer no longer triggers frame changes until the animation is started again.

---

### **4. Method: reset()**

```cpp
void Animation::reset()
{
    stop();
    m_currentFrameIndex = 0;
}
```

* **Purpose:**

  Resets the animation to its initial state.
* **Key Steps:**

  * First, stops the animation (ensuring the timer is stopped).
  * Sets `m_currentFrameIndex` back to 0 so that the next time the animation starts, it begins from the first frame.

---

### **5. Method: isRunning() const**

```cpp
bool Animation::isRunning() const
{
    return m_timer->isActive();
}
```

* **Purpose:**

  Provides a way to check if the animation is currently running.
* **Key Point:**

  Returns `true` if the timer is active, indicating the animation is in progress.

---

### **6. Method: currentFrame() const**

```cpp
const QPixmap& Animation::currentFrame() const
{
    static const QPixmap emptyPixmap;
    return m_frames.isEmpty() ? emptyPixmap : m_frames[m_currentFrameIndex];
}
```

* **Purpose:**

  Returns the pixmap for the current frame of the animation.
* **Key Steps:**

  * Checks if `m_frames` is empty.
  * If empty, returns a static empty QPixmap.
  * Otherwise, returns the pixmap at the current index (`m_currentFrameIndex`).

---

### **7. Method: getName() const**

```cpp
QString Animation::getName() const
{
    return m_name;
}
```

* **Purpose:**

  Returns the name of the animation.
* **Key Point:**

  Simply returns the stored animation name, which can be used for identification when managing multiple animations.

---

### **8. Static Method: loadFrames(const QString& pathTemplate, int frameCount)**

```cpp
QList<QPixmap> Animation::loadFrames(const QString& pathTemplate, int frameCount)
{
    QList<QPixmap> frames;
    for (int i = 1; i <= frameCount; ++i) {
        QString framePath = pathTemplate.arg(i);
        QPixmap frame(framePath);
        if (frame.isNull()) {
            qWarning() << "Failed to load frame:" << framePath;
        } else {
            frames.append(frame);
        }
    }
    return frames;
}
```

* **Purpose:**

  Loads a sequence of pixmap frames for an animation using a file path template.
* **Key Steps:**

  * Iterates from 1 through `frameCount`.
  * For each iteration:
    * Constructs the frame’s file path by replacing `%1` in the template with the current number.
    * Loads the pixmap.
    * If the pixmap fails to load (`isNull()` returns true), logs a warning.
    * Otherwise, appends the pixmap to the list of frames.
  * Returns the list of successfully loaded frames.

---

### **9. Method: advanceFrame()**

```cpp
void Animation::advanceFrame()
{
    if (!m_frames.isEmpty()) {
        m_currentFrameIndex = (m_currentFrameIndex + 1) % m_frames.size();
        emit frameChanged();
    }
}
```

* **Purpose:**

  Advances the animation to the next frame.
* **Key Steps:**

  * Checks if there are any frames available.
  * Increments `m_currentFrameIndex` by one.

    The modulo operation ensures that when the end is reached, it wraps back to the first frame.
  * Emits the `frameChanged` signal, notifying connected objects (e.g., a GameObject) that they should update their displayed frame.

---

### **10. Method: validateFrames() const**

```cpp
void Animation::validateFrames() const
{
    if (m_frames.isEmpty()) {
        qWarning() << "Animation" << m_name << "has no frames.";
    }
}
```

* **Purpose:**

  Checks that the animation has at least one frame.
* **Key Point:**

  Logs a warning message if `m_frames` is empty, which can help catch issues where the animation data is missing or failed to load.

---

### **11. Method: setupTimer()**

```cpp
void Animation::setupTimer()
{
    m_timer->setSingleShot(false);
    connect(m_timer.get(), &QTimer::timeout, this, &Animation::advanceFrame);
}
```

* **Purpose:**

  Configures the timer that controls frame updates.
* **Key Steps:**

  * Sets the timer to be non-single-shot (i.e., it will repeatedly time out).
  * Connects the timer’s `timeout` signal to the `advanceFrame()` slot so that every timeout event advances the animation frame.

---

### **Overall Summary**

* **Animation Data and Management:**

  The Animation class manages a sequence of QPixmap frames, cycling through them with a QTimer. It can start, stop, reset, and report its status.
* **Frame Loading:**

  A static method is provided to load frames based on a file path template, facilitating easy setup of animations from numbered image files.
* **Timer Control:**

  A QTimer is set up to repeatedly call `advanceFrame()`, which cycles through the frames and emits a signal (`frameChanged`) to update the display.
* **Usage:**

  When integrated with a GameObject (or similar class), the Animation object provides dynamic, frame-based visual effects by notifying the GameObject to update its pixmap whenever the frame changes.
