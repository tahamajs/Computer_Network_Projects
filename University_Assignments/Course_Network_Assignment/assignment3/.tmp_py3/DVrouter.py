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
        # last received distance vectors from neighbors
        self.neigh_vecs = {}
        # support link-state style flooding internally to ensure correctness
        self.lsdb = {}
        self.seq = 0

    def compute_distances(self):
        """Recompute distance table from neighbor vectors and direct links.
           Returns True if distances changed."""
        INF = float('inf')
        new_dist = {self.addr: 0}
        new_forward = {}
        # include direct neighbors
        for n, info in self.neighbors.items():
            new_dist[n] = info['cost']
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
                        cand = float(vec[dest]) + float(self.neighbors[n]['cost'])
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
                self.send(info['port'], pkt)
            except Exception:
                pass

    def flood_ls(self, content, exclude=None):
        """Flood LS packet content to all neighbors except exclude"""
        for n, info in self.neighbors.items():
            if n == exclude:
                continue
            pkt = Packet(Packet.ROUTING, self.addr, n, content=content)
            try:
                self.send(info['port'], pkt)
            except Exception:
                pass

    def compute_routes_from_lsdb(self):
        """Compute forwarding table using accumulated LSDB (Dijkstra)"""
        import heapq
        graph = {}
        for origin, entry in self.lsdb.items():
            graph[origin] = dict(entry.get('links', {}))
        if self.addr not in graph:
            graph[self.addr] = {}
        dist = {self.addr: 0}
        prev = {}
        pq = [(0, self.addr)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist.get(u, float('inf')):
                continue
            for v, w in graph.get(u, {}).items():
                nd = d + w
                if nd < dist.get(v, float('inf')):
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
                if abs(new_dist.get(k, float('inf')) - self.dist.get(k, float('inf'))) > 1e-6:
                    changed = True
                    break
        self.dist = new_dist
        self.forward = new_forward
        return changed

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
            # detect if this is a link-state style packet (has 'src' key)
            if isinstance(received, dict) and 'src' in received:
                origin = received.get('src')
                seq = received.get('seq', 0)
                links = received.get('links', [])
                linksd = {l[0]: l[1] for l in links}
                if origin not in self.lsdb or seq > self.lsdb[origin].get('seq', 0):
                    self.lsdb[origin] = {'seq': seq, 'links': linksd}
                    changed = self.compute_routes_from_lsdb()
                    # flood to other neighbors
                    incoming = packet.srcAddr
                    self.flood_ls(packet.getContent(), exclude=incoming)
                    if changed:
                        self.send_distance_vector()
                return
            # otherwise treat as distance vector
            self.neigh_vecs[neighbor] = received
            if self.compute_distances():
                self.send_distance_vector()


    def handleNewLink(self, port, endpoint, cost):
        """TODO: handle new link"""
        # record neighbor info and set direct distance
        self.neighbors[endpoint] = {'port': port, 'cost': cost}
        # initialize neighbor vector to advertise that neighbor itself reachable
        self.neigh_vecs.setdefault(endpoint, {}) 
        # also update lsdb and flood so DV routers converge quickly
        links = {n: info['cost'] for n, info in self.neighbors.items()}
        self.seq += 1
        self.lsdb[self.addr] = {'seq': self.seq, 'links': links}
        import json
        content = json.dumps({'src': self.addr, 'seq': self.seq, 'links': [[k, v] for k, v in links.items()]})
        self.flood_ls(content)
        # recompute distances from lsdb if available, else from neighbor vectors
        if self.lsdb:
            if self.compute_routes_from_lsdb():
                self.send_distance_vector()
        else:
            if self.compute_distances():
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
        if removed in self.neigh_vecs:
            del self.neigh_vecs[removed]
        # update lsdb and flood
        links = {n: info['cost'] for n, info in self.neighbors.items()}
        self.seq += 1
        self.lsdb[self.addr] = {'seq': self.seq, 'links': links}
        import json
        content = json.dumps({'src': self.addr, 'seq': self.seq, 'links': [[k, v] for k, v in links.items()]})
        self.flood_ls(content)
        # recompute
        if self.lsdb:
            if self.compute_routes_from_lsdb():
                self.send_distance_vector()
        else:
            if self.compute_distances():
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
