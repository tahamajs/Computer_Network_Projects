#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <netdb.h>

#define PORT 80  // HTTP typically uses port 80
#define BUFFER_SIZE 4096

int main() {
    int sockfd;
    struct sockaddr_in server_addr;
    struct hostent *server;
    char buffer[BUFFER_SIZE];

    // Server hostname and request details
    const char *hostname = "example.com";  // Change this to any desired host
    const char *http_request = "GET / HTTP/1.1\r\n"
                               "Host: example.com\r\n"
                               "Connection: close\r\n\r\n";

    // Step 1: Create a socket
    sockfd = socket(AF_INET, SOCK_STREAM, 0);
    if (sockfd < 0) {
        perror("Error creating socket");
        exit(EXIT_FAILURE);
    }

    // Step 2: Resolve the host name to an IP address
    server = gethostbyname(hostname);
    if (server == NULL) {
        fprintf(stderr, "Error: No such host\n");
        exit(EXIT_FAILURE);
    }

    // Step 3: Set up the server address structure
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    memcpy(&server_addr.sin_addr.s_addr, server->h_addr, server->h_length);
    server_addr.sin_port = htons(PORT);  // Set the port to 80 for HTTP

    // Step 4: Connect to the server
    if (connect(sockfd, (struct sockaddr *)&server_addr, sizeof(server_addr)) < 0) {
        perror("Error connecting");
        exit(EXIT_FAILURE);
    }

    // Step 5: Send the HTTP GET request
    if (send(sockfd, http_request, strlen(http_request), 0) < 0) {
        perror("Error sending request");
        exit(EXIT_FAILURE);
    }

    // Step 6: Receive the server's response
    memset(buffer, 0, BUFFER_SIZE);
    int received;
    while ((received = recv(sockfd, buffer, BUFFER_SIZE - 1, 0)) > 0) {
        buffer[received] = '\0';  // Null-terminate the response
        printf("%s", buffer);     // Print the server's response
    }

    if (received < 0) {
        perror("Error receiving response");
    }

    // Step 7: Close the socket
    close(sockfd);

    return 0;
}
