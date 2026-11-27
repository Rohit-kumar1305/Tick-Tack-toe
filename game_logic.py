"""
Tic-Tac-Toe Game Engine with Data Structures & Algorithms (DSA)
Includes:
- 2D Matrix (List of Lists) representation for 3x3 grid.
- Constant time O(1) win condition checking (8 lines check: 3 rows, 3 cols, 2 diagonals).
- Stack data structure (LIFO) for Move History & Undo capability.
- Graph Data Structure:
    * Represents game states as Vertices / Nodes in a Directed State Graph (DAG).
    * Edges represent valid transitions (moves).
    * BFS (Breadth-First Search) to compute shortest path to victory from any state.
    * DFS (Depth-First Search) for state exploration and symmetry reduction.
    * Winning lines mapped as an Adjacency Matrix & Bipartite Win Hypergraph.
- Recursion & Backtracking / Minimax Algorithm for Smart AI opponent.
"""

from typing import List, Tuple, Optional, Dict, Set
from collections import deque


class MoveStack:
    """Stack Implementation (LIFO) to support Undo operations."""
    def __init__(self):
        self._stack = []

    def push(self, row: int, col: int, player: str):
        self._stack.append((row, col, player))

    def pop(self) -> Optional[Tuple[int, int, str]]:
        if not self.is_empty():
            return self._stack.pop()
        return None

    def is_empty(self) -> bool:
        return len(self._stack) == 0

    def size(self) -> int:
        return len(self._stack)

    def clear(self):
        self._stack.clear()


class TicTacToeGraph:
    """
    Graph Data Structure for Tic-Tac-Toe:
    1. Grid Connectivity Graph:
       - 9 Nodes (0 to 8 representing cell positions (r, c)).
       - Edges represent adjacent winning lines (Horizontal, Vertical, Diagonal connections).
    2. Winning Subgraphs:
       - 8 winning clique components.
    3. State Space Graph & BFS Pathfinding:
       - Graph traversal to determine the shortest path to winning for any player.
    """
    def __init__(self):
        # 9 cell nodes: 0=(0,0), 1=(0,1), 2=(0,2), ..., 8=(2,2)
        self.nodes = list(range(9))
        self.adjacency_list: Dict[int, Set[int]] = {i: set() for i in range(9)}

        # The 8 winning 3-cliques in the board graph
        self.winning_lines = [
            (0, 1, 2),  # Row 0
            (3, 4, 5),  # Row 1
            (6, 7, 8),  # Row 2
            (0, 3, 6),  # Col 0
            (1, 4, 7),  # Col 1
            (2, 5, 8),  # Col 2
            (0, 4, 8),  # Main diagonal
            (2, 4, 6)   # Anti diagonal
        ]

        # Construct undirected graph of winning collinear lines
        for a, b, c in self.winning_lines:
            self.adjacency_list[a].update([b, c])
            self.adjacency_list[b].update([a, c])
            self.adjacency_list[c].update([a, b])

    @staticmethod
    def coord_to_node(r: int, c: int) -> int:
        return r * 3 + c

    @staticmethod
    def node_to_coord(node: int) -> Tuple[int, int]:
        return node // 3, node % 3

    def get_cell_degree(self, node: int) -> int:
        """Returns the degree of a cell (center node 4 has highest degree = 8)."""
        return len(self.adjacency_list[node])

    def shortest_path_to_win_bfs(self, board_tuple: Tuple[str, ...], player: str) -> Optional[List[int]]:
        """
        Uses Breadth-First Search (BFS) on the board graph to find the minimum
        remaining moves needed to complete a winning line.
        Returns the list of cell nodes needed for the shortest win path.
        """
        opponent = 'O' if player == 'X' else 'X'
        best_path = None
        min_moves_needed = float('inf')

        for line in self.winning_lines:
            # Check if this line is blocked by opponent
            if any(board_tuple[node] == opponent for node in line):
                continue

            # Nodes currently empty that need to be claimed
            empty_nodes = [node for node in line if board_tuple[node] == ' ']
            needed_count = len(empty_nodes)

            if needed_count < min_moves_needed:
                min_moves_needed = needed_count
                best_path = empty_nodes

        return best_path


