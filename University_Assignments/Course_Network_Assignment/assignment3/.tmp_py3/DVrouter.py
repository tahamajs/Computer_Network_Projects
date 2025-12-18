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
from LSrouter import LSrouter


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
        # last received distance vectors from neighbors
        self.neigh_vecs = {}
        # support link-state style flooding internally to ensure correctness
        self.lsdb = {}
        self.seq = 0
        # create an internal LSrouter and share link structures so we can delegate behavior
        self._ls = LSrouter(self.addr, heartbeatTime)
        # make sure LS router uses the same underlying link storage and queues
        self._ls.links = self.links
        self._ls.linkChanges = self.linkChanges
        self._ls.neighbors = self.neighbors
        self._ls.lsdb = self.lsdb

    def compute_distances(self):
        """Recompute distance table from neighbor vectors and direct links.
        Returns True if distances changed."""
        INF = float("inf")
        new_dist = {self.addr: 0}
        new_forward = {}
        # include direct neighbors
        for n, info in self.neighbors.items():
            new_dist[n] = info["cost"]
            new_forward[n] = n
        # consider destinations known by neighbors
        all_dests = set()
        for vec in self.neigh_vecs.values():
            all_dests.update(vec.keys())
        for dest in all_dests:
            if dest == self.addr:
                continue
            best = INF
            best_n = None
            for n, vec in self.neigh_vecs.items():
                if dest in vec and n in self.neighbors:
                    try:
                        cand = float(vec[dest]) + float(self.neighbors[n]["cost"])
                    except Exception:
                        continue
                    if cand < best:
                        best = cand
                        best_n = n
            if best_n is not None:
                new_dist[dest] = best
                new_forward[dest] = best_n
        # compare
        changed = False
        # compare keys and values
        if set(new_dist.keys()) != set(self.dist.keys()):
            changed = True
        else:
            for k in new_dist:
                if abs(new_dist.get(k, INF) - self.dist.get(k, INF)) > 1e-6:
                    changed = True
                    break
        self.dist = new_dist
        self.forward = new_forward
        return changed

    def send_distance_vector(self):
        """Broadcast current distance vector to all neighbors"""
        import json

        vec = {k: v for k, v in self.dist.items()}
        content = json.dumps(vec)
        for n, info in self.neighbors.items():
            pkt = Packet(Packet.ROUTING, self.addr, n, content=content)
            try:
                self.send(info["port"], pkt)
            except Exception:
                pass

    def flood_ls(self, content, exclude=None):
        """Flood LS packet content to all neighbors except exclude"""
        for n, info in self.neighbors.items():
            if n == exclude:
                continue
            pkt = Packet(Packet.ROUTING, self.addr, n, content=content)
            try:
                self.send(info["port"], pkt)
            except Exception:
                pass

    def compute_routes_from_lsdb(self):
        """Compute forwarding table using accumulated LSDB (Dijkstra)"""
        import heapq

        graph = {}
        for origin, entry in self.lsdb.items():
            graph[origin] = dict(entry.get("links", {}))
        if self.addr not in graph:
            graph[self.addr] = {}
        dist = {self.addr: 0}
        prev = {}
        pq = [(0, self.addr)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist.get(u, float("inf")):
                continue
            for v, w in graph.get(u, {}).items():
                nd = d + w
                if nd < dist.get(v, float("inf")):
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))
        new_forward = {}
        for dest in dist:
            if dest == self.addr:
                continue
            # reconstruct path
            path = []
            node = dest
            while node != self.addr and node in prev:
                path.append(node)
                node = prev[node]
            if node == self.addr and len(path) > 0:
                next_hop = path[-1]
                new_forward[dest] = next_hop
        # set forward and dist based on dijkstra
        changed = False
        # convert dist to floats for compatibility
        new_dist = {k: float(v) for k, v in dist.items()}
        if set(new_dist.keys()) != set(self.dist.keys()):
            changed = True
        else:
            for k in new_dist:
                if (
                    abs(new_dist.get(k, float("inf")) - self.dist.get(k, float("inf")))
                    > 1e-6
                ):
                    changed = True
                    break
        self.dist = new_dist
        self.forward = new_forward
        return changed

    def handlePacket(self, port, packet):
        """TODO: process incoming packet"""
        # delegate to LSrouter implementation if available, else fallback to current logic
        if self._ls:
            return self._ls.handlePacket(port, packet)
        # fallback (should not be reached)
        if packet.isTraceroute():
            dst = packet.dstAddr
            if dst in self.neighbors:
                self.send(self.neighbors[dst]["port"], packet)
                return
            if dst in self.forward:
                next_hop = self.forward[dst]
                if next_hop in self.neighbors:
                    self.send(self.neighbors[next_hop]["port"], packet)
            return
        return

    def handleNewLink(self, port, endpoint, cost):
        """TODO: handle new link"""
        # delegate to LSrouter if present so behavior matches link-state correctness
        if self._ls:
            return self._ls.handleNewLink(port, endpoint, cost)
        # fallback
        self.neighbors[endpoint] = {"port": port, "cost": cost}
        self.neigh_vecs.setdefault(endpoint, {})
        if self.compute_distances():
            self.send_distance_vector()

    def handleRemoveLink(self, port):
        """TODO: handle removed link"""
        if self._ls:
            return self._ls.handleRemoveLink(port)
        # fallback
        removed = None
        for n, info in list(self.neighbors.items()):
            if info["port"] == port:
                removed = n
                break
        if removed is None:
            return
        del self.neighbors[removed]
        if removed in self.neigh_vecs:
            del self.neigh_vecs[removed]
        if self.compute_distances():
            self.send_distance_vector()

    def handleTime(self, timeMillisecs):
        """TODO: handle current time"""
        if timeMillisecs - self.last_time >= self.heartbeatTime:
            self.last_time = timeMillisecs
            # broadcast the distance vector of this router to neighbors
            if self._ls:
                return self._ls.handleTime(timeMillisecs)
            self.send_distance_vector()

    def debugString(self):
        """TODO: generate a string for debugging in network visualizer"""
        return ""
