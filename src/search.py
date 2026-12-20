"""Search algorithms with common result fields and resource limits."""
#so the purpose of this file is to implement the three search algorithms, and measure their performance
from collections import deque
from heapq import heappush, heappop
from time import perf_counter
from puzzle import validate_state, is_solvable, is_goal, get_successors
from heuristics import manhattan_distance

MAX_EXPANSIONS = 200_000 #maximum number of nodes that can be expanded
DEPTH_LIMIT = 31 #maximum depth of DFS


#PART 1: Define the common result structure for all three algorithms
class Result:
    #this class stores the same measurements, so we can compare the algorithms
    def __init__(self, status, moves, expanded, generated, peak_frontier, elapsed_ms):
        self.status = status #the final outcome of the search
        self.moves = moves #sequence of movements
        self.expanded = expanded #number of expanded nodes
        self.generated = generated #number of generated successors (including repeated states)
        self.peak_frontier = peak_frontier #maximum size of the frontier
        self.elapsed_ms = elapsed_ms #execution time in milliseconds
        if moves is None:
            self.cost = None #no cost if no solution was found
        else:
            self.cost = len(moves) #cost is the total number of movements


#PART 2: Check the initial configuration before starting the search
def _check(start):
    if not validate_state(start): #see if the input is valid
        return 'INVALID'
    if not is_solvable(start): #check inversion parity to see if solvable or not
        return 'UNSOLVABLE'
    return None #no error, so the search can start


#PART 3: Reconstruct the solution path (for BFS and A*)
def _path(parent, state):
    moves = []
    while parent[state] is not None: #continue until we reach the initial state (its parent is None)
        state, action = parent[state] #get the parent state and the action used to reach the current state
        moves.append(action)
    return tuple(reversed(moves)) #why reversed? because we traced the path from the goal to the initial state


#PART 4: Implement Breadth-First Search (BFS)
def bfs(start, limit=MAX_EXPANSIONS):
    t = perf_counter() #record the starting time
    expanded = generated = peak = 0 #initialise all the measurements to zero
    def finish(status, moves=None):
        return Result(status, moves, expanded, generated, peak, (perf_counter()-t)*1000) #multiply by 1000 to convert seconds to milliseconds
    error = _check(start) #check both validity and solvability
    if error:
        return finish(error)
    #STEP1: Initialise the frontier and the parent dictionary
    start = tuple(start) #convert to tuple so it can be used as dictionary key
    frontier = deque([start]) #FIFO queue (first in first out)
    parent = {start: None} #this dictionary also keeps track of the discovered states
    peak = 1 #the frontier contains one state at the beginning
    #STEP2: Take the first node from the frontier and see if it is the goal
    while frontier:
        state = frontier.popleft() #remove the oldest state from the queue
        if is_goal(state):
            return finish('SOLVED', _path(parent, state)) #return the solution after reconstructing the path
        if expanded >= limit: #see if the number of expanded nodes has reached the limit
            return finish('LIMIT_REACHED')
        #STEP3: Generate successors and add the ones that have not been discovered
        expanded += 1
        for action, child in get_successors(state):
            generated += 1 #count every legal successor even if it was already discovered
            if child not in parent: #see if the child has been discovered or not
                parent[child] = (state, action) #store the parent state and the movement
                frontier.append(child)
        peak = max(peak, len(frontier)) #update the maximum frontier size
    return finish('FAILURE') #if the frontier becomes empty without reaching the goal


#PART 5: Implement A* search
def astar(start, heuristic=manhattan_distance, limit=MAX_EXPANSIONS):
    t = perf_counter() #record the starting time
    expanded = generated = peak = 0
    def finish(status, moves=None):
        return Result(status, moves, expanded, generated, peak, (perf_counter()-t)*1000) #return the same type of result as BFS
    error = _check(start)
    if error:
        return finish(error)
    #STEP1: Initialise the priority queue and the dictionaries
    start = tuple(start)
    order = 0 #if f(n) is same, select the one that was inserted first
    frontier = [(heuristic(start), order, 0, start)] #each entry contains f(n), insertion order, g(n), and the board
    best_g = {start: 0} #store the lowest path cost found for each state
    parent = {start: None} #store the parent relationships for reconstructing the path
    closed = set() #store the states that have already been expanded
    peak = 1
    #STEP2: Select the node with the lowest f(n)
    while frontier:
        _, _, g, state = heappop(frontier) #remove the node with lowest f(n), we only need g(n) and state here
        #a state can be in the heap more than once if a cheaper path was found
        if state in closed or g != best_g[state]: #skip if already expanded or if a cheaper path was found later
            continue
        if is_goal(state):
            return finish('SOLVED', _path(parent, state)) #goal test is performed after removing the node from the frontier
        if expanded >= limit:
            return finish('LIMIT_REACHED')
        #STEP3: Expand the node and calculate the new path cost for each successor
        closed.add(state) #add the current state to the closed set
        expanded += 1
        for action, child in get_successors(state):
            generated += 1
            new_g = g + 1 #each legal move has a step cost of 1
            if child not in closed and new_g < best_g.get(child, float('inf')): #check if the child has not been expanded and the new path is cheaper
                best_g[child] = new_g #update the lowest cost found for this state
                parent[child] = (state, action)
                order += 1 #increase the insertion order for tie-breaking
                heappush(frontier, (new_g + heuristic(child), order, new_g, child)) #add the child with its new f(n) = g(n) + h(n)
        peak = max(peak, len(frontier))
    return finish('FAILURE')


#PART 6: Implement depth-limited DFS
def depth_limited_dfs(start, depth_limit=DEPTH_LIMIT, limit=MAX_EXPANSIONS):
    t = perf_counter() #record the starting time
    expanded = generated = peak = 0
    def finish(status, moves=None):
        return Result(status, moves, expanded, generated, peak, (perf_counter()-t)*1000) #return the result and calculate the elapsed time
    error = _check(start)
    if error:
        return finish(error)
    #STEP1: Initialise the stack and keep track of the smallest depth
    start = tuple(start)
    #why use best_depth instead of a visited set?
    #because if a shorter path is found, we have more movements left before reaching the depth limit
    best_depth = {start: 0} #store the smallest depth at which each state was discovered
    frontier = [(start, ())] #stack stores both the state and its sequence of movements
    peak = 1
    cutoff = False #keep track of whether the search reached the depth limit
    #STEP2: Remove the last node from the stack, and check the depth limit
    while frontier:
        state, path = frontier.pop() #LIFO (last in first out)
        depth = len(path) #depth is equal to the number of movements so far
        if depth != best_depth[state]:
            continue #skip if the state was reached at a smaller depth later
        if is_goal(state):
            return finish('SOLVED', path) #no need to reconstruct the path since it is already stored
        if depth >= depth_limit: #do not expand nodes at or beyond the depth limit
            cutoff = True
            continue
        if expanded >= limit: #check the node expansion limit separately from depth limit
            return finish('LIMIT_REACHED')
        #STEP3: Expand the node and store the path of each successor
        expanded += 1
        children = list(get_successors(state))
        generated += len(children) #count all the legal successors
        #reverse the order when adding to stack, so Up is explored first
        for action, child in reversed(children):
            if depth + 1 < best_depth.get(child, float('inf')): #only explore again if reached at a smaller depth (or not discovered yet)
                best_depth[child] = depth + 1
                frontier.append((child, path + (action,))) #add the movement to the path of the parent state
        peak = max(peak, len(frontier))
    return finish('DEPTH_LIMIT_REACHED' if cutoff else 'FAILURE') #if no solution, distinguish between depth limit and empty frontier
