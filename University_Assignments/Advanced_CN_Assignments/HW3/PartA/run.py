from mininext.cli import CLI
from mininext.net import MiniNExT

from topo import QuaggaTopo
import os
import time

def run():
    net = MiniNExT(QuaggaTopo(), enable_mesh=True, controller_added=False)
    net.start()

    # Get handles to the hosts and routers
    h1 = net.get('H1')
    h2 = net.get('H2')
    r1 = net.get('R1')
    r2 = net.get('R2')
    r3 = net.get('R3')
    r4 = net.get('R4')

    # Apply configurations from the 'script' file
    script_path = os.path.dirname(os.path.abspath(__file__)) + '/script'
    with open(script_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split(' ', 1)
            node_name = parts[0]
            command = parts[1]

            node = net.get(node_name)
            if node:
                print(f"Executing on {node_name}: {command}")
                node.cmd(command)
            else:
                print(f"Warning: Node {node_name} not found for command: {command}")
    
    # Wait for OSPF to converge
    print("Waiting for OSPF to converge...")
    time.sleep(10) # Adjust sleep time if needed

    # Test connectivity
    print("Testing connectivity with pingall...")
    net.pingall()

    CLI(net)
    net.stop()

if __name__ == '__main__':
    run()
