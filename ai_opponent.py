# ai_opponent.py

from game_logic import check_win, check_draw

def find_best_move(board, ai_player='O'):
    human_player = 'X'
    best_score = -float('inf')
    best_move = None

    for r in range(3):
        for c in range(3):
            if board[r][c] == ' ':
                board[r][c] = ai_player
                score = minimax(board, 0, False, ai_player, human_player)
                board[r][c] = ' '
                if score > best_score:
                    best_score = score
                    best_move = (r, c)
    
    if best_move is None:
        for r in range(3):
            for c in range(3):
                if board[r][c] == ' ':
                    return r, c
                    
    return best_move

def minimax(board, depth, is_maximizing, ai_player, human_player):
    if check_win(board, ai_player):
        return 10 - depth
    if check_win(board, human_player):
        return depth - 10
    if check_draw(board):
        return 0

    if is_maximizing:
        best_score = -float('inf')
        for r in range(3):
            for c in range(3):
                if board[r][c] == ' ':
                    board[r][c] = ai_player
                    score = minimax(board, depth + 1, False, ai_player, human_player)
                    board[r][c] = ' '
                    best_score = max(score, best_score)
        return best_score
    else:
        best_score = float('inf')
        for r in range(3):
            for c in range(3):
                if board[r][c] == ' ':
                    board[r][c] = human_player
                    score = minimax(board, depth + 1, True, ai_player, human_player)
                    board[r][c] = ' '
                    best_score = min(score, best_score)
        return best_score