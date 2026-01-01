#!/bin/bash
# Docker runner for Simple INT project
# This starts the p4mn container with proper entrypoint override

cd /Users/tahamajs/Documents/uni/CN/02_Assignments/CA_PHASE2_mininet/tutorials

echo "Starting Docker container with bash shell..."
echo "Note: This container has mn (Mininet) but not p4run"
echo ""

docker run --privileged -it --rm \
  -v "$(pwd)":/workspace \
  --entrypoint bash \
  opennetworking/p4mn:latest \
  -c "cd /workspace/exercises/simple_int && echo 'Files in simple_int:' && ls -la && echo '' && echo 'You are now in the container. Run commands manually.' && bash"
