from ultralytics import YOLO
import supervision as sv
import cv2
from emit import emit_event

VIDEO_PATH = "data/videos/CAM 3.mp4"
ENTRY_LINE_Y = 520

model = YOLO("yolov8n.pt")
tracker = sv.ByteTrack()

cap = cv2.VideoCapture(VIDEO_PATH)

track_positions = {}

last_event_by_visitor = {}

entry_count = 0
exit_count = 0

print("Processing video...\n")

while True:

    success, frame = cap.read()

    if not success:
        break

    results = model(frame, verbose=False)[0]

    detections = sv.Detections.from_ultralytics(results)

    detections = detections[detections.class_id == 0]

    detections = tracker.update_with_detections(
        detections
    )

    if detections.tracker_id is None:
        continue

    for i in range(len(detections)):

        track_id = int(
            detections.tracker_id[i]
        )

        x1, y1, x2, y2 = (
            detections.xyxy[i]
        )

        cy = int((y1 + y2) / 2)

        if track_id not in track_positions:
            track_positions[track_id] = cy
            continue

        previous_y = track_positions[
            track_id
        ]

        visitor_id = f"VIS_{track_id}"

        # ENTRY
        if (
            previous_y > ENTRY_LINE_Y
            and cy <= ENTRY_LINE_Y
        ):

            previous_event = (
                last_event_by_visitor.get(
                    visitor_id
                )
            )

            if previous_event == "EXIT":

                emit_event(
                    visitor_id,
                    "REENTRY"
                )

                entry_count += 1

                last_event_by_visitor[
                    visitor_id
                ] = "REENTRY"

            elif previous_event != "ENTRY":

                emit_event(
                    visitor_id,
                    "ENTRY"
                )

                entry_count += 1

                last_event_by_visitor[
                    visitor_id
                ] = "ENTRY"

        # EXIT
        if (
            previous_y < ENTRY_LINE_Y
            and cy >= ENTRY_LINE_Y
        ):

            previous_event = (
                last_event_by_visitor.get(
                    visitor_id
                )
            )

            if previous_event != "EXIT":

                emit_event(
                    visitor_id,
                    "EXIT"
                )

                exit_count += 1

                last_event_by_visitor[
                    visitor_id
                ] = "EXIT"

        track_positions[
            track_id
        ] = cy

cap.release()

print("\n===================")
print("SUMMARY")
print("===================")
print(f"Entries: {entry_count}")
print(f"Exits: {exit_count}")