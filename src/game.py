import random

GESTURES = ["ROCK", "PAPER", "SCISSORS"]


def computer_choice():
    return random.choice(GESTURES)


def determine_winner(player, computer):

    if player not in GESTURES or computer not in GESTURES:
        return "INVALID"

    if player == computer:
        return "DRAW"

    if (
        (player == "ROCK" and computer == "SCISSORS")
        or (player == "PAPER" and computer == "ROCK")
        or (player == "SCISSORS" and computer == "PAPER")
    ):
        return "WIN"

    return "LOSE"

class Game:
    """Round state; update can award points only once per countdown."""
    def __init__(self, duration=3.0):
        self.duration = duration
        self.reset()

    def reset(self):
        self.player_score = self.computer_score = self.draw_score = 0
        self.cancel()

    def cancel(self):
        self.state = "WAITING"
        self.remaining = 0.0
        self.started = 0.0
        self.player_move = self.computer_move = None
        self.result = ""

    def start(self, now):
        if self.state == "COUNTDOWN":
            return
        self.player_move = None
        self.result = ""
        self.computer_move = computer_choice()
        self.started = now
        self.remaining = self.duration
        self.state = "COUNTDOWN"

    def update(self, now, gesture):
        if self.state != "COUNTDOWN":
            return
        self.remaining = max(0.0, self.duration - (now - self.started))
        if self.remaining > 0:
            return
        self.player_move = gesture
        self.result = determine_winner(gesture, self.computer_move)
        if self.result == "WIN":
            self.player_score += 1
        elif self.result == "LOSE":
            self.computer_score += 1
        elif self.result == "DRAW":
            self.draw_score += 1
        self.state = "RESULT"
