import unittest

from src.game import computer_choice, determine_winner


class TestGame(unittest.TestCase):

    def test_rock_wins(self):
        self.assertEqual(
            determine_winner("ROCK", "SCISSORS"), "WIN"
        )

    def test_paper_wins(self):
        self.assertEqual(
            determine_winner("PAPER", "ROCK"), "WIN"
        )

    def test_scissors_wins(self):
        self.assertEqual(
            determine_winner("SCISSORS", "PAPER"), "WIN"
        )

    def test_losses(self):
        self.assertEqual(
            determine_winner("ROCK", "PAPER"), "LOSE"
        )
        self.assertEqual(
            determine_winner("PAPER", "SCISSORS"), "LOSE"
        )
        self.assertEqual(
            determine_winner("SCISSORS", "ROCK"), "LOSE"
        )

    def test_draws(self):
        for gesture in ["ROCK", "PAPER", "SCISSORS"]:
            self.assertEqual(
                determine_winner(gesture, gesture), "DRAW"
            )

    def test_invalid_gestures(self):
        for gesture in ["NO HAND", "UNKNOWN", "WAITING", None]:
            self.assertEqual(
                determine_winner(gesture, "ROCK"), "INVALID"
            )

    def test_computer_choice(self):
        for _ in range(100):
            self.assertIn(
                computer_choice(),
                ["ROCK", "PAPER", "SCISSORS"]
            )


if __name__ == "__main__":
    unittest.main()