# Assignment 1: Non-blocking Web Server

## Overview

This assignment implements a basic web server in C, designed to handle HTTP/1.0 requests. The goal is to create a non-blocking server capable of managing multiple client connections concurrently.

## Features

- Handles HTTP GET and HEAD requests.
- Serves static files from the `/public` directory.
- Implements basic error handling (e.g., 400 Bad Request, 404 Not Found, 501 Not Implemented).

## Files

- `config.h`: Configuration parameters (port, buffer sizes, resource path).
- `web_server.c`: Main server logic (to be updated for non-blocking I/O).
- `helpers.h`: Header for helper functions.
- `helpers.c`: Implementation of helper functions (HTTP request parsing, resource sending, validation).
- `httpreq.h`: Structure definition for HTTP requests.
- `public/index.html`: Default HTML file served by the server.

## Setup and Run (To be updated after non-blocking implementation)

1. Compile the server: `make` (after Makefile is created).
2. Run the server: `./web_server [port]` (e.g., `./web_server 8080`).
3. Access in browser: `http://localhost:8080/index.html`

## Current Status

The current implementation uses a `fork()`-based approach for concurrency, which is blocking per child process. The task is to refactor this to a truly non-blocking server using `select()` or `poll()`.
