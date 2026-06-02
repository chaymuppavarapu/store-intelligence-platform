import cv2

cap = cv2.VideoCapture("data/videos/CAM 5.mp4")

cap.set(cv2.CAP_PROP_POS_FRAMES, 100)

success, frame = cap.read()

if success:
    cv2.imwrite("frame100.jpg", frame)
    print("Saved frame100.jpg")

cap.release()