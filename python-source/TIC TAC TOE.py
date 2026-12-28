def print_board(board):
    """Prints the current state of the game board."""
    print("\n")
    print(f" {board[0]} | {board[1]} | {board[2]} ")
    print("---|---|---")
    print(f" {board[3]} | {board[4]} | {board[5]} ")
    print("---|---|---")
    print(f" {board[6]} | {board[7]} | {board[8]} ")
    print("\n")

def check_winner(board, player):
    """Checks if the given player has won the game."""
    # Define all 8 possible winning combinations (rows, columns, diagonals)
    win_conditions = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Horizontal rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Vertical columns
        [0, 4, 8], [2, 4, 6]              # Diagonals
    ]
    
    for condition in win_conditions:
        if board[condition[0]] == board[condition[1]] == board[condition[2]] == player:
            return True
    return False

def check_draw(board):
    """Checks if the board is full and the game is a draw."""
    # If there are no numbers left on the board, it's full
    return all(space in ['X', 'O'] for space in board)

def play_game():
    """Main function to run the Tic-Tac-Toe game."""
    # Initialize the board with positions numbered 1 through 9
    board = [str(i) for i in range(1, 10)]
    current_player = 'X'
    
    print("Welcome to Python Tic-Tac-Toe!")
    print("Players will take turns entering a number from 1 to 9 to place their mark.")
    
    while True:
        print_board(board)
        
        # Get and validate player input
        try:
            choice = int(input(f"Player {current_player}, choose a position (1-9): "))
            
            # Adjust index for 0-based Python indexing
            position = choice - 1
            
            if position < 0 or position > 8:
                print("Invalid input! Please enter a number between 1 and 9.")
                continue
                
            if board[position] in ['X', 'O']:
                print("That spot is already taken! Try another one.")
                continue
                
        except ValueError:
            print("Invalid input! Please enter a valid number.")
            continue
            
        # Place the player's mark on the board
        board[position] = current_player
        
        # Check for a win
        if check_winner(board, current_player):
            print_board(board)
            print(f"Congratulations! Player {current_player} wins! 🎉")
            break
            
        # Check for a tie
        if check_draw(board):
            print_board(board)
            print("It's a draw! Well played. 🤝")
            break
            
        # Switch players ('X' -> 'O' or 'O' -> 'X')
        current_player = 'O' if current_player == 'X' else 'X'

if __name__ == '__main__':
    play_game()
