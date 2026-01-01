#!/bin/bash
# Docker runner script for simple_int P4 project

echo "Starting P4 environment in Docker..."
echo "Running container with workspace mounted at /workspace"

# Navigate to the tutorial directory and start container 
cd /Users/tahamajs/Documents/uni/CN/02_Assignments/CA_PHASE2_mininet/tutorials

# Run the container with our simple_int project
docker run --privileged -it --rm \
  -v "$(pwd)":/workspace \
  --entrypoint bash \
  opennetworking/p4mn:latest \
  -c "cd /workspace/exercises/simple_int && echo 'Files in simple_int:' && ls -la && echo '' && echo 'Starting P4 project...' && make"