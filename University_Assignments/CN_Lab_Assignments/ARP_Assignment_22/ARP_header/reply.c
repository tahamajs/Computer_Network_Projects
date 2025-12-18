#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>          
#include <string.h>           
#include <netdb.h>            
#include <sys/ioctl.h>        
#include <bits/ioctls.h>      
#include <net/if.h>           
#include <netinet/in.h>      
#include <netinet/ip.h>       
#include <arpa/inet.h>       
#include <sys/types.h>       
#include <sys/socket.h>       
#include <linux/if_ether.h>   
#include <linux/if_packet.h>  
#include <net/ethernet.h>
 
#include <errno.h>          
 
// Define an struct for ARP header
typedef struct _arp_hdr arp_hdr;
struct _arp_hdr 
{
    uint16_t htype;
    uint16_t ptype;
    uint8_t hlen;
    uint8_t plen;
    uint16_t opcode;
    uint8_t sender_mac[6];
    uint8_t sender_ip[4];
    uint8_t target_mac[6];
    uint8_t target_ip[4];
};
 
// Define some constants.
#define ETH_HDRLEN 14      // Ethernet header length
#define IP4_HDRLEN 20      // IPv4 header length
#define ARP_HDRLEN 28      // ARP header length
#define ARPOP_REQUEST 1    // Taken from <linux/if_arp.h>
#define ARPOP_REPLY 2         // Taken from <linux/if_arp.h>
 
// Function prototypes
char *allocate_strmem (int);
uint8_t *allocate_ustrmem (int);
 
