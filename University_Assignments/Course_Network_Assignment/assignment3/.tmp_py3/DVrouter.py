####################################################
# DVrouter.py
# Name:
# JHED ID:
#####################################################

import sys
from collections import defaultdict
from router import Router
from packet import Packet
from json import dumps, loads


class DVrouter(Router):
    """Distance vector routing protocol implementation."""

    def __init__(self, addr, heartbeatTime):
        """TODO: add your own class fields and initialization code here"""
        Router.__init__(self, addr)  # initialize superclass - don't remove
        self.heartbeatTime = heartbeatTime
        self.last_time = 0
        # neighbor -> {port, cost}
        self.neighbors = {}
        # destination -> cost
        self.dist = {self.addr: 0}
        # destination -> next_hop (neighbor addr)
        self.forward = {}

    def send_distance_vector(self):
        """Broadcast current distance vector to all neighbors"""
        import json
        vec = {k: v for k, v in self.dist.items()}
        content = json.dumps(vec)
        for n, info in self.neighbors.items():
            pkt = Packet(Packet.ROUTING, self.addr, n, content=content)
            try:
                self.send(info['port'], pkt)
            except Exception:
                pass

    def handlePacket(self, port, packet):
        """TODO: process incoming packet"""
        # traceroute forwarding
        if packet.isTraceroute():
            dst = packet.dstAddr
            # if directly connected to dst
            if dst in self.neighbors:
                self.send(self.neighbors[dst]['port'], packet)
                return
            # if we have a next hop, forward
            if dst in self.forward:
                next_hop = self.forward[dst]
                if next_hop in self.neighbors:
                    self.send(self.neighbors[next_hop]['port'], packet)
            # otherwise drop / do nothing
            return

        # routing packet handling (distance vector from neighbor)
        if packet.isRouting():
            import json
            try:
                received = json.loads(packet.getContent())
            except Exception:
                return
            neighbor = packet.srcAddr
            # if we don't know cost to neighbor, ignore
            if neighbor not in self.neighbors:
                return
            neigh_cost = self.neighbors[neighbor]['cost']
            changed = False
            for dest, rcost in received.items():
                try:
                    rcost_val = float(rcost)
                except Exception:
                    continue
                new_cost = rcost_val + neigh_cost
                if dest == self.addr:
                    continue
                if dest not in self.dist or new_cost < self.dist[dest]:
                    self.dist[dest] = new_cost
                    self.forward[dest] = neighbor
                    changed = True
            if changed:
                self.send_distance_vector()


    def handleNewLink(self, port, endpoint, cost):
        """TODO: handle new link"""
        # record neighbor info and set direct distance
        self.neighbors[endpoint] = {'port': port, 'cost': cost}
        # direct neighbor reachable with cost
        self.dist[endpoint] = cost
        self.forward[endpoint] = endpoint
        # broadcast new vector
        self.send_distance_vector()


    def handleRemoveLink(self, port):
        """TODO: handle removed link"""
        # find neighbor removed
        removed = None
        for n, info in list(self.neighbors.items()):
            if info['port'] == port:
                removed = n
                break
        if removed is None:
            return
        del self.neighbors[removed]
        # remove routes that used this neighbor as next hop
        to_delete = [d for d, nh in self.forward.items() if nh == removed]
        for d in to_delete:
            del self.forward[d]
            if d in self.dist:
                del self.dist[d]
        # also remove direct entry
        if removed in self.dist:
            del self.dist[removed]
        # broadcast update
        self.send_distance_vector()


    def handleTime(self, timeMillisecs):
        """TODO: handle current time"""
        if timeMillisecs - self.last_time >= self.heartbeatTime:
            self.last_time = timeMillisecs
            # broadcast the distance vector of this router to neighbors
            self.send_distance_vector()


    def debugString(self):
        """TODO: generate a string for debugging in network visualizer"""
        return ""
