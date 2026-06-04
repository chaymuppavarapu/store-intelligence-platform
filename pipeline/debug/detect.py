from ultralytics import YOLO
import cv2

VIDEO_PATH = "data/videos/Store 2/Store 2/zone_events.mp4"

print("Loading YOLO model...")
model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture(VIDEO_PATH)

frame_count = 0
person_count = 0

while True:
    success, frame = cap.read()

    if not success:
        break

    frame_count += 1

    # Process every 10th frame
    if frame_count % 10 != 0:
        continue

    results = model(frame, verbose=False)

    for result in results:
        for box in result.boxes:
            cls = int(box.cls[0])

            # person class = 0
            if cls == 0:
                person_count += 1

print(f"\nFrames processed: {frame_count}")
print(f"Person detections: {person_count}")

cap.release()