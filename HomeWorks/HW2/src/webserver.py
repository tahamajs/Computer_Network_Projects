from socket import *
import sys

serverSocket = socket(AF_INET, SOCK_STREAM)

serverPort = 6791
serverSocket.bind(("", serverPort))
serverSocket.listen(1)

while True:
    print("Ready to serve...")
    connectionSocket, addr = serverSocket.accept()

    try:
        message = connectionSocket.recv(1024).decode()
        if not message or len(message.split()) < 2:
            raise IOError

        filename = message.split()[1]
        filepath = "../static" + filename
        f = open(filepath)
        outputdata = f.read()
        f.close()

        content_type = "text/html"
        if filename.endswith(".js"):
            content_type = "application/javascript"
        elif filename.endswith(".css"):
            content_type = "text/css"
        elif filename.endswith(".png"):
            content_type = "image/png"
        elif filename.endswith(".jpg") or filename.endswith(".jpeg"):
            content_type = "image/jpeg"
        elif filename.endswith(".gif"):
            content_type = "image/gif"

        response = f"HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\n\r\n"
        connectionSocket.send(response.encode())
        connectionSocket.sendall(outputdata.encode())
        connectionSocket.close()

    except IOError:
        errorMessage = "HTTP/1.1 404 Not Found\r\nContent-Type: text/html\r\n\r\n"
        errorMessage += "<html><head><title>404 Not Found</title></head>"
        errorMessage += "<body><h1>404 Not Found</h1>"
        errorMessage += (
            "<p>The requested file was not found on this server.</p></body></html>"
        )
        connectionSocket.send(errorMessage.encode())
        connectionSocket.close()

