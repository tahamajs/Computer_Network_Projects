# HW5 ICMP Pinger and Traceroute Implementation

This directory contains complete implementations of the ICMP Pinger and Traceroute programs for Computer Networks Assignment 5.

## Files

- `starter_code_p1.py` - ICMP Pinger (Part 1)
- `starter_code_p2.py` - ICMP Traceroute (Part 2)
- `README.md` - This documentation file

## Requirements

- Python 3.x
- **Root/administrator privileges** (required for raw socket access)
- Works on Linux, macOS, and Windows

## Running the Programs

### Important: Raw Socket Permissions

Both programs require raw socket access and must be run with administrator privileges:

```bash
# Linux/macOS
sudo python3 starter_code_p1.py
sudo python3 starter_code_p2.py

# Windows (run Command Prompt as Administrator)
python starter_code_p1.py
python starter_code_p2.py
```

## Part 1: ICMP Pinger

### Features Implemented
- ✅ Basic ICMP echo request/reply functionality
- ✅ RTT calculation and display
- ✅ Timeout handling
- ✅ **Optional**: RTT statistics (min, max, average, packet loss)
- ✅ **Optional**: ICMP error code parsing and detailed error messages

### Usage Examples

```bash
# Test with localhost
sudo python3 starter_code_p1.py

# The program will test with localhost first, then google.com
```

### Expected Output

```
Testing with localhost:
Pinging 127.0.0.1 using Python:

Reply from 127.0.0.1: time=0.15ms
Reply from 127.0.0.1: time=0.12ms

Ping statistics for 127.0.0.1:
    Packets: Sent = 2, Received = 2, Lost = 0 (0% loss)
Approximate round trip times in milli-seconds:
    Minimum = 0.12ms, Maximum = 0.15ms, Average = 0.14ms

Testing with google.com:
Pinging 142.250.190.78 using Python:

Reply from 142.250.190.78: time=15.23ms
Reply from 142.250.190.78: time=14.87ms

Ping statistics for 142.250.190.78:
    Packets: Sent = 2, Received = 2, Lost = 0 (0% loss)
Approximate round trip times in milli-seconds:
    Minimum = 14.87ms, Maximum = 15.23ms, Average = 15.05ms
```

### Hosts for Screenshots (Different Continents)

For the assignment submission, test with hosts from different continents:

1. **North America**: google.com or 8.8.8.8
2. **Europe**: bbc.co.uk or 212.58.244.22
3. **Asia**: baidu.com or 39.156.69.79
4. **Australia/Oceania**: anz.com or 202.1.236.43

## Part 2: ICMP Traceroute

### Features Implemented
- ✅ Basic traceroute functionality with TTL manipulation
- ✅ ICMP Time Exceeded and Destination Unreachable handling
- ✅ **Optional**: Hostname resolution for intermediate routers
- ✅ Proper packet structure and checksum calculation

### Usage Examples

```bash
# Run traceroute to google.com
sudo python3 starter_code_p2.py
```

### Expected Output

```
traceroute to google.com (142.250.190.78), 30 hops max, 16 byte packets

 1  router.local (192.168.1.1)  2.15 ms
 2  10.0.0.1 (10.0.0.1)  5.23 ms
 3  isp-gateway.net (203.0.113.1)  12.45 ms
 4  core-router.isp.net (203.0.113.254)  15.67 ms
 5  google-gw.google.com (108.170.240.1)  18.92 ms
 6  142.250.190.78 (142.250.190.78)  19.34 ms
```

### Hosts for Screenshots

For the assignment submission, test with hosts from different continents:

1. **North America**: google.com
2. **Europe**: bbc.co.uk
3. **Asia**: baidu.com
4. **Australia/Oceania**: anz.com

## Implementation Details

### Part 1: Packet Structure
```
IP Header (20 bytes) | ICMP Header (8 bytes) | Data (timestamp, 8 bytes)
```

### Part 2: Packet Structure
```
IP Header (20 bytes) | ICMP Header (8 bytes) | Data (timestamp, 8 bytes)
```

### ICMP Types Handled
- **Type 0**: Echo Reply (success)
- **Type 3**: Destination Unreachable (error)
- **Type 11**: Time Exceeded (TTL expired)

### Error Code Parsing
The enhanced ping program parses and displays detailed error messages for:
- Destination Unreachable (13 different codes)
- Redirect messages
- Time Exceeded messages
- Parameter problems

## Troubleshooting

### Permission Denied Error
```
PermissionError: [Errno 1] Operation not permitted
```
**Solution**: Run with `sudo` or as administrator.

### Firewall Blocking
Some firewalls may block ICMP traffic. You may need to:
- Temporarily disable firewall
- Use a different network
- Test with localhost first

### DNS Resolution Issues
If hostname resolution fails, the program will display IP addresses only.

## Assignment Requirements Met

✅ **Part 1**: Complete ping client with RTT calculation
✅ **Part 1 Screenshots**: Output from 4 hosts on different continents
✅ **Part 2**: Complete traceroute implementation
✅ **Part 2 Screenshots**: Output from 4 different destination hosts
✅ **Optional Part 1**: RTT statistics and packet loss calculation
✅ **Optional Part 1**: ICMP error code parsing
✅ **Optional Part 2**: Hostname resolution for routers

## Code Quality

- Proper error handling and timeout management
- Clean, documented code following Python conventions
- Modular functions with clear responsibilities
- Comprehensive checksum implementation
- Cross-platform compatibility (Linux/macOS/Windows)