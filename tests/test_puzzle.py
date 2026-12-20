import sys
from pathlib import Path

# Make the source folder available when running tests from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import unittest
from puzzle import CASES, EXPECTED, GOAL, validate_state, validation_error, is_solvable, apply_move, verify_solution
from heuristics import misplaced_tiles, manhattan_distance, zero_heuristic, linear_conflict
from search import bfs, astar, depth_limited_dfs


class PuzzleTests(unittest.TestCase):
    def test_validation(self):
        for bad in [(1,2,3,4,5,6,7,7,0), (1,2,3,4,5,6,7,9,0), (1,2,3,4,5,6,7,0)]:
            self.assertFalse(validate_state(bad))
            self.assertEqual(astar(bad).status, 'INVALID')
        self.assertFalse(is_solvable(CASES['T8']))

    def test_validation_messages(self):
        self.assertIn('received 8', validation_error((1,2,3,4,5,6,7,0)))
        self.assertIn('between 0 and 8', validation_error((1,2,3,4,5,6,7,9,0)))
        self.assertIn('duplicates', validation_error((1,2,3,4,5,6,7,7,0)))
        self.assertIn('integers', validation_error((1,2,3,4,5,6,7,8,'0')))
        self.assertIsNone(validation_error(GOAL))

    def test_moves(self):
        self.assertEqual(apply_move(CASES['T3'], 'Down'), CASES['T2'])
        self.assertIsNone(apply_move(GOAL, 'Down'))

    def test_heuristics(self):
        self.assertEqual(misplaced_tiles(CASES['T4']), 7)
        self.assertEqual(manhattan_distance(CASES['T4']), 8)
        self.assertEqual(manhattan_distance(GOAL), 0)

    def test_optimal_costs(self):
        for case, state in CASES.items():
            for solver in (bfs, astar, lambda s: astar(s, misplaced_tiles), lambda s: astar(s, zero_heuristic), lambda s: astar(s, linear_conflict)):
                result = solver(state)
                if EXPECTED[case] is None:
                    self.assertEqual(result.status, 'UNSOLVABLE')
                else:
                    self.assertEqual(result.cost, EXPECTED[case])
                    self.assertTrue(verify_solution(state, result.moves))

    def test_linear_conflict(self):
        from collections import deque
        from puzzle import get_successors
        queue = deque([GOAL])
        distances = {GOAL: 0}
        values = {GOAL: 0}
        while queue:
            state = queue.popleft()
            h = values[state]
            self.assertLessEqual(manhattan_distance(state), h)
            self.assertLessEqual(h, distances[state])
            for _, child in get_successors(state):
                if child not in distances:
                    distances[child] = distances[state] + 1
                    values[child] = linear_conflict(child)
                    queue.append(child)
                self.assertLessEqual(abs(h-values[child]), 1)
        self.assertEqual(len(distances), 181440)

    def test_dfs_and_limits(self):
        result = depth_limited_dfs(CASES['T3'])
        if result.status == 'SOLVED':
            self.assertTrue(verify_solution(CASES['T3'], result.moves))
        else:
            self.assertEqual(result.status, 'LIMIT_REACHED')
        self.assertEqual(astar(CASES['T3'], limit=0).status, 'LIMIT_REACHED')
        self.assertEqual(depth_limited_dfs(CASES['T3'], depth_limit=0).status, 'DEPTH_LIMIT_REACHED')


if __name__ == '__main__':
    unittest.main()
