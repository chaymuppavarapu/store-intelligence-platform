from ultralytics import YOLO
import supervision as sv
import cv2

VIDEO_PATH = "data/videos/Store 2/Store 2/movement_cam3.mp4"

model = YOLO("yolov8n.pt")
tracker = sv.ByteTrack()

cap = cv2.VideoCapture(VIDEO_PATH)

track_history = {}

frame_no = 0

print("Movement tracking started...\n")

while True:

    success, frame = cap.read()

    if not success:
        break

    frame_no += 1

    results = model(frame, verbose=False)[0]

    detections = sv.Detections.from_ultralytics(results)

    detections = detections[detections.class_id == 0]

    detections = tracker.update_with_detections(
        detections
    )

    if detections.tracker_id is None:
        continue

    for i in range(len(detections)):

        track_id = int(detections.tracker_id[i])

        x1, y1, x2, y2 = detections.xyxy[i]

        cx = int((x1 + x2) / 2)
        cy = int((y1 + y2) / 2)

        if track_id not in track_history:
            track_history[track_id] = (cx, cy)
            continue

        prev_x, prev_y = track_history[track_id]

        dx = cx - prev_x
        dy = cy - prev_y

        if abs(dx) > 10 or abs(dy) > 10:

            print(
                f"Track {track_id}: "
                f"dx={dx}, dy={dy}"
            )

        track_history[track_id] = (cx, cy)

cap.release()

print("\nDone.")