int
main (int argc, char **argv)
{
    int i, sd, status, bytes;
    char *interface, *target_ip_str;
    uint8_t *ether_frame;
    arp_hdr *arphdr;
    struct sockaddr_ll device;
    struct ifreq ifr;
    uint8_t *src_mac, *src_ip;

    // Allocate memory for various arrays.
    src_mac = allocate_ustrmem (6);
    src_ip = allocate_ustrmem (4);
    ether_frame = allocate_ustrmem (IP_MAXPACKET);
    interface = allocate_strmem (40);

    // Get interface name from command line argument.
    if (argc > 1) {
        strcpy(interface, argv[1]);
    } else {
        strcpy(interface, "eno1"); // Default interface
    }

    // Submit request for a socket descriptor to look up interface.
    if ((sd = socket (AF_INET, SOCK_RAW, IPPROTO_RAW)) < 0) {
        perror ("socket() failed to get socket descriptor for testing an interface");
        exit (EXIT_FAILURE);
    }

    // Use ioctl() to look up interface name and get its MAC address.
    memset (&ifr, 0, sizeof (ifr));
    snprintf (ifr.ifr_name, sizeof (ifr.ifr_name), "%s", interface);
    if (ioctl (sd, SIOCGIFHWADDR, &ifr) < 0) {
        perror ("ioctl() failed to get interface MAC address ");
        exit (EXIT_FAILURE);
    }
    memcpy (src_mac, ifr.ifr_hwaddr.sa_data, 6 * sizeof (uint8_t));

    // Use ioctl() to look up interface name and get its IP address.
    if (ioctl (sd, SIOCGIFADDR, &ifr) < 0) {
        perror ("ioctl() failed to get interface IP address ");
        exit (EXIT_FAILURE);
    }
    memcpy (src_ip, &((struct sockaddr_in *) &ifr.ifr_addr)->sin_addr, 4 * sizeof (uint8_t));
    close (sd);

    printf("MAC address for interface %s is ", interface);
    for (i=0; i<5; i++) {
        printf ("%02x:", src_mac[i]);
    }
    printf ("%02x\n", src_mac[5]);
    printf ("IP address for interface %s is %u.%u.%u.%u\n", interface, src_ip[0], src_ip[1], src_ip[2], src_ip[3]);

    // Find interface index from interface name and store index in
    // struct sockaddr_ll device, which will be used as an argument of sendto().
    memset (&device, 0, sizeof (device));
    device.sll_ifindex = if_nametoindex (interface);
    device.sll_family = AF_PACKET;
    device.sll_halen = 6;
    memcpy (device.sll_addr, src_mac, 6 * sizeof (uint8_t));

    // Submit request for a raw socket descriptor.
    if ((sd = socket (PF_PACKET, SOCK_RAW, htons (ETH_P_ALL))) < 0) 
    {
        perror ("socket() failed ");
        exit (EXIT_FAILURE);
    }

    printf("Listening for ARP requests on interface %s...\n", interface);

    // Listen for incoming ethernet frame from socket sd.
    // We expect an ARP ethernet frame of the form:
    //     MAC (6 bytes) + MAC (6 bytes) + ethernet type (2 bytes)
    //     + ethernet data (ARP header) (28 bytes)
    arphdr = (arp_hdr *) (ether_frame + ETH_HDRLEN);

    while (1) {
        if ((bytes = recvfrom (sd, ether_frame, IP_MAXPACKET, 0, NULL, NULL)) < 0) {
            if (errno == EINTR) {
                memset (ether_frame, 0, IP_MAXPACKET * sizeof (uint8_t));
                continue;
            } else {
                perror ("recvfrom() failed:");
                exit (EXIT_FAILURE);
            }
        }

        // Check if it\'s an ARP request and for our IP
        if ((((ether_frame[12]) << 8) + ether_frame[13] == ETH_P_ARP) &&
            (ntohs(arphdr->opcode) == ARPOP_REQUEST) &&
            (arphdr->target_ip[0] == src_ip[0] && arphdr->target_ip[1] == src_ip[1] &&
             arphdr->target_ip[2] == src_ip[2] && arphdr->target_ip[3] == src_ip[3]))
        {
            printf ("\nReceived ARP Request:\n");
            printf ("Sender MAC: %02x:%02x:%02x:%02x:%02x:%02x\n", 
                    arphdr->sender_mac[0], arphdr->sender_mac[1], arphdr->sender_mac[2],
                    arphdr->sender_mac[3], arphdr->sender_mac[4], arphdr->sender_mac[5]);
            printf ("Sender IP: %u.%u.%u.%u\n",
                    arphdr->sender_ip[0], arphdr->sender_ip[1], arphdr->sender_ip[2], arphdr->sender_ip[3]);
            printf ("Target MAC: %02x:%02x:%02x:%02x:%02x:%02x\n", 
                    arphdr->target_mac[0], arphdr->target_mac[1], arphdr->target_mac[2],
                    arphdr->target_mac[3], arphdr->target_mac[4], arphdr->target_mac[5]);
            printf ("Target IP: %u.%u.%u.%u\n",
                    arphdr->target_ip[0], arphdr->target_ip[1], arphdr->target_ip[2], arphdr->target_ip[3]);

            // Construct ARP reply
            arp_hdr arpreplyhdr;
            uint8_t *ether_frame_reply = allocate_ustrmem(IP_MAXPACKET);
            int frame_length_reply;

            // Ethernet header for reply
            memcpy(ether_frame_reply, arphdr->sender_mac, 6 * sizeof(uint8_t)); // Destination MAC is sender's MAC
            memcpy(ether_frame_reply + 6, src_mac, 6 * sizeof(uint8_t));         // Source MAC is our MAC
            ether_frame_reply[12] = ETH_P_ARP / 256;
            ether_frame_reply[13] = ETH_P_ARP % 256;

            // ARP header for reply
            arpreplyhdr.htype = htons(1); // Ethernet
            arpreplyhdr.ptype = htons(ETH_P_IP); // IPv4
            arpreplyhdr.hlen = 6; // MAC length
            arpreplyhdr.plen = 4; // IP length
            arpreplyhdr.opcode = htons(ARPOP_REPLY); // ARP Reply
            memcpy(&arpreplyhdr.sender_mac, src_mac, 6 * sizeof(uint8_t)); // Sender MAC is our MAC
            memcpy(&arpreplyhdr.sender_ip, src_ip, 4 * sizeof(uint8_t));   // Sender IP is our IP
            memcpy(&arpreplyhdr.target_mac, arphdr->sender_mac, 6 * sizeof(uint8_t)); // Target MAC is requester's MAC
            memcpy(&arpreplyhdr.target_ip, arphdr->sender_ip, 4 * sizeof(uint8_t));   // Target IP is requester's IP

            memcpy(ether_frame_reply + ETH_HDRLEN, &arpreplyhdr, ARP_HDRLEN * sizeof(uint8_t));
            frame_length_reply = ETH_HDRLEN + ARP_HDRLEN;

            // Send ARP reply
            if ((bytes = sendto (sd, ether_frame_reply, frame_length_reply, 0, (struct sockaddr *) &device, sizeof (device))) <= 0) 
            {
                perror ("sendto() failed to send ARP reply");
                exit (EXIT_FAILURE);
            }
            printf("Sent ARP reply to %u.%u.%u.%u with MAC %02x:%02x:%02x:%02x:%02x:%02x\n",
                    arpreplyhdr.target_ip[0], arpreplyhdr.target_ip[1], arpreplyhdr.target_ip[2], arpreplyhdr.target_ip[3],
                    src_mac[0], src_mac[1], src_mac[2], src_mac[3], src_mac[4], src_mac[5]);
            free(ether_frame_reply);
        }
    }

    close (sd);
    free (src_mac);
    free (src_ip);
    free (ether_frame);
    free (interface);

    return 0;
}
 
// Allocate memory for an array of unsigned chars.
uint8_t * allocate_ustrmem (int len)
{
    void *tmp;

    if (len <= 0) 
    {
        fprintf (stderr, "ERROR: Cannot allocate memory because len = %i in allocate_ustrmem().\n", len);
        exit (EXIT_FAILURE);
    }

    tmp = (uint8_t *) malloc (len * sizeof (uint8_t));
    if (tmp != NULL) 
    {
        memset (tmp, 0, len * sizeof (uint8_t));
        return (tmp);
    } 
    else 
    {
        fprintf (stderr, "ERROR: Cannot allocate memory for array allocate_ustrmem().\n");
        exit (EXIT_FAILURE);
    }
}

// Allocate memory for an array of chars.
char * allocate_strmem (int len)
{
    void *tmp;

    if (len <= 0) 
    {
        fprintf (stderr, "ERROR: Cannot allocate memory because len = %i in allocate_strmem().\n", len);
        exit (EXIT_FAILURE);
    }

    tmp = (char *) malloc (len * sizeof (char));
    if (tmp != NULL) 
    {
        memset (tmp, 0, len * sizeof (char));
        return (tmp);
    } 
    else 
    {
        fprintf (stderr, "ERROR: Cannot allocate memory for array allocate_strmem().\n");
        exit (EXIT_FAILURE);
    }
}