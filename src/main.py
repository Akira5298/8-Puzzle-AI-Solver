"""Command-line solver for a benchmark case or custom board."""
#so the purpose of this file is to allow the user to interact with the intelligent agent
import argparse
from puzzle import CASES, apply_move, verify_solution, validation_error
from algorithms import ALGORITHMS, LABELS
import sys
from statistics import median


#PART 1: Display the board in a 3x3 format
def print_board(state):
    for i in range(0, 9, 3): #iterate through the tuple in groups of three
        print(' '.join(str(x) if x else '_' for x in state[i:i+3])) #convert the tiles to strings, and display 0 as a blank (_)


#PART 2: Allow the user to solve a puzzle from the command line
def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument('--algorithm', choices=ALGORITHMS, default='astar_manhattan') #if no algorithm is given, use A* with Manhattan distance
    group = parser.add_mutually_exclusive_group() #this allows only one of the following two arguments to be used
    group.add_argument('--case', choices=CASES, default='T4') #T4 is the default test case
    group.add_argument('--state', nargs='+', type=int) #allow the user to enter their own configuration
    parser.add_argument("--repeats", type=int, default=1) #number of times to run the algorithm
    args = parser.parse_args()
    if args.repeats < 1: #see if the number of repetitions is valid
        parser.error("repeats must be positive")
    state = tuple(args.state) if args.state is not None else CASES[args.case] #use the custom state if it was given, otherwise use the selected test case
    solve_and_print(state, args.algorithm, args.repeats)


#PART 3: Solve the puzzle and display the results
def solve_and_print(state, name, repeats=1):
    error = validation_error(state) #check the input before performing the search
    if error is not None:
        print(f'INVALID INPUT: {error}')
        return
    trials = [ALGORITHMS[name](state) for _ in range(repeats)] #run the algorithm for the given number of repetitions
    result = trials[-1] #get the result from the last repetition
    #display the measurements obtained from the selected algorithm
    print(f'Status: {result.status}\nCost: {result.cost}\nExpanded: {result.expanded}')
    print(f'Generated: {result.generated}\nPeak frontier: {result.peak_frontier}\nTime: {median(r.elapsed_ms for r in trials):.3f} ms') #use the median of the execution times
    if result.moves is not None: #if a solution was found, display the movements
        print('Verified:', verify_solution(state, result.moves)) #see if the movements actually reach the goal state
        print('Initial state:')
        print_board(state)
        for i, action in enumerate(result.moves, 1): #enumerate starts counting from 1 instead of 0
            state = apply_move(state, action) #update the current configuration after each movement
            print(f'\nMove {i}: {action}')
            print_board(state)



#PART 4: Let the user select the test case and algorithm
def choose_case():
    case = input(f'Test case ({", ".join(CASES)}): ').strip().upper() #remove spaces at the ends and convert to uppercase (exp. t4 -> T4)
    if case in CASES: #see if the test case exists in CASES
        return case
    print('Invalid case.')
    return None


def choose_algorithm():
    names = list(ALGORITHMS) #get the names of all the available algorithms
    for i, name in enumerate(names, 1):
        print(f'{i}. {LABELS[name]}')
    choice = input('Choose algorithm: ').strip()
    if choice.isdigit() and 1 <= int(choice) <= len(names): #check if the selected option is a number within the range
        return names[int(choice) - 1] #subtract 1 since the list starts from index 0
    print('Invalid option.')
    return None


def ask_save():
    return input('Save figures as PNG? (y/n): ').strip().lower() in ('y', 'yes') #returns True if the user enters y or yes


#PART 5: Create the interactive menu
def menu():
    from benchmark import run_experiments, depth_limit_experiment, DEFAULT_OUTPUT
    from visualisation import plot_metrics, plot_solution_path, plot_depth_limit, read_csv
    rows = None #store the experimental results so we can use them again
    while True: #repeat until the user selects exit
        print('\n=== 8-PUZZLE SEARCH AGENT ===')
        print('1. Solve a test case')
        print('2. Solve your own puzzle')
        print('3. Run all experiments (CSV)')
        print('4. Performance graphs')
        print('5. Solution path figure')
        print('6. DFS depth-limit experiment and graph')
        print('0. Exit')
        choice = input('Select an option: ').strip()
        if choice == '0': #exit the menu
            return
        #option 1 and 2 are both for solving the puzzle (test case or custom input)
        if choice in ('1', '2'):
            if choice == '1':
                case = choose_case()
                if not case: #if invalid case, go back to the menu
                    continue
                state = CASES[case]
            else:
                text = input('Enter 9 numbers (0 = blank): ')
                try:
                    state = tuple(int(v) for v in text.replace(',', ' ').split()) #allow both commas and spaces between the numbers, and convert to tuple
                except ValueError:
                    print('INVALID INPUT: use integers only.')
                    continue
            error = validation_error(state) #see if there are 9 different integers between 0 and 8
            if error is not None:
                print(f'INVALID INPUT: {error}')
                continue
            name = choose_algorithm() #let the user choose the algorithm after validation
            if name:
                solve_and_print(state, name)
        elif choice == '3':
            rows = run_experiments() #run the main experiment and save the results
        #option 4: Display the performance graphs
        elif choice == '4':
            if rows is None: #if we have not run the experiment in this session
                file = DEFAULT_OUTPUT / 'benchmark_results.csv'
                if file.exists():
                    rows = read_csv(file) #use the CSV file if results already exist
                else:
                    rows = run_experiments() #otherwise run the experiment first
            plot_metrics(rows, save=ask_save(), show=True)
        #option 5: Display the solution path of a test case
        elif choice == '5':
            case = choose_case()
            if case:
                name = choose_algorithm()
                if name:
                    plot_solution_path(case, name, save=ask_save(), show=True)
        #option 6: Examine the effect of different DFS depth limits
        elif choice == '6':
            results = depth_limit_experiment()
            plot_depth_limit(results, save=ask_save(), show=True) #generate the graph using the results from the experiment
        else:
            print('Invalid option.')


#PART 6: Decide whether to use the command line or the interactive menu
if __name__ == '__main__':
    if len(sys.argv) > 1: #see if the user entered any command-line arguments
        cli()
    else:
        try:
            menu()
        except (EOFError, KeyboardInterrupt): #allow the user to exit the menu using Ctrl+C or end of input
            print('\nExiting.')
