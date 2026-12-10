import math

import cv2
import numpy as np


def draw_interface(frame, stable_gesture, confidence, game_state, remaining,
                   player_score, computer_score, draw_score, player_move,
                   computer_move, round_result, background_ready):
    """Compose the camera view and game information without modifying frame."""
    height, width = frame.shape[:2]
    header = 70
    panel_width = 360
    ui = np.full((max(height, 480) + header + 60, width + panel_width, 3),
                 (28, 25, 23), dtype=np.uint8)
    ui[header:header + height, :width] = frame

    def text(label, x, y, scale=0.6, color=(235, 235, 235)):
        cv2.putText(ui, label, (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, color, 1, cv2.LINE_AA)

    text("ROCK PAPER SCISSORS", 20, 45, 0.9)
    x = width + 20
    text("SCORES", x, 105, 0.8)
    text(f"You: {player_score}", x, 145)
    text(f"Computer: {computer_score}", x, 180)
    text(f"Draws: {draw_score}", x, 215)
    text(f"Gesture: {stable_gesture}", x, 275)
    text(f"Confidence: {confidence:.0%}", x, 310)

    if not background_ready:
        text("Remove your hand, then", x, 370)
        text("press B to capture the", x, 400)
        text("background.", x, 430)
    elif game_state == "COUNTDOWN":
        text(f"Play in: {max(0, math.ceil(remaining))}", x, 390, 0.9,
             (0, 220, 255))
    elif game_state == "RESULT":
        text(f"Result: {round_result}", x, 370, 0.7)
        text(f"You: {player_move}", x, 405)
        text(f"Computer: {computer_move}", x, 440)
        text("SPACE to play again", x, 485)
    else:
        text("SPACE to start a round", x, 390)

    text("B: background | SPACE: play | R: reset | D: debug | Q: quit",
         20, ui.shape[0] - 22, 0.55)
    return ui
