def determine_winner(player_move, computer_move):
    winning_moves = {"ROCK": "SCISSORS", "PAPER": "ROCK", "SCISSORS": "PAPER"}

    if player_move not in winning_moves or computer_move not in winning_moves:
        return "INVALID"
    if player_move == computer_move:
        return "DRAW"
    if winning_moves[player_move] == computer_move:
        return "WIN"
    return "LOSE"
