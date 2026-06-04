from ultralytics import YOLO
import supervision as sv
import cv2

VIDEO_PATH = "data/videos/Store 2/Store 2/zone_events.mp4"

model = YOLO("yolov8n.pt")

tracker = sv.ByteTrack()

cap = cv2.VideoCapture(VIDEO_PATH)

frame_no = 0

print("Tracking started...\n")

while True:

    success, frame = cap.read()

    if not success:
        break

    frame_no += 1

    results = model(frame, verbose=False)[0]

    detections = sv.Detections.from_ultralytics(results)

    # Keep only persons
    detections = detections[detections.class_id == 0]

    # Track persons
    detections = tracker.update_with_detections(
        detections
    )

    # Print every 30th frame
    if frame_no % 30 == 0:

        print(f"\nFrame {frame_no}")

        if detections.tracker_id is None:
            continue

        for i in range(len(detections)):

            track_id = detections.tracker_id[i]

            x1, y1, x2, y2 = detections.xyxy[i]

            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)

            print(
                f"Track {track_id} "
                f"Center=({cx},{cy})"
            )

cap.release()

print("\nTracking complete.")