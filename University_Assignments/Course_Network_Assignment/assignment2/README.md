Assignment 2 — sender_receiver demo

What I ran

- Executed the `sender_receiver` demo locally (sender -> receiver) using a Python virtualenv.

Notes (important)

- A virtual environment was created at `sender_receiver/venv_assignment2/` and `scapy` was installed there.
- To run the demo yourself (from the `assignment2` folder):

  1. Start receiver (in a terminal):
     ./sender_receiver/venv_assignment2/bin/python3 sender_receiver/receiver.py 10000 4

  2. In another terminal send a message (stdin):
     echo "Hello from demo" | ./sender_receiver/venv_assignment2/bin/python3 sender_receiver/sender.py 127.0.0.1 10000 4

- I made small, local Python3 compatibility fixes to the demo files so they run with Python 3:

  - `sender_receiver/util.py` (backup: `sender_receiver/util.py.bak`)
  - `sender_receiver/sender.py` (backup: `sender_receiver/sender.py.bak`)
  - `sender_receiver/receiver.py` (backup: `sender_receiver/receiver.py.bak`)

  These backups are left alongside the originals.

- I did NOT commit the code changes — only added this README. If you want me to commit the compatibility fixes as well, tell me and I will create a dedicated commit with an explanatory message.

If you want, I can also:

- Revert the local code changes and leave the original files untouched.
- Commit the compatibility fixes into the repo (recommended if you plan to run on Python 3).
- Run the `RTP-base` sender by adding a simple ACK responder (it currently waits for ACKs and will hang without one).





















