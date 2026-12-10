import cv2
import math
import random
import time
from collections import deque, Counter
from game import determine_winner
from interface import draw_interface

cam = cv2.VideoCapture(0)

cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cam.isOpened():
    print("Error: Camera not available")
    exit()

y_min, y_max = 100, 400
x_min, x_max = 300, 550

kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))

background = None

history_size = 10
confidence_threshold = 0.7

gesture_history = deque(maxlen=history_size)

game_state = "WAITING"
debug_mode = False
remaining = 0.0
countdown_start = 0.0
countdown_duration = 3.0
player_move = None
computer_move = None
round_result = None
player_score = 0
computer_score = 0
draw_score = 0

while True:
    ret, frame = cam.read()

    if not ret:
        print("Error: Failed to capture image")
        break

    frame = cv2.flip(frame, 1)
    roi = frame[y_min:y_max, x_min:x_max].copy()

    cv2.rectangle(frame, (x_min, y_min),
                  (x_max, y_max), (0, 255, 0), 2)

    stable_gesture = "WAITING"
    confidence = 0.0

    if background is not None:

        diff = cv2.absdiff(background, roi)
        gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        _, thresh = cv2.threshold(blur, 30, 255, cv2.THRESH_BINARY)

        opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        closing = cv2.morphologyEx(opening, cv2.MORPH_CLOSE, kernel)

        result = roi.copy()

        gesture = "NO HAND"

        contours, _ = cv2.findContours(closing, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if len(contours) > 0:
            contour = max(contours, key=cv2.contourArea)

            if cv2.contourArea(contour) > 2000:
                cv2.drawContours(result, [contour], -1, (0, 255, 0), 2)
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(result, (x, y), (x+w, y+h), (0, 255, 255), 2)
                hull = cv2.convexHull(contour)
                cv2.drawContours(result, [hull], -1, (255, 0, 0), 2)

                hull_indices = cv2.convexHull(contour, returnPoints=False)

                defect_count = 0

                if len(hull_indices) > 3:
                    defects = cv2.convexityDefects(contour, hull_indices)

                    if defects is not None:
                        defects = defects.reshape(-1, 4)

                        for i in range(defects.shape[0]):
                            s, e, f, d = defects[i]

                            start = tuple(contour[s][0])
                            end = tuple(contour[e][0])
                            far = tuple(contour[f][0])

                            a = math.dist(start, end)
                            b = math.dist(start, far)
                            c = math.dist(end, far)

                            if b == 0 or c == 0:
                                continue

                            cos_angle = (b**2 + c**2 - a**2) / (2*b*c)
                            cos_angle = max(-1, min(1, cos_angle))

                            angle = math.degrees(math.acos(cos_angle))
                            depth = d / 256.0

                            if angle < 90 and depth > 15:
                                defect_count += 1

                                cv2.circle(result, far, 4, (0, 0, 255), -1)
                                cv2.line(result, start, far, (0, 255, 255), 1)
                                cv2.line(result, end, far, (0, 255, 255), 1)

                if defect_count == 0:
                    gesture = "ROCK"

                elif defect_count == 1:
                    gesture = "SCISSORS"

                elif defect_count in (3, 4):
                    gesture = "PAPER"

                else:
                    gesture = "UNKNOWN"



                cv2.putText(result, f"Defects: {defect_count}",(10, 25), cv2.FONT_HERSHEY_SIMPLEX,0.6, (0, 255, 0), 2)

        stable_gesture = "WAITING"
        confidence = 0.0

        if gesture == "NO HAND":
            gesture_history.clear()
            stable_gesture = "NO HAND"

        else:
            gesture_history.append(gesture)

            if len(gesture_history) == history_size:

                most_common = Counter(gesture_history).most_common(1)

                detected_gesture, count = most_common[0]

                confidence = count / history_size

                if confidence >= confidence_threshold:
                    stable_gesture = detected_gesture

                else:
                    stable_gesture = "UNKNOWN"

        if game_state == "COUNTDOWN":
            elapsed = time.monotonic() - countdown_start
            remaining = countdown_duration - elapsed

            if remaining <= 0:
                player_move = stable_gesture
                round_result = determine_winner(player_move, computer_move)

                if round_result == "WIN":
                    player_score += 1
                elif round_result == "LOSE":
                    computer_score += 1
                elif round_result == "DRAW":
                    draw_score += 1

                game_state = "RESULT"

        hand = cv2.bitwise_and(roi, roi, mask=closing)

        if debug_mode:
            cv2.imshow("Background", background)
            cv2.imshow("Gray Difference", gray)
            cv2.imshow("Blur", blur)
            cv2.imshow("Threshold", thresh)
            cv2.imshow("Opening", opening)
            cv2.imshow("Closing", closing)
            cv2.imshow("Isolated Hand", hand)
            cv2.imshow("Hand Contour", result)

    if debug_mode:
        cv2.imshow("ROI", roi)

    ui = draw_interface(
        frame,
        stable_gesture,
        confidence,
        game_state,
        remaining,
        player_score,
        computer_score,
        draw_score,
        player_move,
        computer_move,
        round_result,
        background is not None,
    )
    cv2.imshow("Rock Paper Scissors", ui)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('b'):
        background = roi.copy()
        print("Background captured")

    if key == ord('d'):
        debug_mode = not debug_mode
        if not debug_mode:
            cv2.destroyAllWindows()

    if key == ord('r'):
        player_score = 0
        computer_score = 0
        draw_score = 0
        player_move = None
        computer_move = None
        round_result = ""
        remaining = 0.0
        countdown_start = 0.0
        game_state = "WAITING"
        gesture_history.clear()

    if key == ord('q'):
        break

    if key == ord(' ') and background is not None and game_state != "COUNTDOWN":
        gesture_history.clear()
        computer_move = random.choice(("ROCK", "PAPER", "SCISSORS"))
        countdown_start = time.monotonic()
        game_state = "COUNTDOWN"

cam.release()
cv2.destroyAllWindows()
