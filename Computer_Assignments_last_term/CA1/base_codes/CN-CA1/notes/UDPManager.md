
### **1. Constructor: UDPManager::UDPManager(QObject *parent)**

```cpp
UDPManager::UDPManager(QObject *parent) : QThread(parent)
{
}
```

* **Purpose:**

  Initializes the UDPManager object.
* **Details:**

  * Inherits from QThread and calls the parent QThread constructor with the given parent.
  * No additional member initialization is explicitly done here (members like `m_socket` are assumed to be initialized to default values, such as nullptr).

---

### **2. run()**

```cpp
void UDPManager::run() {
    exec();
}
```

* **Purpose:**

  Overrides QThread’s run() method to start the event loop.
* **Details:**

  * The `exec()` function starts the thread's event loop, allowing the UDPManager to process signals (like readyRead) and other events on this separate thread.

---

### **3. bindSocket(quint16 port)**

```cpp
void UDPManager::bindSocket(quint16 port) {
    if (!m_socket) {
        m_socket = new QUdpSocket;
        connect(m_socket, &QUdpSocket::readyRead, this, &UDPManager::onReadyRead);
    }
    if (!m_socket->bind(QHostAddress::Any, port))
        qDebug() << "Failed to bind UDP socket on port:" << port;
    else
        qDebug() << "UDP socket bound on port:" << port;
}
```

* **Purpose:**

  Creates and binds the UDP socket to a specified port.
* **Details:**

  * **Socket Creation:**

    Checks if `m_socket` is already created. If not, it creates a new QUdpSocket.
  * **Signal Connection:**

    Connects the socket's `readyRead` signal to the `onReadyRead()` slot. This allows the UDPManager to be notified when new datagrams arrive.
  * **Binding:**

    Attempts to bind the socket to any available network interface on the specified port (`QHostAddress::Any`).
  * **Logging:**

    Uses `qDebug()` to log whether the socket binding was successful or failed.

---

### **4. setPeer(const QString &host, quint16 port)**

```cpp
void UDPManager::setPeer(const QString &host, quint16 port) {
    m_peerAddress = QHostAddress(host);
    m_peerPort = port;
}
```

* **Purpose:**

  Sets the remote peer’s address and port.
* **Details:**

  * Converts the provided host string to a QHostAddress and stores it in `m_peerAddress`.
  * Stores the provided port in `m_peerPort`.
  * This information is used when sending data with the UDP socket.

---

### **5. sendData(const QByteArray &data)**

```cpp
void UDPManager::sendData(const QByteArray &data) {
    if (m_socket && !m_peerAddress.isNull()) {
        m_socket->writeDatagram(data, m_peerAddress, m_peerPort);
    }
}
```

* **Purpose:**

  Sends a datagram to the remote peer.
* **Details:**

  * Checks if the UDP socket (`m_socket`) exists and that the peer address is valid (not null).
  * Uses `writeDatagram()` to send the provided data to the peer specified by `m_peerAddress` and `m_peerPort`.

---

### **6. onReadyRead()**

```cpp
void UDPManager::onReadyRead() {
    while (m_socket && m_socket->hasPendingDatagrams()) {
        QByteArray buffer;
        buffer.resize(int(m_socket->pendingDatagramSize()));
        m_socket->readDatagram(buffer.data(), buffer.size());
        emit dataReceived(buffer);
    }
}
```

* **Purpose:**

  Handles incoming UDP datagrams.
* **Details:**

  * **Loop Through Datagrams:**

    Uses a while loop to process all pending datagrams (in case multiple are available).
  * **Buffer Preparation:**

    Resizes a QByteArray (`buffer`) to the size of the next pending datagram.
  * **Reading Data:**

    Calls `readDatagram()` to read the data into the buffer.
  * **Signal Emission:**

    Emits the custom signal `dataReceived(buffer)`, passing the received data so that the rest of your application can handle it.

---

### **Overall Summary**

* **Threading:**

  UDPManager subclasses QThread, so it runs in a dedicated thread with its own event loop (started by calling `exec()` in `run()`).
* **Socket Binding:**

  The `bindSocket()` function creates and binds a QUdpSocket to a specified port. It also sets up the connection so that incoming datagrams trigger the `onReadyRead()` slot.
* **Peer Management:**

  The `setPeer()` method stores the remote peer's address and port, which are later used when sending data with `sendData()`.
* **Data Transmission and Reception:**

  * **Sending:**

    `sendData()` uses the socket to send a datagram to the designated peer.
  * **Receiving:**

    `onReadyRead()` processes all pending datagrams and emits a `dataReceived` signal containing the data for further processing.
