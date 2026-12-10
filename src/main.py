import cv2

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

while True:
    ret, frame = cam.read()

    if not ret:
        print("Error: Failed to capture image")
        break

    frame = cv2.flip(frame, 1)
    roi = frame[y_min:y_max, x_min:x_max].copy()

    cv2.rectangle(frame, (x_min, y_min),
                  (x_max, y_max), (0, 255, 0), 2)

    if background is not None:

        diff = cv2.absdiff(background, roi)
        gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        _, thresh = cv2.threshold(blur, 30, 255, cv2.THRESH_BINARY)

        opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        closing = cv2.morphologyEx(opening, cv2.MORPH_CLOSE, kernel)

        result = roi.copy()

        contours, _ = cv2.findContours(closing, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if len(contours) > 0:
            contour = max(contours, key=cv2.contourArea)

            if cv2.contourArea(contour) > 2000:
                cv2.drawContours(result, [contour], -1, (0, 255, 0), 2)
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(result, (x, y), (x+w, y+h), (0, 255, 255), 2)

        cv2.imshow("Hand Contour", result)

        hand = cv2.bitwise_and(roi, roi, mask=closing)

        cv2.imshow("Background", background)
        cv2.imshow("Gray Difference", gray)
        cv2.imshow("Blur", blur)
        cv2.imshow("Threshold", thresh)
        cv2.imshow("Opening", opening)
        cv2.imshow("Closing", closing)
        cv2.imshow("Isolated Hand", hand)

    cv2.imshow("ROI", roi)
    cv2.imshow("Frame", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('b'):
        background = roi.copy()
        print("Background captured")

    if key == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()