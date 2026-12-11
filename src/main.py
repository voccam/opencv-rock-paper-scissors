"""Run with python src/main.py or python -m src.main."""
import argparse
import time

import cv2

try:
    from .game import Game
    from .gestures import GestureProfiles, GestureStabilizer
    from .interface import draw_interface
    from .vision import HandDetector
except ImportError:
    from game import Game
    from gestures import GestureProfiles, GestureStabilizer
    from interface import draw_interface
    from vision import HandDetector


DEBUG_WINDOWS = ("ROI", "Hand Mask", "Hand Contour")


def main(camera_index=0):
    cam = cv2.VideoCapture(camera_index)
    debug = False
    detector = HandDetector()
    profiles = GestureProfiles()
    stabilizer = GestureStabilizer()
    game = Game()
    try:
        if not cam.isOpened():
            raise RuntimeError("Camera indisponible : verifiez les permissions ou --camera.")
        cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cv2.namedWindow("Rock Paper Scissors", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Rock Paper Scissors", 1120, 800)
        while True:
            ok, frame = cam.read()
            if not ok:
                raise RuntimeError("La camera ne fournit plus d'image.")
            now = time.monotonic()
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            # Relative coordinates also work when the camera ignores 640x480.
            x1, x2 = round(w * 0.46), round(w * 0.94)
            y1, y2 = round(h * 0.12), round(h * 0.92)
            roi = frame[y1:y2, x1:x2].copy()
            observation = detector.process(roi, now)
            profiles.collect(observation.features, now)
            raw = profiles.predict(observation.features, observation.gesture)
            stable, confidence = stabilizer.update(raw, now)
            ready = detector.background is not None and detector.samples is None
            if not ready:
                game.cancel()
            game.update(now, stable)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (100, 230, 160), 2)
            message = observation.message
            if profiles.target:
                names = {"ROCK": "PIERRE", "PAPER": "FEUILLE", "SCISSORS": "CISEAUX"}
                message = f"Gardez {names[profiles.target]} : {len(profiles.samples)}/20"
            elif ready:
                message = ("Gestes personnalises actifs" if profiles.ready else
                           f"Apprendre : 1 pierre / 2 feuille / 3 ciseaux ({len(profiles.profiles)}/3)")
                if observation.features is None:
                    message = observation.message
            ui = draw_interface(frame, stable, confidence, game.state, game.remaining,
                                game.player_score, game.computer_score, game.draw_score,
                                game.player_move, game.computer_move, game.result, ready,
                                status_message=message)
            cv2.imshow("Rock Paper Scissors", ui)
            if debug:
                cv2.imshow("ROI", roi)
                cv2.imshow("Hand Mask", observation.mask)
                cv2.imshow("Hand Contour", observation.preview)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord('q'), 27) or cv2.getWindowProperty("Rock Paper Scissors", cv2.WND_PROP_VISIBLE) < 1:
                break
            if key == ord('b'):
                detector.calibrate(now)
                stabilizer.reset()
                profiles = GestureProfiles()
                game.cancel()
            elif key == ord('d'):
                debug = not debug
                if not debug:
                    for name in DEBUG_WINDOWS:
                        cv2.destroyWindow(name)
            elif key == ord('r'):
                game.reset()
                stabilizer.reset()
            elif key in (ord('1'), ord('2'), ord('3')) and ready:
                game.cancel()
                stabilizer.reset()
                profiles.start({ord('1'): "ROCK", ord('2'): "PAPER", ord('3'): "SCISSORS"}[key], now)
            elif key == ord(' ') and ready and profiles.target is None:
                game.start(now)
                stabilizer.reset()
    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Jeu pierre-feuille-ciseaux avec OpenCV")
    parser.add_argument("--camera", type=int, default=0, help="Index de la webcam")
    args = parser.parse_args()
    try:
        main(args.camera)
    except (RuntimeError, cv2.error) as error:
        parser.exit(1, f"Erreur : {error}\n")
