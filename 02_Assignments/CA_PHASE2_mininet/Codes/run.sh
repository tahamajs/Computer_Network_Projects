#!/bin/bash
# Run script for simple_int P4 project
# Assumes you're in the Codes/ directory on P4 VM

echo "Starting P4 topology..."
sudo p4run

# Note: After p4run starts Mininet, run these commands manually in the Mininet CLI:
# mininet> h2 python3 receive.py &
# mininet> h1 python3 send.py 10.0.2.2 "INT test" 5

echo "Mininet started. Run the following in Mininet CLI:"
echo "  h2 python3 receive.py &"
echo "  h1 python3 send.py 10.0.2.2 \"INT test\" 5"
echo "Then check h2 output for INT data and average queue depth."