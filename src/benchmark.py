"""Repeat experiments, verify paths, and retain raw trials and summaries."""
#so the purpose of this file is to run experiments and compare the performance of the algorithms
import argparse
import csv
import platform
import statistics
from pathlib import Path
from puzzle import CASES, EXPECTED, verify_solution
from algorithms import ALGORITHMS
from search import depth_limited_dfs

DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / 'results' #the results are stored in the results folder of the project


#PART 1: Export the results into a CSV file
def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True) #create the folder if it does not exist
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])) #use the keys of the first row as column names
        writer.writeheader()
        writer.writerows(rows) #write all the rows to the file


#PART 2: Measure the performance of each algorithm for a selected test case
def measure(case, name, solver, repeats, depth_limit=None):
    trials = [] #store the results from each repetition
    for trial in range(1, repeats + 1):
        result = solver(CASES[case]) #run the selected algorithm on the initial configuration
        verified = verify_solution(CASES[case], result.moves) if result.moves is not None else None #verify the solution only if movements were returned
        if result.status == 'SOLVED' and not verified:
            raise RuntimeError(f'Invalid solution: {case}, {name}') #stop the experiment if the algorithm returns an invalid solution
        #store the measurements and see if the cost is same as the expected optimal cost
        row = dict(case=case, algorithm=name, depth_limit=depth_limit,
                   expected_cost=EXPECTED[case], status=result.status, cost=result.cost,
                   verified=verified, optimal=result.cost == EXPECTED[case] if verified else None,
                   expanded=result.expanded, generated=result.generated,
                   peak_frontier=result.peak_frontier, elapsed_ms=result.elapsed_ms)
        trials.append(dict(trial=trial, **row)) #add the trial number to the result
    #why exclude trial and elapsed_ms? because these two can be different for every test
    base = {k:v for k,v in trials[0].items() if k not in ('trial', 'elapsed_ms')}
    assert all({k:v for k,v in r.items() if k not in ('trial','elapsed_ms')} == base for r in trials) #see if all the measurements except time and trial number are the same
    times = [r['elapsed_ms'] for r in trials] #get the execution time from every trial
    return trials, dict(**base, median_ms=statistics.median(times), mean_ms=statistics.mean(times), min_ms=min(times), max_ms=max(times)) #return raw results and the summary (median, mean, min and max time)


#PART 3: Run the main experiment (all test configurations and algorithms)
def run_experiments(repeats=5, output=DEFAULT_OUTPUT, cases=None):
    if repeats < 1: #the number of repetitions must be at least 1
        raise ValueError('Repeats must be positive')
    output = Path(output)
    raw, summary = [], [] #create two empty lists (individual trials and summary)
    print(f"{'Case':5} {'Algorithm':20} {'Status':22} {'Cost':>5} {'Expanded':>10} {'Generated':>10} {'Peak':>8} {'Median ms':>10}")
    for case in cases or CASES: #if no specific cases are given, use all the cases
        for name, solver in ALGORITHMS.items(): #repeat this for all six algorithms
            trials, row = measure(case, name, solver, repeats, 31 if name == 'dfs' else None) #31 is the default depth limit of DFS
            raw.extend(trials) #add all the individual trials
            summary.append(row) #add the summary for this case and algorithm
            print(f"{case:5} {name:20} {row['status']:22} {str(row['cost']):>5} {row['expanded']:10} {row['generated']:10} {row['peak_frontier']:8} {row['median_ms']:10.3f}", flush=True)
    #save both the individual trials and the summary of each experiment
    write_csv(output / 'raw_trials.csv', raw)
    write_csv(output / 'benchmark_results.csv', summary)
    (output / 'environment.txt').write_text(f'Python: {platform.python_version()}\nOS: {platform.platform()}\nCPU: {platform.processor() or platform.machine()}\nRepeats: {repeats}\nTiming includes validation, search and reconstruction; excludes verification and printing.\n') #record the environment in which the experiment was performed
    return summary


#PART 4: Examine how changing depth limit affects the DFS algorithm
def depth_limit_experiment(case='T5', limits=(10,16,20,25,31), repeats=5, output=DEFAULT_OUTPUT):
    if repeats < 1 or any(l < 0 for l in limits): #see if the parameters are valid or not
        raise ValueError('Invalid repeat count or depth limit')
    raw, summary = [], []
    for limit in limits:
        trials, row = measure(case, 'dfs', lambda s: depth_limited_dfs(s, depth_limit=limit), repeats, limit) #lambda allows us to use DFS with the selected depth limit
        raw.extend(trials)
        summary.append(row)
        print(f"L={limit}: {row['status']}, cost={row['cost']}, expanded={row['expanded']}, median={row['median_ms']:.3f} ms", flush=True)
    write_csv(Path(output)/'depth_limit_raw.csv', raw) #save the raw results of the depth limit experiment
    write_csv(Path(output)/'depth_limit_results.csv', summary) #save the summary
    return summary


#PART 5: This is the command-line part (allows user to set the parameters)
def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repeats', type=int, default=5)
    p.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    p.add_argument('--cases', nargs='+', choices=CASES)
    p.add_argument('--depth-study', action='store_true') #if this argument is given, run the depth limit experiment instead
    a = p.parse_args() #get the arguments entered by the user
    if a.repeats < 1:
        p.error('repeats must be positive')
    if a.depth_study:
        depth_limit_experiment(repeats=a.repeats, output=a.output)
    else:
        run_experiments(a.repeats, a.output, a.cases)


if __name__ == '__main__': #run main only when this file is executed directly
    main()
