#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test client for the webserver
"""
from socket import *
import sys

def test_webserver(filename):
    """Test the webserver by requesting a file"""
    serverName = "localhost"
    serverPort = 6789
    
    # Create socket and connect to server
    clientSocket = socket(AF_INET, SOCK_STREAM)
    clientSocket.connect((serverName, serverPort))
    
    # Send HTTP GET request
    message = f"GET /{filename} HTTP/1.1\r\nHost: localhost:6789\r\n\r\n"
    clientSocket.send(message.encode())
    
    # Receive response
    response = b""
    while True:
        chunk = clientSocket.recv(1024)
        if not chunk:
            break
        response += chunk
    
    # Print response
    print(f"\n{'='*60}")
    print(f"Requested: {filename}")
    print(f"{'='*60}")
    print(response.decode('utf-8', errors='ignore'))
    print(f"{'='*60}\n")
    
    clientSocket.close()

if __name__ == "__main__":
    # Test existing file
    print("Testing existing file: HelloWorld.html")
    test_webserver("HelloWorld.html")
    
    # Test non-existing file
    print("Testing non-existing file: nonexistent.html")
    test_webserver("nonexistent.html")

