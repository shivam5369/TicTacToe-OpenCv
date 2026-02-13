# computer_vision.py

import cv2
import mediapipe as mp
import time

# --- MediaPipe Initialization ---
mp_hands = mp.solutions.hands
hands = mp.solutions.hands.Hands(
    model_complexity=0,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
mp_drawing = mp.solutions.drawing_utils

# --- Virtual Board & State Configuration ---
cell_boundaries = []
last_move_time = 0
MOVE_DEBOUNCE_DELAY = 1.5

def define_virtual_grid(frame_width, frame_height):
    global cell_boundaries
    if cell_boundaries:
        return

    grid_size = min(frame_width, frame_height) * 0.8
    offset_x = (frame_width - grid_size) / 2
    offset_y = (frame_height - grid_size) / 2
    
    cell_size = grid_size / 3
    for r in range(3):
        for c in range(3):
            x_min = int(offset_x + c * cell_size)
            y_min = int(offset_y + r * cell_size)
            x_max = int(offset_x + (c + 1) * cell_size)
            y_max = int(offset_y + (r + 1) * cell_size)
            cell_boundaries.append((x_min, y_min, x_max, y_max))
    print("Virtual grid defined.")

def draw_virtual_board(frame, game_board):
    if not cell_boundaries:
        return

    for i, (x_min, y_min, x_max, y_max) in enumerate(cell_boundaries):
        cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)
        r, c = divmod(i, 3)
        symbol = game_board[r][c]
        if symbol != ' ':
            center_x = int((x_min + x_max) / 2)
            center_y = int((y_min + y_max) / 2)
            cv2.putText(frame, symbol, (center_x - 20, center_y + 20), 
                        cv2.FONT_HERSHEY_TRIPLEX, 2, (0, 0, 0), 3) # Black text

def process_frame_for_move(frame, game_board):
    global last_move_time

    frame_height, frame_width, _ = frame.shape
    if not cell_boundaries:
        define_virtual_grid(frame_width, frame_height)

    draw_virtual_board(frame, game_board)

    detected_move = None
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            tip_x, tip_y = int(tip.x * frame_width), int(tip.y * frame_height)
            cv2.circle(frame, (tip_x, tip_y), 10, (0, 0, 255), -1)

            for i, (x_min, y_min, x_max, y_max) in enumerate(cell_boundaries):
                if x_min < tip_x < x_max and y_min < tip_y < y_max:
                    r, c = divmod(i, 3)
                    
                    if game_board[r][c] == ' ' and (time.time() - last_move_time > MOVE_DEBOUNCE_DELAY):
                        detected_move = (r, c)
                        last_move_time = time.time()
                        cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), (0, 255, 255), 4)
                        break
            if detected_move:
                break
                
    return detected_move, frame