#!/bin/bash
# Docker runner for Simple INT project
# This starts the p4-custom container with proper entrypoint override

cd /Users/tahamajs/Documents/uni/CN/02_Assignments/CA_PHASE2_mininet/tutorials

echo "Starting Docker container with bash shell..."
echo "Note: This container has Python 3.8 and P4 tools"
echo ""

docker run --privileged -it --rm \
  -v "$(pwd)":/workspace \
  --entrypoint bash \
  p4-custom \
  -c "cd /workspace/exercises/simple_int && echo 'Files in simple_int:' && ls -la && echo '' && echo 'You are now in the container. Run commands manually.' && bash"
