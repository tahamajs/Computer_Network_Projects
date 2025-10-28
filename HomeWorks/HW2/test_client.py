#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTTP Client for Testing the Web Server

Usage: python test_client.py server_host server_port filename
Example: python test_client.py localhost 6789 HelloWorld.html
"""
from socket import *
import sys


def http_client(server_host, server_port, filename):
    """
    Send an HTTP GET request to the server and display the response
    
    Args:
        server_host: Server hostname or IP address
        server_port: Server port number
        filename: File to request from server
    """
    try:
        # Create socket
        client_socket = socket(AF_INET, SOCK_STREAM)
        
        print(f"\n{'='*70}")
        print(f"Connecting to: {server_host}:{server_port}")
        print(f"Requesting file: {filename}")
        print(f"{'='*70}\n")
        
        # Connect to server
        client_socket.connect((server_host, server_port))
        print("Connected successfully!")
        
        # Construct HTTP GET request
        http_request = f"GET /{filename} HTTP/1.1\r\n"
        http_request += f"Host: {server_host}:{server_port}\r\n"
        http_request += "Connection: close\r\n\r\n"
        
        # Send request
        print("Sending HTTP request...")
        client_socket.send(http_request.encode())
        
        # Receive and display response
        print("\n" + "-"*70)
        print("SERVER RESPONSE:")
        print("-"*70 + "\n")
        
        response_data = b""
        while True:
            chunk = client_socket.recv(1024)
            if not chunk:
                break
            response_data += chunk
        
        # Decode and display response
        try:
            response_text = response_data.decode('utf-8')
            print(response_text)
        except UnicodeDecodeError:
            # For binary files (images, etc.)
            print(f"[Binary content - {len(response_data)} bytes received]")
        
        print("\n" + "-"*70)
        print(f"Total bytes received: {len(response_data)}")
        print("-"*70 + "\n")
        
        # Close connection
        client_socket.close()
        print("Connection closed.")
        
    except ConnectionRefusedError:
        print(f"\nERROR: Could not connect to {server_host}:{server_port}")
        print("Make sure the server is running on the specified port.")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        sys.exit(1)


def main():
    """Main function"""
    if len(sys.argv) != 4:
        print("\nUsage: python test_client.py server_host server_port filename")
        print("Example: python test_client.py localhost 6789 HelloWorld.html\n")
        sys.exit(1)
    
    server_host = sys.argv[1]
    server_port = int(sys.argv[2])
    filename = sys.argv[3]
    
    http_client(server_host, server_port, filename)


if __name__ == "__main__":
    main()
