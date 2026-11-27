"""
Comprehensive Automated Unit Tests for Tic-Tac-Toe DSA Project
Validates:
- 2D Array Board Initialization & Updates
- Turn Management & Boundary Checks
- Winning Conditions: 3 Rows, 3 Columns, 2 Diagonals
- Draw Conditions
- MoveStack (Stack Data Structure) & Undo Operation
- Minimax AI (Recursion & Optimal Decision Making)
"""

import unittest
from game_logic import TicTacToeBoard, MoveStack, TicTacToeGraph, get_best_move


class TestGraphDataStructure(unittest.TestCase):
    def setUp(self):
        self.graph = TicTacToeGraph()

    def test_graph_nodes_and_degrees(self):
        self.assertEqual(len(self.graph.nodes), 9)
        # Center node (4) is part of 4 winning lines (row 1, col 1, both diags), so connected to 8 nodes
        self.assertEqual(self.graph.get_cell_degree(4), 8)
        # Corner node (0) is part of row 0, col 0, and main diag -> connected to 6 nodes
        self.assertEqual(self.graph.get_cell_degree(0), 6)

    def test_bfs_shortest_path(self):
        # Human X has 2 marks at (0,0) and (0,1). Shortest path to win should find node 2 (0,2)
        board = TicTacToeBoard()
        board.make_move(0, 0)  # X
        board.make_move(1, 0)  # O
        board.make_move(0, 1)  # X
        # Board state
        state = board.to_state_tuple()
        needed_nodes = self.graph.shortest_path_to_win_bfs(state, 'X')
        self.assertEqual(needed_nodes, [2])  # cell (0,2)


class TestMoveStack(unittest.TestCase):
    def test_stack_operations(self):
        stack = MoveStack()
        self.assertTrue(stack.is_empty())
        self.assertEqual(stack.size(), 0)

        stack.push(0, 0, 'X')
        stack.push(1, 1, 'O')
        self.assertFalse(stack.is_empty())
        self.assertEqual(stack.size(), 2)

        popped = stack.pop()
        self.assertEqual(popped, (1, 1, 'O'))
        self.assertEqual(stack.size(), 1)

        popped2 = stack.pop()
        self.assertEqual(popped2, (0, 0, 'X'))
        self.assertTrue(stack.is_empty())
        self.assertIsNone(stack.pop())


class TestTicTacToeBoard(unittest.TestCase):
    def setUp(self):
        self.board = TicTacToeBoard()

    def test_initial_state(self):
        self.assertEqual(self.board.current_player, 'X')
        self.assertEqual(self.board.move_count, 0)
        for r in range(3):
            for c in range(3):
                self.assertEqual(self.board.board[r][c], ' ')

    def test_make_move_and_turns(self):
        self.assertTrue(self.board.make_move(0, 0))  # X
        self.assertEqual(self.board.board[0][0], 'X')
        self.assertEqual(self.board.current_player, 'O')

        self.assertFalse(self.board.make_move(0, 0))  # already occupied
        self.assertFalse(self.board.make_move(3, 3))  # out of bounds

        self.assertTrue(self.board.make_move(0, 1))  # O
        self.assertEqual(self.board.board[0][1], 'O')
        self.assertEqual(self.board.current_player, 'X')

    def test_row_win(self):
        # X: (0,0), O: (1,0), X: (0,1), O: (1,1), X: (0,2)
        moves = [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]
        for r, c in moves:
            self.board.make_move(r, c)
        winner, win_cells = self.board.check_winner()
        self.assertEqual(winner, 'X')
        self.assertEqual(win_cells, [(0, 0), (0, 1), (0, 2)])

    def test_column_win(self):
        # X: (0,0), O: (0,1), X: (1,0), O: (1,1), X: (2,0)
        moves = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0)]
        for r, c in moves:
            self.board.make_move(r, c)
        winner, win_cells = self.board.check_winner()
        self.assertEqual(winner, 'X')
        self.assertEqual(win_cells, [(0, 0), (1, 0), (2, 0)])

    def test_diagonal_win(self):
        # Main diagonal: (0,0), (1,1), (2,2)
        moves = [(0, 0), (0, 1), (1, 1), (0, 2), (2, 2)]
        for r, c in moves:
            self.board.make_move(r, c)
        winner, _ = self.board.check_winner()
        self.assertEqual(winner, 'X')

    def test_anti_diagonal_win(self):
        # Anti-diagonal: (0,2), (1,1), (2,0)
        moves = [(0, 2), (0, 0), (1, 1), (0, 1), (2, 0)]
        for r, c in moves:
            self.board.make_move(r, c)
        winner, _ = self.board.check_winner()
        self.assertEqual(winner, 'X')

    def test_draw_condition(self):
        # X O X
        # X X O
        # O X O
        board_layout = [
            ['X', 'O', 'X'],
            ['X', 'X', 'O'],
            ['O', 'X', 'O']
        ]
        self.board.board = board_layout
        self.board.move_count = 9
        self.assertTrue(self.board.is_draw())

    def test_undo_functionality(self):
        self.board.make_move(1, 1)  # X
        self.board.make_move(0, 0)  # O
        self.assertEqual(self.board.move_count, 2)

        undone = self.board.undo_move()
        self.assertEqual(undone, (0, 0, 'O'))
        self.assertEqual(self.board.board[0][0], ' ')
        self.assertEqual(self.board.current_player, 'O')
        self.assertEqual(self.board.move_count, 1)

    def test_minimax_ai_blocks_winning_move(self):
        # Human X has 2 in a row: (0,0), (0,1). AI O should block at (0,2)
        self.board.make_move(0, 0)  # X
        self.board.make_move(1, 1)  # O
        self.board.make_move(0, 1)  # X
        # Board:
        # X X _
        # _ O _
        # _ _ _
        best_move = get_best_move(self.board, 'O')
        self.assertEqual(best_move, (0, 2))

    def test_minimax_ai_takes_winning_move(self):
        # AI O has (1,0), (1,1). AI O should win at (1,2)
        self.board.board = [
            ['X', ' ', 'X'],
            ['O', 'O', ' '],
            [' ', ' ', ' ']
        ]
        self.board.move_count = 4
        self.board.current_player = 'O'
        best_move = get_best_move(self.board, 'O')
        self.assertEqual(best_move, (1, 2))


if __name__ == '__main__':
    unittest.main()
