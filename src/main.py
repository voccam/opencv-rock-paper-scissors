import cv2

cam = cv2.VideoCapture(0)

cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cam.isOpened():
    print("Error: Camera not available")
    exit()

y_min, y_max = 100, 400
x_min, x_max = 300, 550

while True:
    ret, frame = cam.read()
    if not ret:
        print("Error: Failed to capture image")
        break

    frame = cv2.flip(frame, 1)  
    roi = frame[y_min:y_max, x_min:x_max] 
    cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)  

    cv2.imshow("Camera Feed", frame)
    cv2.imshow("Region of Interest", roi)
    print("Region of Interest shape:", roi.shape)  # Print the shape of the ROI

    if cv2.waitKey(1) == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()