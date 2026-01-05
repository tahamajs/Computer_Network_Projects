# Switch Table Data from the image
# Format: { 'MAC': (Interface, TTL) }

switch_left = {
    'F': (8, 1), 'E': (8, 4), 'L': (15, 3), 'G': (10, 7),
    'A': (8, 9), 'K': (14, 5), 'I': (12, 7), 'D': (8, 8), 'H': (11, 9)
}

switch_right = {
    'F': (6, 6), 'D': (4, 8), 'E': (5, 6), 'C': (3, 2),
    'L': (7, 3), 'G': (7, 4), 'A': (1, 9), 'K': (7, 5),
    'B': (2, 8), 'H': (7, 9)
}

def get_nodes_at_time(t):
    nodes = set()
    for mac, (port, ttl) in switch_left.items():
        if ttl == t:
            nodes.add(mac)
    for mac, (port, ttl) in switch_right.items():
        if ttl == t:
            nodes.add(mac)
    return sorted(list(nodes))

# Analysis for the specific questions
for t in [5, 6, 3, 7]:
    communicated = get_nodes_at_time(t)
    print(f"At t={t}, nodes found with TTL={t}: {', '.join(communicated) if communicated else 'n/a'}")