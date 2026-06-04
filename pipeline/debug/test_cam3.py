from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")

video_path = "data/videos/Store 2/Store 2/zone_events.mp4"

cap = cv2.VideoCapture(video_path)

frame_no = 0

while True:
    success, frame = cap.read()

    if not success:
        break

    frame_no += 1

    if frame_no != 100:
        continue

    results = model(frame)

    people = 0

    for result in results:
        for box in result.boxes:
            cls = int(box.cls[0])

            if cls == 0:
                people += 1

    print(f"People detected in frame 100: {people}")

    break

cap.release()