#!/usr/bin/env python3
"""Non-interactive runner for Part A (Quagga / MiniNExT)
This script starts the topology, waits for OSPF to converge, runs pingall,
and exits (no CLI).
"""
import time
import sys

try:
    from mininext.net import MiniNExT
    from mininext.cli import CLI
except Exception as e:
    print("Missing mininext imports:", e, file=sys.stderr)

try:
    from topo import QuaggaTopo
except Exception as e:
    print(
        "Failed to import QuaggaTopo (ensure running from PartA folder):",
        e,
        file=sys.stderr,
    )
    raise


def run():
    print("Starting Part A topology")
    net = MiniNExT(QuaggaTopo(), enable_mesh=True, controller_added=False)
    net.start()

    print("Sleeping 15s to allow Quagga services to start and OSPF to converge")
    time.sleep(15)

    print("Running pingall to test connectivity")
    try:
        net.pingAll()
    except Exception:
        # some Mininet/Mininext versions use pingall
        try:
            net.pingall()
        except Exception as e:
            print("pingall failed:", e, file=sys.stderr)

    print("Waiting additional 5s")
    time.sleep(5)

    print("Stopping network")
    net.stop()


if __name__ == "__main__":
    run()






















