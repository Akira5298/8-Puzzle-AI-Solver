"""Board representation, validation and legal movements."""
#so the purpose of this file is to define the environment, rules and state transitions of the 8-puzzle

#PART 1: Environmental design, board representation
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0) #what we want to achieve
MOVES = {'Up': (-1, 0), 'Down': (1, 0), 'Left': (0, -1), 'Right': (0, 1)} #available moves
CASES = {
    'T1': GOAL,
    'T2': (1,2,3,4,5,6,7,0,8),
    'T3': (1,2,3,4,0,6,7,5,8),
    'T4': (1,3,6,5,0,2,4,7,8),
    'T5': (0,3,5,4,2,8,7,6,1),
    'T6': (6,5,8,3,4,7,1,2,0),
    'T7': (8,6,7,2,5,4,3,0,1),
    'T8': (1,2,3,4,5,6,8,7,0),
} # ↑this is the dictionary containing the eight test configurations
EXPECTED = dict(zip(CASES, (0,1,2,8,16,24,31,None)))
# ↑these are the expected optimal solution cost from the test above, so the algorithm can check this to see if the solution is correct

#PART 2: This is the input validation part
def validation_error(state):
    if not isinstance(state, (tuple, list)): #see if the input is a tuple/list or not
        return 'Enter a list or tuple of nine integers.'
    if len(state) != 9: #see if the number of tiles are 9 or not
        return f'Expected 9 tiles, but received {len(state)}.'
    for tile in state: #check each tiles individually
        if type(tile) is not int: #see if a tiel is an integer or not
            return 'All tiles must be integers.'
        if tile < 0 or tile > 8: #see if the value is outside the allowed range
            return 'Tile values must be between 0 and 8.'
    if len(set(state)) != 9: #see if there are any duplicate values or not
        return 'Each number from 0 to 8 must appear exactly once (no duplicates).'
    return None

def validate_state(state): #converts the result of validation_error into Boolean
    return validation_error(state) is None

#PART 3: Inversion Parity check (see if solvable)
def count_inversions(state): #this create a new list containing all number tiles, but except 0
    tiles = []
    for tile in state:
        if tile != 0:
            tiles.append(tile)

    inversions = 0 #check the number of inversion, if it's even or odd
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions

def is_solvable(state):
    return validate_state(state) and count_inversions(state) % 2 == 0 #no reminder means its even, so True (solvable)

#PART4: Update the new movements, check position of 0
def apply_move(state, action):     # Convert the blank index to coordinates, and check the new position
    i = state.index(0) #this finds the position of the blank space, 0
    row, col = divmod(i, 3) #this returns the qotient (row), and the remainder (column)
    dr, dc = MOVES[action]
    row, col = row + dr, col + dc #these functions see the changes in row and column
    if not (0 <= row < 3 and 0 <= col < 3):
        return None #check if the new position is within 3x3 board
    j = row * 3 + col #convert to tuple index
    tiles = list(state)
    tiles[i], tiles[j] = tiles[j], tiles[i]
    return tuple(tiles) #tuples cannot be modified directly, so temporary convert to list to modify

#PART5: Generate successors if it was a legal movement
def get_successors(state): #check if the movement is legal, for legal ones, generate successors
    for action in MOVES:
        child = apply_move(state, action)
        if child is not None:
            yield action, child #unlike return, yield produce one result at a time, allowing to continue

#PART6: Check and verify solution, comparing with the goal state
def is_goal(state): #this one compare the current configuration with the goal configuration we defined
    return tuple(state) == GOAL

def verify_solution(start, moves):
    if not validate_state(start):
        return False #check if the initial configuration is valid
    state = tuple(start) #convert to tuple
    for action in moves:
        if action not in MOVES:
            return False #reject unrecognised movements
        state = apply_move(state, action)
        if state is None:
            return False #reject the solution if the movement is illegal
    return is_goal(state)
