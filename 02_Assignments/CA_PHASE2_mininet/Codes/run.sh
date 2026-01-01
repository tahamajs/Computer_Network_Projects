#!/bin/bash
# Run script for simple_int P4 project
# Assumes you're in the Codes/ directory on P4 VM

echo "Starting P4 topology..."
sudo p4run

# Wait for Mininet to start
sleep 2

echo "Starting receiver on h2..."
mininet> h2 python3 receive.py &

echo "Sending INT packets from h1..."
mininet> h1 python3 send.py 10.0.2.2 "INT test" 5

echo "Done. Check h2 output for INT data and average queue depth."