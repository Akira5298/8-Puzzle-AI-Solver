"""Draw performance graphs and solution boards from the search results."""
#so the purpose of this file is to visualise the experimental results and the solution movements
import argparse
import csv
from pathlib import Path
import matplotlib.pyplot as plt
from algorithms import ALGORITHMS, LABELS
from puzzle import CASES, EXPECTED, apply_move, verify_solution
from search import MAX_EXPANSIONS

BASE = Path(__file__).resolve().parent.parent #get the main project folder


#PART 1: Read the experimental results from CSV
def read_csv(path):
    with Path(path).open() as file:
        return list(csv.DictReader(file)) #read the CSV as a list of dictionaries


#PART 2: Save and display the figures
def finish(fig, name, output, save, show):
    fig.tight_layout() #adjust the spacing to avoid overlapping labels
    if save:
        Path(output).mkdir(parents=True, exist_ok=True) #create the output folder if it does not exist
        fig.savefig(Path(output) / name, dpi=300, bbox_inches='tight') #save the figure with 300 dpi
    if show:
        plt.show()
    plt.close(fig) #close the figure after saving or displaying


#PART 3: Convert the measurements into numbers
def number(value):
    #if the algorithm did not find a solution, we cannot show the cost as 0
    if value is None or value == '': #see if the measurement is missing
        return float('nan') #nan means there is no value to plot (not zero)
    return float(value)


#PART 4: Generate the performance graphs
def plot_metrics(rows, output=BASE / 'plots', save=True, show=False):
    #only solvable configurations have a known optimal depth
    cases = []
    depths = [] #store the optimal solution depths
    for case in CASES:
        if EXPECTED[case] is not None: #ignore T8 since it has no solution
            for row in rows:
                if row['case'] == case:
                    cases.append(case) #only include cases that exist in the results
                    depths.append(EXPECTED[case])
                    break

    #STEP1: Create a dictionary to access the results of each algorithm and test case
    lookup = {}
    for row in rows:
        lookup[(row['case'], row['algorithm'])] = row #use both the case and algorithm as the key

    #STEP2: Define the metrics to be compared
    metrics = [
        ('median_ms', 'Median time (ms)'),
        ('expanded', 'Expanded nodes'),
        ('generated', 'Generated nodes'),
        ('peak_frontier', 'Peak frontier entries'),
        ('cost', 'Solution cost (moves)')
    ]
    markers = ['o', 's', '^', 'v', 'D', 'P'] #different marker for each algorithm

    #STEP3: Create a separate graph for each metric
    for field, label in metrics:
        fig, ax = plt.subplots(figsize=(10, 5)) #create a new figure
        for name, marker in zip(ALGORITHMS, markers):
            selected = []
            values = []
            for case in cases:
                row = lookup.get((case, name), {}) #get the measurements for this case and algorithm
                selected.append(row)
                values.append(number(row.get(field))) #convert the value to a number before plotting

            #plot the values of the selected algorithm
            line, = ax.plot(depths, values, marker=marker, label=LABELS[name])
            #mark incomplete searches without giving them a solution cost
            for depth, value, row in zip(depths, values, selected):
                status = row.get('status') #check if the search was completed or not
                if status is not None and status != 'SOLVED':
                    if field != 'cost': #for measurements other than cost, show an x for incomplete searches
                        ax.scatter(depth, value, marker='x', s=90,
                                   color=line.get_color(), zorder=5)
                    else:
                        ax.annotate(f'{name}: not solved', (depth, 0), #display a label instead of plotting a false solution cost
                                    rotation=90, fontsize=7)

        #STEP4: Set the scale, labels and other properties of the graphs
        if field == 'expanded':
            ax.axhline(MAX_EXPANSIONS, linestyle='--', color='grey', #horizontal line representing the node expansion limit
                       label='Expansion cap')
        if field == 'cost':
            ax.plot(depths, depths, 'k--', alpha=0.5, label='Known optimum') #show the known optimal cost for comparison
        else:
            ax.set_yscale('symlog', linthresh=1) #symlog allows us to show both zero and large values on the same graph

        tick_labels = []
        for depth, case in zip(depths, cases):
            tick_labels.append(f'{depth}\n({case})') #display both the optimal depth and the test case
        ax.set_xticks(depths, tick_labels)
        ax.set_xlabel('Optimal solution length (test case)')
        ax.set_ylabel(label)
        title = label + ' vs optimal solution depth'
        if field != 'cost':
            title += ' (× = incomplete)' #explain what x means in the title
        ax.set_title(title)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)
        finish(fig, field + '.png', output, save, show) #save or display this figure


