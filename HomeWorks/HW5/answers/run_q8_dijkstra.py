import pandas as pd

def simulate_bellman_ford():
    # Define nodes in order: u, v, w, x, y
    nodes = ['u', 'v', 'w', 'x', 'y']
    
    # Define direct link costs from the image:
    # u-v: 2, v-w: 6, v-x: 6, w-x: 4, x-y: 6
    links = {
        'u': {'v': 2},
        'v': {'u': 2, 'w': 6, 'x': 6},
        'w': {'v': 6, 'x': 4},
        'x': {'v': 6, 'w': 4, 'y': 6},
        'y': {'x': 6}
    }

    # Initialize distance vectors
    # Initial state: router only knows itself (0) and direct neighbors
    dv = {node: {target: float('inf') for target in nodes} for node in nodes}
    for node in nodes:
        dv[node][node] = 0
        for neighbor, cost in links[node].items():
            dv[node][neighbor] = cost

    # --- PART 2: Initial Distance Vector for 'u' ---
    initial_u = [dv['u'][n] for n in nodes]
    print(f"2. Initial distance vector for 'u' [u,v,w,x,y]: {initial_u}")

    # --- Algorithm Loop (Run until convergence) ---
    converged = False
    while not converged:
        new_dv = {node: dv[node].copy() for node in nodes}
        converged = True
        
        for node in nodes:
            for target in nodes:
                if node == target: continue
                
                # Bellman-Ford: Dx(target) = min { cost(node, neighbor) + D_neighbor(target) }
                possible_costs = []
                for neighbor, link_cost in links[node].items():
                    # Calculate cost via this neighbor
                    path_cost = link_cost + dv[neighbor][target]
                    possible_costs.append(path_cost)
                
                new_min = min(possible_costs)
                if new_min != dv[node][target]:
                    new_dv[node][target] = new_min
                    converged = False
        dv = new_dv

    # --- PART 1: Converged Distance Vector for 'y' ---
    converged_y = [dv['y'][n] for n in nodes]
    print(f"1. Converged distance vector for 'y' [u,v,w,x,y]: {converged_y}")

if __name__ == "__main__":
    simulate_bellman_ford()