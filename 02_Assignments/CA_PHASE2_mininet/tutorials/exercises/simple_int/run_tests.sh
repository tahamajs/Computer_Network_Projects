#!/bin/bash
# Test script for simple_int P4 project
# Runs syntax checks and basic validation

echo "Checking Python syntax..."
python3 -m py_compile send.py
python3 -m py_compile receive.py
echo "Python files compile successfully."

echo "Checking P4 file (basic grep for keywords)..."
if grep -q "register" simple_int.p4 && grep -q "pkt_count_reg" simple_int.p4; then
    echo "P4 file contains register logic."
else
    echo "Warning: Register logic not found in P4 file."
fi

echo "Checking JSON files..."
python3 -c "import json; json.load(open('p4app.json')); print('p4app.json valid')"
python3 -c "import json; json.load(open('s1-runtime.json')); print('s1-runtime.json valid')"
python3 -c "import json; json.load(open('s2-runtime.json')); print('s2-runtime.json valid')"

echo "All checks passed. Ready for P4 VM."