#!/usr/bin/env python3
"""
Simple Web Server Implementation
Handles HTTP GET requests for HTML files
"""
# import socket module
from socket import *
import sys

# Create a TCP socket
serverSocket = socket(AF_INET, SOCK_STREAM)

# Prepare a server socket
# Fill-in-start
serverPort = 6790
serverSocket.bind(("", serverPort))
serverSocket.listen(1)
# Fill-in-end

while True:
    # Establish the connection
    print("Ready to serve...")
    # Fill-in-start: Accept incoming connection
    connectionSocket, addr = serverSocket.accept()
    # Fill-in-end

    try:
        # Fill-in-start: Receive HTTP request message from client
        message = connectionSocket.recv(1024).decode()
        # Fill-in-end

        # Validate message format
        if not message or len(message.split()) < 2:
            raise IOError

        # Extract filename from HTTP request
        filename = message.split()[1]
        # Add ../static/ to the path since we're running from src/ directory
        filepath = "../static" + filename
        f = open(filepath)
        # Fill-in-start: Read the file content
        outputdata = f.read()
        # Fill-in-end
        f.close()

        # Send one HTTP header line into socket
        # Fill-in-start
        # Determine content type based on file extension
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

        # Send HTTP 200 OK response with content type
        response = f"HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\n\r\n"
        connectionSocket.send(response.encode())
        # Fill-in-end

        # Send the content of the requested file to the client
        connectionSocket.sendall(outputdata.encode())
        connectionSocket.close()

    except IOError:
        # Send response message for file not found
        # Fill-in-start
        errorMessage = "HTTP/1.1 404 Not Found\r\nContent-Type: text/html\r\n\r\n"
        errorMessage += "<html><head><title>404 Not Found</title></head>"
        errorMessage += "<body><h1>404 Not Found</h1>"
        errorMessage += (
            "<p>The requested file was not found on this server.</p></body></html>"
        )
        connectionSocket.send(errorMessage.encode())
        # Fill-in-end

        # Close client socket
        # Fill-in-start
        connectionSocket.close()
        # Fill-in-end

# Close server socket
serverSocket.close()
sys.exit()  # Terminate the program after sending the corresponding data
