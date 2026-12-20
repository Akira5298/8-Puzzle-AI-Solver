"""Heuristic functions for A* search."""
from puzzle import GOAL

#STEP1: Create a goal position dictionary (Since Manhattan distance needs it)
GOAL_POS = {} #create a dictionary that store the goal coordinates
for i, tile in enumerate(GOAL): #this provides both the index and the value of each element
    GOAL_POS[tile] = divmod(i, 3) #convert each index to row and column

#STEP2: Find the misplaced tiles and return the number
def misplaced_tiles(state):
    count = 0
    for i in range(9):
        if state[i] != 0 and state[i] != GOAL[i]: #ignores blank, and the one that has same position as the goal tiles
            count += 1 #increase the count if both conditions are true
    return count

#STEP3: Implement the main heuristic (Manhattan distance)
def manhattan_distance(state):
    distance = 0 #define a function, initialises the total distance to zero
    for i, tile in enumerate(state): #iterates through every tile
        if tile == 0: #if current tile is blank, skip
            continue
        row, col = divmod(i, 3) #calculate the curent row and column of the tile
        goal_row, goal_col = GOAL_POS[tile] #retrives the goal coordinates from GOAL_POS
        distance += abs(row - goal_row) + abs(col - goal_col) #calculate horizontal and vertical distance and adds to the total (absolute value)
    return distance

def zero_heuristic(state): #implements heuristic in the entire file
    return 0 #why always return 0? because the function provides no info about h(n) (how close a state is to the goal), which enable the A* to choose lowest actual path cost of node.

#STEP4: Counting number of linear conflicts
def line_conflicts(positions):
    # Find the longest increasing subsequence of goal positions (exp. 0 1 2)
    # Other tiles must leave the row or column and then return
    if len(positions) == 0:
        return 0 #no conflicts if the list is empty
    lengths = [1] * len(positions) #create a list of value 1 for each element
    for i in range(len(positions)):
        for j in range(i): #i is current element, j is earlier element
            if positions[j] < positions[i]:
                lengths[i] = max(lengths[i], lengths[j] + 1)
    return len(positions) - max(lengths)
    #one tile can conflict several others, simply counting all conflicting pairs and multiplying by two could overestimate the actual cost.
    
#STEP5: Examines all the three rows and columns for linear conflicts (calculate manhattan distance)
def linear_conflict(state):
    extra = 0
    for k in range(3):
        row = []
        col = [] #for every iteration creates two empty lists
        for j in range(3):
            tile = state[k * 3 + j] #this formula converts the row and clumn into a tuple index
            if tile != 0 and GOAL_POS[tile][0] == k: #check if the tile is not blank, and belong to the row of goal configuration
                row.append(GOAL_POS[tile][1])
            tile = state[j * 3 + k] #this formula is for column instead of row instead
            if tile != 0 and GOAL_POS[tile][1] == k:
                col.append(GOAL_POS[tile][0]) #column ver.
        extra += line_conflicts(row) + line_conflicts(col) #calculate the required tile removals for the selected row and column
    return manhattan_distance(state) + 2 * extra #it returns manhattan distance + two additional movements for each required tile removal
