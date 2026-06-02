from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture("data/videos/CAM 3.mp4")

frame_no = 0
total_people = 0

while True:
    success, frame = cap.read()

    if not success:
        break

    frame_no += 1

    # process every 30th frame
    if frame_no % 30 != 0:
        continue

    results = model(frame, verbose=False)

    people = 0

    for result in results:
        for box in result.boxes:
            cls = int(box.cls[0])

            if cls == 0:
                people += 1

    total_people += people

    print(f"Frame {frame_no}: {people} people")

print("\nTotal detections:", total_people)

cap.release()