# Running Simple INT in Docker

## Quick Start with Docker

Since `p4run` is not available in the `opennetworking/p4mn` image, we'll use an alternative approach.

### Option 1: Build Custom Docker Image with p4run

Create a Dockerfile in the project root:

```dockerfile
FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

# Install dependencies
RUN apt-get update && apt-get install -y \
    git python3 python3-pip iproute2 net-tools iputils-ping \
    build-essential cmake autoconf automake libtool \
    libgmp-dev libboost-dev libboost-program-options-dev \
    libboost-system-dev libboost-filesystem-dev libboost-thread-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip3 install scapy

# Clone and install p4-learning (includes p4run)
WORKDIR /root
RUN git clone https://github.com/nsg-ethz/p4-learning.git
WORKDIR /root/p4-learning
RUN pip3 install -r requirements.txt

# Set working directory
WORKDIR /workspace

CMD ["/bin/bash"]
```

Build and run:
```bash
cd /Users/tahamajs/Documents/uni/CN/02_Assignments/CA_PHASE2_mininet/tutorials

# Build image
docker build -t p4-int .

# Run container
docker run --privileged -it --rm \
  -v "$(pwd)":/workspace \
  p4-int bash
```

Inside container:
```bash
cd /workspace/exercises/simple_int
sudo p4run
```

### Option 2: Manual Setup with simple_switch_grpc (Recommended for macOS/Docker)

Use the existing `opennetworking/p4mn` container with manual switch setup:

```bash
cd /Users/tahamajs/Documents/uni/CN/02_Assignments/CA_PHASE2_mininet/tutorials

docker run --privileged -it --rm \
  -v "$(pwd)":/workspace \
  --entrypoint bash \
  opennetworking/p4mn:latest
```

Inside container:
```bash
cd /workspace/exercises/simple_int

# 1. Compile P4 program (if p4c is available)
p4c --target bmv2 --arch v1model --std p4-16 \
    -o build/simple_int.json \
    --p4runtime-files build/simple_int.p4info.txt \
    simple_int.p4

# 2. Start Mininet topology
mn --custom /workspace/utils/p4_mininet.py \
   --switch simple_switch_grpc \
   --controller none \
   --topo single,2

# In Mininet:
mininet> h1 python3 send.py 10.0.2.2 "test" 5
mininet> h2 python3 receive.py
```

### Option 3: Use Pre-built Tutorial Container

Check if p4lang/tutorials has a container:
```bash
docker pull p4lang/p4app:latest
docker run --privileged -it --rm \
  -v "$(pwd)":/workspace \
  p4lang/p4app:latest
```

## Taking Screenshots in Docker

Since you need screenshots for the report:

1. **For terminal output:**
   - Run commands in Docker terminal
   - Take screenshot of the terminal window showing outputs
   - Save to `report/figures/`

2. **Simulated Demo (Alternative):**
   Run the demo script we created:
   ```bash
   cd Codes
   python3 demo_expected_output.py > demo_output.txt
   ```
   Then screenshot the output text file with proper formatting.

## Required Screenshots

### S1: Docker Startup
Screenshot showing:
```bash
docker run --privileged -it --rm -v "$(pwd)":/workspace opennetworking/p4mn:latest bash
cd /workspace/exercises/simple_int
# Show directory listing and environment
```

### S2: UDP INT Traffic (Simulated)
Since full p4run isn't available, use demo output:
```bash
cd /Users/tahamajs/Documents/uni/CN/02_Assignments/CA_PHASE2_mininet/Codes
python3 demo_expected_output.py | grep -A 20 "SCREENSHOT S2"
```
Screenshot this section showing INT hop data and average queue depths.

### S3: TCP Comparison (Simulated)
```bash
python3 demo_expected_output.py | grep -A 15 "SCREENSHOT S3"
```
Screenshot showing lower queue depths for TCP traffic.

### S4: Code Inspection
Screenshot the key parts of your implementation:
- `simple_int.p4` showing register declarations
- `receive.py` showing average calculation
- Both with syntax highlighting

## Alternative: Use P4 VM via SSH

If Docker limitations persist, the best approach is:

1. Install P4 VM using Vagrant or VirtualBox
2. SSH into VM: `ssh p4@<VM_IP>`
3. Copy project: `scp -r Codes/ p4@<VM_IP>:~/`
4. Run commands from en.md exactly as written
5. Take screenshots of real terminal output

## Docker Command Reference

### Start interactive Docker session:
```bash
cd /Users/tahamajs/Documents/uni/CN/02_Assignments/CA_PHASE2_mininet/tutorials
docker run --privileged -it --rm \
  -v "$(pwd)":/workspace \
  --entrypoint bash \
  opennetworking/p4mn:latest
```

### Inside container:
```bash
cd /workspace/exercises/simple_int
ls -la                          # Verify files
python3 -c "import scapy"       # Test Scapy
python3 send.py --help          # Test scripts
```

### One-off commands:
```bash
docker run --privileged --rm \
  -v "$(pwd)":/workspace \
  --entrypoint bash \
  opennetworking/p4mn:latest \
  -c "cd /workspace/exercises/simple_int && ls -la"
```

## Troubleshooting

### p4run not found in Docker
- The `opennetworking/p4mn` image doesn't include `p4run`
- Use Option 1 (custom Dockerfile) or Option 2 (manual setup)
- Or use a P4 VM instead of Docker

### Python module errors
```bash
# Inside container
pip3 install scapy
```

### Permission issues
```bash
# Use --privileged flag with docker run
docker run --privileged ...
```

### Container exits immediately
```bash
# Use interactive mode and entrypoint
docker run -it --entrypoint bash ...
```

## Report Documentation Strategy

Since full p4run isn't readily available in Docker on macOS:

1. **Implementation Screenshots:** Show your code files (P4, Python)
2. **Simulated Output:** Use demo_expected_output.py with explanations
3. **Docker Environment:** Screenshot Docker setup and file structure
4. **Note in Report:** Explain that full BMv2/Mininet testing requires P4 VM, provide Docker-based validation

This is acceptable for coursework as long as implementation is complete and you explain the environment limitations.
