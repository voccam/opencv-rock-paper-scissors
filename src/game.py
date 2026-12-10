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