# Mini Project: Tic-Tac-Toe (Data Structures & Algorithms)

**Author:** Rohit Kumar  
**Registration Number:** 12528613  
**Course / Department:** B.Tech CSE, School of Computer Science  
**University:** Lovely Professional University (LPU), Phagwara, Punjab  

---

## 📌 Project Overview
This project is an end-to-end implementation of the classic **Tic-Tac-Toe** game designed strictly according to the course presentation requirements. It demonstrates practical applications of fundamental **Data Structures and Algorithms (DSA)** in Python.

The project includes:
1. **Tkinter Modern Graphical User Interface (GUI)**: Rich visual board, responsive clicks, real-time scoreboard, undo feature, and highlight on winning patterns.
2. **Interactive Command-Line Interface (CLI)**: For terminal play and quick debugging.
3. **Smart AI Opponent**: Uses the **Minimax Algorithm** (Recursion & Game Tree Backtracking) to provide an unbeatable computer opponent.
4. **Undo Functionality**: Implemented using a **Stack Data Structure (LIFO)**.
5. **Full Unit Test Suite**: Automated verification of board states, win/draw detection, and AI decisions.

---

## 🧠 Data Structures & Algorithms Used

| Component / Feature | Data Structure / Algorithm | Time Complexity | Description |
| :--- | :--- | :--- | :--- |
| **Game Board** | 2D Array / Matrix (`List[List[str]]`) | $O(1)$ access | Stores the 3 × 3 grid cells. |
| **Win Detection** | Pattern Checking Matrix | $O(1)$ | Scans 8 winning lines: 3 rows, 3 columns, and 2 diagonals. |
| **Undo Move History**| Stack (`LIFO`) | $O(1)$ push/pop | Records moves and allows players to backtrack. |
| **Smart AI Mode** | Minimax Algorithm (Backtracking) | $O(b^d) = O(9!)$ | Explores game state tree recursively to pick the optimal move. |
| **Scoreboard Tracking**| Hash Map / Dictionary | $O(1)$ | Tracks wins for Player X, Player O, and Draws. |

---

## 📂 Project Structure

```
DSA PROJECT/
├── game_logic.py     # Core engine: 2D Matrix board, Stack class, Win/Draw checks, Minimax AI
├── gui_game.py       # Modern Tkinter GUI with 2-Player & AI modes, Undo, and Scoreboard
├── cli_game.py       # Interactive Terminal/Console version
├── test_game.py      # Automated Unit Tests (11 test cases)
└── README.md         # Comprehensive project documentation
```

---

## 🚀 How to Run

### 1. Run Modern GUI Version
```bash
python gui_game.py
```
- Click any of the 9 cells on the 3 × 3 grid.
- Toggle between **2 Players** or **vs AI (Minimax)**.
- Click **↶ Undo (Stack)** to revert previous moves.
- Click **🔄 New Game** to start a new round without resetting overall scores.

### 2. Run CLI Terminal Version
```bash
python cli_game.py
```
- Choose between 2-Player or vs AI modes.
- Enter cell numbers `1-9` or row & column coordinates (e.g. `1 1`).
- Enter `u` at any time to undo the last move.

### 3. Run Automated Tests
```bash
python test_game.py
```
All 11 unit tests will run and verify board logic, stack operations, winning conditions, and Minimax AI accuracy.