#PART 5: Draw one board configuration
def draw_board(ax, board):
    for index, tile in enumerate(board):
        row, col = divmod(index, 3) #convert the tuple index to row and column
        colour = 'white'
        if tile == 0:
            colour = 'lightgray' #use grey colour for the blank space
        square = plt.Rectangle((col, 2 - row), 1, 1,
                               facecolor=colour, edgecolor='black') #each square has width and height of 1
        ax.add_patch(square)
        if tile != 0: #only display the number for non-blank tiles
            ax.text(col + 0.5, 2 - row + 0.5, str(tile),
                    ha='center', va='center', fontsize=13)
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 3)
    ax.set_aspect('equal') #keep the tiles square


#PART 6: Visualise the solution path (display the board after each movement)
def plot_solution_path(case='T3', algorithm='astar_manhattan',
                       output=BASE / 'plots', save=True, show=False):
    state = CASES[case]
    result = ALGORITHMS[algorithm](state) #solve the selected case using the chosen algorithm
    if result.moves is None: #if there is no solution, there is no path to visualise
        print(f'{case}: {result.status}; no path to plot.')
        return
    assert verify_solution(state, result.moves) #see if the solution actually reaches the goal

    #replay the movements one by one, and store the resulting configurations
    boards = [state] #first board is the initial configuration
    for action in result.moves:
        state = apply_move(state, action)
        boards.append(state) #store the new configuration after each movement

    cols = min(8, len(boards)) #maximum 8 boards per row
    rows = (len(boards) + cols - 1) // cols #round up to get enough rows to display all the boards
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 1.65, rows * 2),
                             squeeze=False) #keep axes as a 2D array even if there is only one row
    for ax in axes.flat:
        ax.axis('off') #hide the axis around each board
    for i, (ax, board) in enumerate(zip(axes.flat, boards)):
        draw_board(ax, board)
        if i == 0:
            label = 'Start'
        else:
            label = f'{i}. {result.moves[i - 1]}' #show the movement used to reach this board
        if i == len(boards) - 1:
            label += ' (goal)' #label the last board as goal
        ax.set_title(label)
    fig.suptitle(f'{case}: {LABELS[algorithm]} — {result.cost} moves', fontsize=11)
    finish(fig, f'solution_path_{case}_{algorithm}.png', output, save, show)


#PART 7: Generate the graph for DFS depth limit experiment
def plot_depth_limit(rows, output=BASE / 'plots', save=True, show=False):
    if not rows: #if there are no results, do not generate the graph
        return
    limits = []
    expanded = []
    costs = []
    for row in rows:
        limits.append(str(row['depth_limit'])) #get the depth limit of each experiment
        expanded.append(int(row['expanded']))
        costs.append(number(row['cost'])) #if there is no solution, number() returns nan

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(limits, expanded, alpha=0.6, label='Expanded nodes') #display expanded nodes using a bar graph
    ax.set_xlabel('DFS depth limit')
    ax.set_ylabel('Expanded nodes')
    ax.set_ylim(0, max(1, max(expanded)) * 1.25) #leave some space above the tallest bar for the labels

    #why use a second axis? because solution cost and expanded nodes have very different scales
    other = ax.twinx() #second y-axis for solution cost
    other.plot(limits, costs, marker='o', label='Solution cost')
    other.set_ylabel('Solution cost (moves)')
    for i, row in enumerate(rows):
        status = row['status'].replace('_', ' ') #replace underscores with spaces for display
        ax.annotate(status, (i, expanded[i]), xytext=(0, 4),
                    textcoords='offset points', ha='center', fontsize=7)
    fig.legend(loc='upper left', bbox_to_anchor=(0.1, 0.93))
    ax.set_title(f'DFS depth-limit experiment ({rows[0]["case"]})')
    finish(fig, 'dfs_depth_limit.png', output, save, show)


#PART 8: This is the command-line part for generating the figures
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--results', type=Path, default=BASE / 'results') #folder containing the CSV results
    parser.add_argument('--output', type=Path, default=BASE / 'plots')
    parser.add_argument('--case', choices=CASES, default='T3') #T3 is the default case for the solution path
    parser.add_argument('--show', action='store_true')
    args = parser.parse_args()

    benchmark_file = args.results / 'benchmark_results.csv'
    if benchmark_file.exists(): #only plot the metrics if the result file exists
        rows = read_csv(benchmark_file)
        plot_metrics(rows, args.output, show=args.show)
    depth_file = args.results / 'depth_limit_results.csv'
    if depth_file.exists(): #see if the DFS depth limit experiment was already performed
        rows = read_csv(depth_file)
        plot_depth_limit(rows, args.output, show=args.show)
    plot_solution_path(args.case, output=args.output, show=args.show)


if __name__ == '__main__':
    main()
