#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Multithreaded Web Server
Supports handling multiple client requests simultaneously using threading
"""
from socket import *
import sys
import threading


def handle_client(connection_socket, addr):
    """
    Handle a single client request in a separate thread
    """
    try:
        # Receive HTTP request from client
        message = connection_socket.recv(1024).decode()

        # Check if message is valid
        if not message or len(message.split()) < 2:
            raise IOError

        # Parse filename from HTTP request
        filename = message.split()[1]
        print(f"[{threading.current_thread().name}] Request from {addr}: {filename}")

        # Try to open the file - add ../static/ prefix since we're in src/
        filepath = "../static" + filename
        f = open(filepath, "rb")  # Open in binary mode
        outputdata = f.read()
        f.close()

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

        # Send HTTP headers
        response = f"HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\nContent-Length: {len(outputdata)}\r\n\r\n"
        connection_socket.send(response.encode())

        # Send file content
        connection_socket.send(outputdata)

        print(f"[{threading.current_thread().name}] File sent successfully")
        connection_socket.close()

    except IOError:
        # File not found - send 404 response
        error_message = "HTTP/1.1 404 Not Found\r\nContent-Type: text/html\r\n\r\n"
        error_message += "<html><head><title>404 Not Found</title></head>"
        error_message += "<body><h1>404 Not Found</h1>"
        error_message += (
            "<p>The requested file was not found on this server.</p></body></html>"
        )
        connection_socket.send(error_message.encode())
        print(
            f"[{threading.current_thread().name}] 404 Not Found: {filename if 'filename' in locals() else 'unknown'}"
        )
        connection_socket.close()
    except Exception as e:
        print(f"[{threading.current_thread().name}] Error: {e}")
        connection_socket.close()


def main():
    # Create server socket
    server_socket = socket(AF_INET, SOCK_STREAM)

    # Configure server (REUSE_ADDRESS to avoid "Address already in use" error)
    server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

    # Bind to port
    server_port = 6780
    server_socket.bind(("", server_port))
    server_socket.listen(5)  # Allow up to 5 pending connections
    print(f"Web server listening on port {server_port}...")
    print("Press Ctrl+C to stop the server")

    try:
        while True:
            # Accept incoming connection
            print("\nReady to serve...")
            connection_socket, addr = server_socket.accept()
            print(f"Connection established with {addr}")

            # Create a new thread to handle the client
            client_thread = threading.Thread(
                target=handle_client,
                args=(connection_socket, addr),
                name=f"Thread-{threading.active_count()}",
            )
            client_thread.daemon = True  # Thread dies when main program exits
            client_thread.start()
            print(f"Active threads: {threading.active_count()}")

    except KeyboardInterrupt:
        print("\n\nShutting down server...")
    finally:
        server_socket.close()
        print("Server closed.")


if __name__ == "__main__":
    main()