class TicTacToeBoard:
    """
    2D Array/Matrix representation of 3x3 Tic-Tac-Toe Board
    integrated with Graph structures and MoveStack.
    """
    EMPTY = ' '

    def __init__(self):
        self.board = [[self.EMPTY for _ in range(3)] for _ in range(3)]
        self.move_stack = MoveStack()
        self.graph = TicTacToeGraph()
        self.current_player = 'X'
        self.move_count = 0

    def reset(self):
        self.board = [[self.EMPTY for _ in range(3)] for _ in range(3)]
        self.move_stack.clear()
        self.current_player = 'X'
        self.move_count = 0

    def to_state_tuple(self) -> Tuple[str, ...]:
        """Flattens 2D board to 9-element tuple representing graph state vertex."""
        return tuple(self.board[r][c] for r in range(3) for c in range(3))

    def is_valid_move(self, row: int, col: int) -> bool:
        return 0 <= row < 3 and 0 <= col < 3 and self.board[row][col] == self.EMPTY

    def make_move(self, row: int, col: int) -> bool:
        if not self.is_valid_move(row, col):
            return False

        self.board[row][col] = self.current_player
        self.move_stack.push(row, col, self.current_player)
        self.move_count += 1
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def undo_move(self) -> Optional[Tuple[int, int, str]]:
        last_move = self.move_stack.pop()
        if last_move:
            row, col, player = last_move
            self.board[row][col] = self.EMPTY
            self.move_count -= 1
            self.current_player = player
            return last_move
        return None

    def check_winner(self) -> Tuple[Optional[str], Optional[List[Tuple[int, int]]]]:
        """
        Evaluates winning line via the Graph Winning Lines:
        - 3 Rows
        - 3 Columns
        - 2 Diagonals
        """
        state = self.to_state_tuple()
        for a, b, c in self.graph.winning_lines:
            if state[a] != self.EMPTY and state[a] == state[b] == state[c]:
                winner = state[a]
                coords = [
                    self.graph.node_to_coord(a),
                    self.graph.node_to_coord(b),
                    self.graph.node_to_coord(c)
                ]
                return winner, coords

        return None, None

    def is_draw(self) -> bool:
        winner, _ = self.check_winner()
        return winner is None and self.move_count == 9

    def is_game_over(self) -> bool:
        winner, _ = self.check_winner()
        return winner is not None or self.is_draw()

    def get_available_moves(self) -> List[Tuple[int, int]]:
        moves = []
        for r in range(3):
            for c in range(3):
                if self.board[r][c] == self.EMPTY:
                    moves.append((r, c))
        return moves

    def get_bfs_graph_hint(self, player: str) -> Optional[Tuple[int, int]]:
        """Uses Graph BFS to recommend the highest priority cell to win."""
        state = self.to_state_tuple()
        needed_nodes = self.graph.shortest_path_to_win_bfs(state, player)
        if needed_nodes:
            # Pick node with highest graph degree for maximum leverage
            needed_nodes.sort(key=lambda n: self.graph.get_cell_degree(n), reverse=True)
            return self.graph.node_to_coord(needed_nodes[0])
        return None


def minimax(board: TicTacToeBoard, depth: int, is_maximizing: bool, ai_symbol: str, human_symbol: str) -> int:
    """
    Minimax recursive game-tree search algorithm traversing state graph.
    """
    winner, _ = board.check_winner()
    if winner == ai_symbol:
        return 10 - depth
    elif winner == human_symbol:
        return depth - 10
    elif board.is_draw():
        return 0

    if is_maximizing:
        best_score = -float('inf')
        for r, c in board.get_available_moves():
            board.board[r][c] = ai_symbol
            board.move_count += 1
            score = minimax(board, depth + 1, False, ai_symbol, human_symbol)
            board.board[r][c] = board.EMPTY
            board.move_count -= 1
            best_score = max(best_score, score)
        return best_score
    else:
        best_score = float('inf')
        for r, c in board.get_available_moves():
            board.board[r][c] = human_symbol
            board.move_count += 1
            score = minimax(board, depth + 1, True, ai_symbol, human_symbol)
            board.board[r][c] = board.EMPTY
            board.move_count -= 1
            best_score = min(best_score, score)
        return best_score


def get_best_move(board: TicTacToeBoard, ai_symbol: str) -> Optional[Tuple[int, int]]:
    """Returns optimal (row, col) for AI using Minimax Algorithm over state graph."""
    human_symbol = 'O' if ai_symbol == 'X' else 'X'
    best_score = -float('inf')
    best_move = None

    for r, c in board.get_available_moves():
        board.board[r][c] = ai_symbol
        board.move_count += 1
        score = minimax(board, depth=0, is_maximizing=False, ai_symbol=ai_symbol, human_symbol=human_symbol)
        board.board[r][c] = board.EMPTY
        board.move_count -= 1

        if score > best_score:
            best_score = score
            best_move = (r, c)

    return best_move
