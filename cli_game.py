"""
CLI Version of Tic-Tac-Toe
Designed for Terminal / Command-Line execution.
Follows all rules and slides from the presentation.
"""

from game_logic import TicTacToeBoard, get_best_move
import os


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    print("=" * 55)
    print("      MINI PROJECT : DATA STRUCTURES & ALGORITHMS")
    print("                   TIC-TAC-TOE")
    print("=" * 55)
    print("Student: Rohit Kumar  |  Reg. No: 12528613")
    print("B.Tech CSE  |  Lovely Professional University")
    print("=" * 55)


def display_board(board: TicTacToeBoard):
    print("\n   1   2   3")
    for r in range(3):
        row_str = f"{r + 1}  "
        for c in range(3):
            val = board.board[r][c]
            row_str += f" {val} "
            if c < 2:
                row_str += "|"
        print(row_str)
        if r < 2:
            print("  ---+---+---")
    print()


def display_cell_mapping_guide():
    print("Grid Position Guide (Row 1-3, Col 1-3 or 1-9):")
    print(" 1 | 2 | 3 ")
    print("---+---+---")
    print(" 4 | 5 | 6 ")
    print("---+---+---")
    print(" 7 | 8 | 9 \n")


def parse_input(user_inp: str):
    """
    Accepts:
    - 'u' for Undo
    - single number 1-9
    - row, col like '1 2' or '1,2'
    """
    user_inp = user_inp.strip().lower()
    if user_inp == 'u':
        return 'undo', 0, 0

    if user_inp.isdigit():
        num = int(user_inp)
        if 1 <= num <= 9:
            r = (num - 1) // 3
            c = (num - 1) % 3
            return 'move', r, c

    parts = user_inp.replace(',', ' ').split()
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
        r = int(parts[0]) - 1
        c = int(parts[1]) - 1
        if 0 <= r < 3 and 0 <= c < 3:
            return 'move', r, c

    return 'invalid', -1, -1


def main():
    board = TicTacToeBoard()
    scores = {'X': 0, 'O': 0, 'Draws': 0}

    while True:
        clear_screen()
        print_header()
        print("Select Mode:")
        print("1. Two Players (Player X vs Player O)")
        print("2. Single Player (Human X vs Smart AI O - Minimax)")
        print("3. Exit")
        choice = input("\nEnter choice (1-3): ").strip()

        if choice == '3':
            print("\nThank you for playing Tic-Tac-Toe!")
            break
        elif choice not in ['1', '2']:
            input("Invalid selection! Press Enter to continue...")
            continue

        ai_mode = (choice == '2')
        board.reset()

        while True:
            clear_screen()
            print_header()
            print(f"Mode: {'Human vs Minimax AI' if ai_mode else '2-Player Local'}")
            print(f"Scoreboard: X Wins: {scores['X']} | O Wins: {scores['O']} | Draws: {scores['Draws']}")
            display_board(board)

            winner, win_cells = board.check_winner()
            if winner:
                print(f"🎉 Congratulations! Player {winner} WINS the match! Winning Line: {win_cells}")
                scores[winner] += 1
                break
            elif board.is_draw():
                print("🤝 The game is a DRAW! All cells filled.")
                scores['Draws'] += 1
                break

            curr_player = board.current_player
            print(f"Current Turn: Player {curr_player}")

            if ai_mode and curr_player == 'O':
                print("AI is calculating optimal move using Minimax (DSA Recursion/Backtracking)...")
                ai_move = get_best_move(board, 'O')
                if ai_move:
                    board.make_move(ai_move[0], ai_move[1])
                continue

            print("Enter cell number (1-9) or 'r c' (e.g. 1 1) or 'u' to Undo move:")
            user_inp = input("Your move: ")
            action, r, c = parse_input(user_inp)

            if action == 'undo':
                if ai_mode:
                    # Undo both AI move and Player move
                    u1 = board.undo_move()
                    u2 = board.undo_move()
                    if not u1 and not u2:
                        input("No moves to undo! Press Enter...")
                else:
                    u = board.undo_move()
                    if not u:
                        input("No moves to undo! Press Enter...")
                continue
            elif action == 'move':
                if not board.make_move(r, c):
                    input("Cell already occupied or out of bounds! Press Enter to re-try...")
                continue
            else:
                input("Invalid input format! Use 1-9 or 'row col'. Press Enter...")
                continue

        print("\nOptions:")
        print("1. Play Another Round")
        print("2. Return to Main Menu")
        replay = input("Enter choice (1/2): ").strip()
        if replay != '1':
            continue


if __name__ == "__main__":
    main()
