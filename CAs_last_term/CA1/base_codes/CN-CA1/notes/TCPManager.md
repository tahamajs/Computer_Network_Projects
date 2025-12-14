
### **Overview**

The TCPManager class is responsible for handling TCP network communication. It works in two modes:

* **Server Mode:** It listens for new incoming client connections.
* **Client Mode:** It connects to an external server.

TCPManager inherits from QThread, so it runs in its own thread with its own event loop. It uses signals and slots to react to network events such as incoming data or disconnections, and it emits a custom signal (`dataReceived`) whenever data is received.

---

### **Constructor**

```cpp
TCPManager::TCPManager(QObject *parent) : QThread(parent)
{
}
```

* **Purpose:**

  The constructor initializes the TCPManager object by calling the QThread constructor.
* **Notes:**

  No explicit initialization of member variables (such as m_server, m_clientSocket, or m_clients) is done here—they are expected to be initialized to null (or default) values.

---

### **run()**

```cpp
void TCPManager::run() {
    exec(); // Start the event loop in this thread
}
```

* **Purpose:**

  Overrides QThread’s run() method to start an event loop.
* **What It Does:**

  * Calls `exec()`, which starts the thread's event loop.
  * This loop allows the thread to process signals and events (e.g., socket read events) independently from the main application thread.

---

### **startServer(quint16 port)**

```cpp
void TCPManager::startServer(quint16 port) {
    if (!m_server) {
        m_server = new QTcpServer;
        connect(m_server, &QTcpServer::newConnection, this, &TCPManager::onNewConnection);
    }
    if (!m_server->listen(QHostAddress::Any, port))
        qDebug() << "Server could not start on port:" << port;
    else
        qDebug() << "Server started on port:" << port;
}
```

* **Purpose:**

  Sets up the TCPManager as a server that listens for incoming connections on the given port.
* **Key Steps:**

  * **Server Initialization:**

    Checks if `m_server` is already created; if not, it instantiates a new QTcpServer.
  * **Signal Connection:**

    Connects the QTcpServer’s `newConnection` signal to the TCPManager’s `onNewConnection()` slot. This ensures that whenever a new connection is pending, the `onNewConnection()` method will be invoked.
  * **Start Listening:**

    Calls `listen()` on the server with `QHostAddress::Any` (to accept connections from any network interface) and the specified port.
  * **Logging:**

    Outputs a message to the debug console whether the server was able to start or not.

---

### **connectToServer(const QString &host, quint16 port)**

```cpp
void TCPManager::connectToServer(const QString &host, quint16 port) {
    if (!m_clientSocket) {
        m_clientSocket = new QTcpSocket;
        connect(m_clientSocket, &QTcpSocket::readyRead, this, &TCPManager::onReadyRead);
        connect(m_clientSocket, &QTcpSocket::disconnected, this, &TCPManager::onDisconnected);
    }
    m_clientSocket->connectToHost(host, port);
}
```

* **Purpose:**

  Sets up the TCPManager as a client and connects to a remote TCP server.
* **Key Steps:**

  * **Client Socket Initialization:**

    Checks if the client socket (`m_clientSocket`) is already created; if not, creates a new QTcpSocket.
  * **Signal Connection:**

    Connects the socket’s `readyRead` signal to the `onReadyRead()` slot (to handle incoming data) and the `disconnected` signal to `onDisconnected()` (to handle when the connection is closed).
  * **Initiate Connection:**

    Calls `connectToHost()` with the provided host and port to establish a connection.

---

### **sendData(const QByteArray &data)**

```cpp
void TCPManager::sendData(const QByteArray &data) {
    if (m_clientSocket && m_clientSocket->state() == QAbstractSocket::ConnectedState) {
        m_clientSocket->write(data);
    }
    for (QTcpSocket *client : m_clients) {
        if (client->state() == QAbstractSocket::ConnectedState) {
            client->write(data);
        }
    }
}
```

* **Purpose:**

  Sends data over the network.
* **Key Steps:**

  * **Client Mode:**

    If `m_clientSocket` exists and is connected, it writes the data to the server.
  * **Server Mode:**

    Iterates through all client sockets in the `m_clients` list (each representing a connected client) and writes the data to each one if they are in a connected state.
* **Usage:**

  This function is used regardless of whether the TCPManager is acting as a client or a server, providing a unified interface to send data.

---

### **onNewConnection()**

```cpp
void TCPManager::onNewConnection() {
    QTcpSocket *client = m_server->nextPendingConnection();
    connect(client, &QTcpSocket::readyRead, this, &TCPManager::onReadyRead);
    connect(client, &QTcpSocket::disconnected, this, &TCPManager::onDisconnected);
    m_clients.append(client);
    qDebug() << "New TCP client connected.";
}
```

* **Purpose:**

  Handles the event when a new client connects to the server.
* **Key Steps:**

  * **Accept Connection:**

    Calls `nextPendingConnection()` on the QTcpServer to retrieve the new client’s socket.
  * **Connect Client Signals:**

    Connects the new client’s `readyRead` signal to the `onReadyRead()` slot and its `disconnected` signal to the `onDisconnected()` slot.
  * **Store the Connection:**

    Adds the new client socket to the `m_clients` list.
  * **Logging:**

    Outputs a debug message indicating that a new TCP client has connected.

---

### **onReadyRead()**

```cpp
void TCPManager::onReadyRead() {
    QTcpSocket *socket = qobject_cast<QTcpSocket*>(sender());
    if (socket) {
        QByteArray data = socket->readAll();
        emit dataReceived(data);
    }
}
```

* **Purpose:**

  Handles incoming data from any socket (client or server).
* **Key Steps:**

  * **Identify Sender:**

    Uses `qobject_cast` on `sender()` (the object that emitted the signal) to determine which QTcpSocket received the data.
  * **Read Data:**

    Reads all available data from the socket using `readAll()`.
  * **Emit Data:**

    Emits the custom signal `dataReceived(data)`, passing along the received data for further processing by other parts of the application.

---

### **onDisconnected()**

```cpp
void TCPManager::onDisconnected() {
    QTcpSocket *socket = qobject_cast<QTcpSocket*>(sender());
    if (socket) {
        m_clients.removeAll(socket);
        socket->deleteLater();
        qDebug() << "TCP client disconnected.";
    }
}
```

* **Purpose:**

  Cleans up when a client disconnects from the server.
* **Key Steps:**

  * **Identify Sender:**

    Uses `qobject_cast` on `sender()` to get the QTcpSocket that has been disconnected.
  * **Remove Connection:**

    Removes the socket from the `m_clients` list.
  * **Schedule Deletion:**

    Calls `deleteLater()` on the socket to safely delete it once control returns to the event loop.
  * **Logging:**

    Outputs a debug message indicating that a TCP client has disconnected.

---

### **Summary**

* **Threading:**

  TCPManager runs in its own thread. The overridden `run()` method starts an event loop with `exec()`, ensuring that network events are handled asynchronously.
* **Server Functionality:**

  * **startServer()** creates a QTcpServer, sets it to listen on a specified port, and connects its new connection signal.
  * **onNewConnection()** accepts new connections, connects their signals, and adds them to a list.
* **Client Functionality:**

  * **connectToServer()** creates a QTcpSocket, connects necessary signals, and initiates a connection to a remote host.
* **Data Transmission:**

  **sendData()** sends data using either the client socket (if connected as a client) or broadcasts it to all connected clients (if running as a server).
* **Event Handling:**

  * **onReadyRead()** is invoked when any socket has data to read and emits a `dataReceived` signal.
  * **onDisconnected()** cleans up sockets when clients disconnect.
