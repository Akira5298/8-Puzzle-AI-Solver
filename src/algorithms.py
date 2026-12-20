"""Shared algorithm registry for the menu, experiments and plots."""
#so the purpose of this file is to connect the search algorithms with the heuristic functions
from search import bfs, depth_limited_dfs, astar
from heuristics import zero_heuristic, misplaced_tiles, manhattan_distance, linear_conflict

#PART 1: Define the four A* variants (same search function, but different heuristics)
def astar_zero(state):
    return astar(state, zero_heuristic) #A* with h(n) = 0


def astar_misplaced(state):
    return astar(state, misplaced_tiles) #A* with misplaced tiles


def astar_manhattan(state):
    return astar(state, manhattan_distance) #A* with Manhattan distance


def astar_linear(state):
    return astar(state, linear_conflict) #A* with Manhattan distance + linear conflict


#PART 2: Create a dictionary containing all the six search algorithms
ALGORITHMS = {
    'bfs': bfs,
    'dfs': depth_limited_dfs,
    'astar_zero': astar_zero,
    'astar_misplaced': astar_misplaced,
    'astar_manhattan': astar_manhattan,
    'astar_linear': astar_linear,
} # ↑this allows other files to select the algorithm using its name
#PART 3: Define the names to be displayed in the menu and graphs
LABELS = dict(zip(ALGORITHMS, ('BFS', 'DFS (L=31)', 'A* h0: Zero', 'A* h1: Misplaced', 'A* h2: Manhattan', 'A* h3: Linear conflict'))) #zip pairs each key of ALGORITHMS with the corresponding label
