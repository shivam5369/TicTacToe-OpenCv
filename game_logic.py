# game_logic.py

def check_win(board, player):
    # Check rows
    for r in range(3):
        if all([board[r][c] == player for c in range(3)]):
            return True
    # Check columns
    for c in range(3):
        if all([board[r][c] == player for r in range(3)]):
            return True
    # Check diagonals
    if all([board[i][i] == player for i in range(3)]):
        return True
    if all([board[i][2 - i] == player for i in range(3)]):
        return True
    return False

def check_draw(board):
    if not any(' ' in row for row in board):
        return not check_win(board, 'X') and not check_win(board, 'O')
    return False