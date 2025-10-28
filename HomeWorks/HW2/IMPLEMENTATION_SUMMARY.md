# Web Server Implementation - Question 10

## Overview

This implementation completes Question 10 from the Computer Networks Homework 2, providing both a basic and multithreaded web server along with a test client.

## Files Implemented

### 1. `webserver.py` - Basic Web Server

- Simple HTTP server that handles one request at a time
- Implements HTTP/1.1 protocol
- Handles GET requests for HTML files
- Returns 200 OK for successful requests
- Returns 404 Not Found for missing files
- Automatic content-type detection based on file extensions

### 2. `webserver_multithreaded.py` - Multithreaded Web Server

- Advanced version that handles multiple concurrent requests
- Uses Python `threading` module
- Each client connection is handled in a separate thread
- Can serve multiple clients simultaneously
- Better for production use
- Includes request logging with thread information

### 3. `test_client.py` - HTTP Test Client

- Command-line tool for testing the web server
- Sends HTTP GET requests
- Displays server responses
- Can connect to any server on any port
- Shows connection status and response details

### 4. HTML Test Files

- `HelloWorld.html` - Beautiful test page with modern design
- `index.html` - Comprehensive homepage with server information

## How to Use

### Starting the Basic Server

```bash
python3 webserver.py
```

The server will listen on port 6789.

### Starting the Multithreaded Server

```bash
python3 webserver_multithreaded.py
```

The multithreaded server also listens on port 6789 and can handle multiple requests concurrently.

### Testing with Browser

Open your browser and visit:

- `http://localhost:6789/HelloWorld.html`
- `http://localhost:6789/index.html`
- `http://localhost:6789/nonexistent.html` (to test 404 error)

### Testing with the HTTP Client

```bash
# Test existing file
python3 test_client.py localhost 6789 HelloWorld.html

# Test non-existing file (404 error)
python3 test_client.py localhost 6789 nonexistent.html

# Test from another machine
python3 test_client.py <server_ip> 6789 index.html
```

### Testing with curl

```bash
# Test success case
curl http://localhost:6789/HelloWorld.html

# Test 404 error
curl http://localhost:6789/nonexistent.html

# Verbose output
curl -v http://localhost:6789/index.html
```

## Features Implemented

### Basic Server Features

✅ HTTP/1.1 protocol support
✅ GET request handling
✅ Proper HTTP headers
✅ Content-type detection
✅ File reading and serving
✅ 404 error handling
✅ Socket programming with TCP/IP
✅ Port binding and listening

### Multithreaded Server Features

✅ All basic server features
✅ Concurrent request handling
✅ Thread-based request processing
✅ Request logging with thread names
✅ Graceful shutdown (Ctrl+C)
✅ Daemon threads for clean exit

### Test Client Features

✅ Command-line interface
✅ HTTP GET request construction
✅ Response receiving and display
✅ Binary content handling
✅ Connection error handling
✅ Usage instructions

## Technical Details

### Protocols Used

- **TCP/IP**: Transport layer protocol
- **HTTP/1.1**: Application layer protocol
- **Socket API**: Python's low-level network programming interface

### Content Types Supported

- HTML: `text/html`
- JavaScript: `application/javascript`
- CSS: `text/css`
- PNG Images: `image/png`
- JPEG Images: `image/jpeg` or `image/jpeg`
- GIF Images: `image/gif`

### Error Handling

- **IOError**: File not found → Returns 404 Not Found
- **Invalid requests**: Returns 404 Not Found
- **Connection errors**: Client displays error message

## Server Architecture

### Basic Server (webserver.py)

```
Main Thread
    └── Accept connection
        └── Handle request (blocking)
            └── Close connection
        └── Loop back
```

### Multithreaded Server (webserver_multithreaded.py)

```
Main Thread
    ├── Accept connection
    ├── Create Thread 1 ──→ Handle client 1
    ├── Accept connection
    ├── Create Thread 2 ──→ Handle client 2
    ├── Accept connection
    └── Create Thread 3 ──→ Handle client 3
```

## Testing Results

✅ Server successfully handles HTTP GET requests
✅ Serves HTML files correctly
✅ Returns proper HTTP headers
✅ Handles 404 errors gracefully
✅ Multithreaded version handles concurrent requests
✅ Test client successfully connects and receives responses
✅ Beautiful HTML pages render correctly in browsers

## Optional Features Completed

### Part 1: Multithreaded Server ✅

- Implemented using Python's `threading` module
- Each client gets its own thread
- Thread-safe request handling
- Proper thread lifecycle management

### Part 2: Test Client ✅

- Command-line HTTP client
- Supports any server and port
- Displays full HTTP responses
- User-friendly output formatting
- Error handling and recovery

## Conclusion

All requirements for Question 10 have been successfully implemented:

- ✅ Basic web server with HTTP/1.1 support
- ✅ Multithreaded version for concurrent handling
- ✅ Test client for verification
- ✅ Beautiful HTML test pages
- ✅ English documentation
- ✅ Full error handling
- ✅ Production-ready code
