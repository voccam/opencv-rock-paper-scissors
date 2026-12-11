import unittest
from unittest.mock import patch

import cv2
import numpy as np

from src.game import Game
from src.gestures import GestureProfiles, GestureStabilizer
from src.vision import HandDetector, analyze_mask


def silhouette(kind, scale=1):
    mask = np.zeros((320, 260), np.uint8)
    cv2.ellipse(mask, (130, 170), (45, 50), 0, 0, 360, 255, -1)
    cv2.rectangle(mask, (108, 170), (152, 319), 255, -1)
    if kind == 'SCISSORS':
        cv2.rectangle(mask, (96, 60), (116, 165), 255, -1)
        cv2.rectangle(mask, (143, 65), (163, 165), 255, -1)
    elif kind == 'PAPER':
        for x, top in ((90, 90), (114, 55), (138, 50), (162, 80)):
            cv2.rectangle(mask, (x, top), (x + 14, 170), 255, -1)
    if scale != 1:
        mask = cv2.resize(mask, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    return mask


class TestVision(unittest.TestCase):
    def test_fist_with_forearm(self):
        for scale in (0.7, 1, 1.5):
            result = analyze_mask(silhouette('ROCK', scale))
            self.assertEqual(result.gesture, 'ROCK')
            self.assertFalse(result.mask[-1].any())

    def test_scissors_remain_scissors(self):
        for scale in (0.7, 1, 1.5):
            self.assertEqual(analyze_mask(silhouette('SCISSORS', scale)).gesture, 'SCISSORS')

    def test_paper(self):
        self.assertEqual(analyze_mask(silhouette('PAPER')).gesture, 'PAPER')

    def test_empty_and_full_masks(self):
        self.assertEqual(analyze_mask(np.zeros((320, 260), np.uint8)).gesture, 'NO HAND')
        self.assertEqual(analyze_mask(np.full((320, 260), 255, np.uint8)).gesture, 'UNKNOWN')

    def test_background_exposure_and_foreground(self):
        detector = HandDetector()
        base = np.full((320, 260, 3), 80, np.uint8)
        detector.calibrate(0)
        for now in np.linspace(0, 1.1, 12):
            detector.process(base, now)
        self.assertIsNotNone(detector.background)
        self.assertEqual(detector.process(base + 15, 2).gesture, 'NO HAND')
        frame = base.copy()
        frame[silhouette('ROCK') > 0] = (170, 140, 120)
        self.assertEqual(detector.process(frame, 3).gesture, 'ROCK')

    def test_profiles_from_silhouettes(self):
        profiles = GestureProfiles()
        for label in ('ROCK', 'PAPER', 'SCISSORS'):
            features = analyze_mask(silhouette(label)).features
            profiles.start(label, 0)
            for now in np.linspace(1.1, 4, 25):
                profiles.collect(features, now)
        self.assertTrue(profiles.ready)
        for label in ('ROCK', 'PAPER', 'SCISSORS'):
            features = analyze_mask(silhouette(label, 0.8)).features
            self.assertEqual(profiles.predict(features, 'UNKNOWN'), label)

    def test_identical_profiles_are_rejected(self):
        profiles = GestureProfiles()
        profiles.profiles = {label: np.zeros(5) for label in ('ROCK', 'PAPER', 'SCISSORS')}
        self.assertEqual(profiles.predict(np.zeros(5), 'ROCK'), 'UNKNOWN')


class TestRoundAndStability(unittest.TestCase):
    def test_no_stale_gesture_on_loss_or_change(self):
        stable = GestureStabilizer()
        self.assertEqual(stable.update('ROCK', 0)[0], 'WAITING')
        self.assertEqual(stable.update('ROCK', 0.4)[0], 'ROCK')
        self.assertEqual(stable.update('SCISSORS', 0.5)[0], 'WAITING')
        self.assertEqual(stable.update('NO HAND', 0.6)[0], 'NO HAND')
        self.assertEqual(stable.update('ROCK', 0.7)[0], 'WAITING')

    def test_round_scores_only_once_and_reset_cancels(self):
        game = Game()
        with patch('src.game.computer_choice', return_value='SCISSORS'):
            game.start(0)
        game.update(2.9, 'ROCK')
        self.assertEqual(game.player_score, 0)
        game.update(3, 'ROCK')
        game.update(4, 'ROCK')
        self.assertEqual(game.player_score, 1)
        game.start(5)
        game.reset()
        game.update(10, 'ROCK')
        self.assertEqual(game.player_score, 0)
        self.assertEqual(game.state, 'WAITING')

    def test_invalid_round_does_not_score(self):
        game = Game()
        game.start(0)
        game.update(3, 'WAITING')
        self.assertEqual(game.result, 'INVALID')
        self.assertEqual(game.player_score + game.computer_score + game.draw_score, 0)


class TestApplication(unittest.TestCase):
    def test_camera_loop_keys_and_cleanup(self):
        from src.main import main
        from unittest.mock import MagicMock
        camera = MagicMock()
        camera.isOpened.return_value = True
        camera.read.return_value = (True, np.full((480, 640, 3), 80, np.uint8))
        keys = [ord('b')] + [-1] * 15 + [ord('d'), ord('d'), ord(' '), ord('r'), ord('q')]
        clock = iter(np.arange(len(keys)) * 0.1)
        with patch('src.main.cv2.VideoCapture', return_value=camera), \
             patch('src.main.cv2.namedWindow'), patch('src.main.cv2.resizeWindow'), \
             patch('src.main.cv2.imshow') as show, \
             patch('src.main.cv2.waitKey', side_effect=keys), \
             patch('src.main.cv2.getWindowProperty', return_value=1), \
             patch('src.main.cv2.destroyWindow') as destroy, \
             patch('src.main.cv2.destroyAllWindows') as close, \
             patch('src.main.time.monotonic', side_effect=lambda: next(clock)):
            main()
        camera.release.assert_called_once()
        close.assert_called_once()
        self.assertEqual(destroy.call_count, 3)
        self.assertTrue(any(call.args[0] == 'Hand Mask' for call in show.call_args_list))

    def test_camera_failure_releases_resources(self):
        from src.main import main
        from unittest.mock import MagicMock
        camera = MagicMock()
        camera.isOpened.return_value = False
        with patch('src.main.cv2.VideoCapture', return_value=camera), \
             patch('src.main.cv2.destroyAllWindows'):
            with self.assertRaises(RuntimeError):
                main()
        camera.release.assert_called_once()
