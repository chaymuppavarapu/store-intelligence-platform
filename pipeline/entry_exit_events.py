from ultralytics import YOLO
import supervision as sv
import cv2

from emit import emit_event

VIDEO_PATH = r"data\videos\Store 2\Store 2\entry 1.mp4"

STORE_ID = "STORE_BRIGADE_001"
CAMERA_ID = "ENTRY_CAM_01"

ENTRY_LINE_Y = 520

# Faster model
model = YOLO("yolov8s.pt")

tracker = sv.ByteTrack()

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Failed to open video")
    exit()

track_positions = {}

last_event_by_visitor = {}

entry_count = 0
exit_count = 0

frame_count = 0

print("Processing entry/exit events...\n")

while True:

    success, frame = cap.read()

    if not success:
        break

    frame_count += 1

    # Process every 5th frame
    if frame_count % 5 != 0:
        continue

    if frame_count % 100 == 0:
        print(
            f"Processed {frame_count} frames"
        )

    results = model(
        frame,
        imgsz=960,
        conf=0.10,
        verbose=False
    )[0]

    detections = sv.Detections.from_ultralytics(
        results
    )

    detections = detections[
        detections.class_id == 0
    ]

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

        confidence = float(
            detections.confidence[i]
        )

        cy = int((y1 + y2) / 2)

        visitor_id = f"VIS_{track_id}"

        if track_id not in track_positions:

            track_positions[
                track_id
            ] = cy

            continue

        previous_y = track_positions[
            track_id
        ]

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
                    visitor_id=visitor_id,
                    event_type="REENTRY",
                    camera_id=CAMERA_ID,
                    store_id=STORE_ID,
                    confidence=confidence
                )

                entry_count += 1

                last_event_by_visitor[
                    visitor_id
                ] = "REENTRY"

            elif previous_event != "ENTRY":

                emit_event(
                    visitor_id=visitor_id,
                    event_type="ENTRY",
                    camera_id=CAMERA_ID,
                    store_id=STORE_ID,
                    confidence=confidence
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
                    visitor_id=visitor_id,
                    event_type="EXIT",
                    camera_id=CAMERA_ID,
                    store_id=STORE_ID,
                    confidence=confidence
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
print("ENTRY/EXIT SUMMARY")
print("===================")

print(
    f"Entries: {entry_count}"
)

print(
    f"Exits: {exit_count}"
)

print(
    f"Processed {frame_count} frames total"
)