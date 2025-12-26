#!/usr/bin/env python3
"""Non-interactive runner for Part B (Mininet / MiniNExT)
Runs the scripted tests from start.py but avoids dropping into CLI.
"""
import time
import sys

# patch isShellBuiltin like original start.py if needed
try:
    import mininet.util
    import mininext.util

    mininet.util.isShellBuiltin = mininext.util.isShellBuiltin
    sys.modules["mininet.util"] = mininet.util
except Exception as e:
    print("Mininet patch failed:", e, file=sys.stderr)

try:
    from topo import QuaggaTopo
    from mininext.net import MiniNExT
    from mininet.node import OVSController
except Exception as e:
    print("Required imports failed:", e, file=sys.stderr)
    raise


def Script(net):
    for host in net.hosts:
        try:
            host.cmdPrint("echo 1 > /proc/sys/net/ipv4/ip_forward")
        except Exception:
            pass

    H1 = net.getNodeByName("H1")
    R1 = net.getNodeByName("R1")
    R2 = net.getNodeByName("R2")
    R3 = net.getNodeByName("R3")
    R4 = net.getNodeByName("R4")
    H2 = net.getNodeByName("H2")

    try:
        R1.cmdPrint("ip addr add 173.0.1.1/16 dev R1-eth1")
        R1.cmdPrint("ip addr add 174.0.1.1/16 dev R1-eth2")
        R2.cmdPrint("ip addr add 175.0.1.1/16 dev R2-eth1")
        R3.cmdPrint("ip addr add 176.0.1.1/16 dev R3-eth1")
        R4.cmdPrint("ip addr add 175.0.1.2/16 dev R4-eth1")
        R4.cmdPrint("ip addr add 176.0.1.2/16 dev R4-eth2")
    except Exception:
        pass


def run():
    print("Creating QuaggaTopo")
    topo = QuaggaTopo()
    print("Starting MiniNExT network")
    net = MiniNExT(topo, controller=OVSController)
    net.start()

    print("Running Script()")
    try:
        Script(net)
    except Exception as e:
        print("Script failed:", e, file=sys.stderr)

    print("Running QuestionB2: ping H1->H2 a few times")
    try:
        H1 = net.getNodeByName("H1")
        H2 = net.getNodeByName("H2")
        for i in range(5):
            print(H1.cmd("ping -c1 %s" % H2.IP()))
            time.sleep(1)
    except Exception as e:
        print("Ping attempts failed:", e, file=sys.stderr)

    print("Bringing R1-R2 link down to test convergence")
    try:
        net.configLinkStatus("R1", "R2", "down")
        for i in range(3):
            print(H1.cmd("ping -c1 %s" % H2.IP()))
            time.sleep(2)
    except Exception as e:
        print("Link-down test failed:", e, file=sys.stderr)

    print("Stopping network")
    try:
        net.stop()
    except Exception:
        pass


if __name__ == "__main__":
    run()






















