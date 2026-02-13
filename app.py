# app.py

from flask import Flask, render_template, Response, request
import cv2
from game_logic import check_win, check_draw
from ai_opponent import find_best_move
from computer_vision import process_frame_for_move

app = Flask(__name__)

class Game:
    """A class to manage the state and logic of the Tic-Tac-Toe game."""
    def __init__(self):
        self.reset()

    def reset(self):
        """Resets the game to its initial state."""
        self.board = [[' ', ' ', ' '], [' ', ' ', ' '], [' ', ' ', ' ']]
        self.current_player = 'X'
        self.mode = 'pvp'
        self.game_over = False
        self.winner = None
        self.status = "Select a mode to begin!"
        print("Game state has been reset.")

    def set_mode(self, mode):
        """Sets the game mode and resets the board."""
        if mode in ['pvp', 'pva']:
            self.mode = mode
            self.reset()
            self.status = f"Mode set to {self.mode.upper()}. Player X's turn."

    def handle_human_move(self, move):
        """Processes a move made by a human player."""
        if self.game_over:
            return

        r, c = move
        if self.board[r][c] == ' ':
            self.board[r][c] = self.current_player
            self.status = f"Player {self.current_player} moved to ({r},{c})."
            
            if self.check_game_over():
                return

            # Switch player
            self.current_player = 'O' if self.current_player == 'X' else 'X'

    def handle_ai_move(self):
        """Processes a move made by the AI."""
        if self.game_over or self.mode != 'pva' or self.current_player != 'O':
            return
            
        ai_r, ai_c = find_best_move(self.board, 'O')
        if (ai_r, ai_c) is not None and self.board[ai_r][ai_c] == ' ':
            self.board[ai_r][ai_c] = 'O'
            self.status = f"AI moved to ({ai_r},{ai_c})."
            
            if self.check_game_over():
                return
                
            # Switch back to human player
            self.current_player = 'X'

    def check_game_over(self):
        """Checks if the game has ended and updates the state."""
        if check_win(self.board, self.current_player):
            self.game_over = True
            self.winner = self.current_player
            self.status = f"Player {self.winner} WINS!"
            return True
        elif check_draw(self.board):
            self.game_over = True
            self.winner = 'draw'
            self.status = "It's a DRAW!"
            return True
        return False

# Create a single instance of our Game
game = Game()

def generate_frames():
    """Generates frames for video streaming."""
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not camera.isOpened():
        print("Error: Could not start camera.")
        return

    while True:
        success, frame = camera.read()
        if not success:
            break
        
        frame = cv2.flip(frame, 1)
        
        # Get a move from the computer vision module
        move, processed_frame = process_frame_for_move(frame, game.board)

        if move:
            game.handle_human_move(move)
            game.handle_ai_move()
        
        # Display status on the frame
        cv2.putText(processed_frame, game.status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(processed_frame, f"Mode: {game.mode.upper()}", (processed_frame.shape[1] - 150, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        ret, buffer = cv2.imencode('.jpg', processed_frame)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/reset_game', methods=['POST'])
def reset_game_route():
    game.reset()
    return "OK"

@app.route('/set_mode', methods=['POST'])
def set_mode_route():
    mode = request.form.get('mode')
    game.set_mode(mode)
    return "OK"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')