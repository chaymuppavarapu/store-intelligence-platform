import cv2

VIDEO_PATH = r"data\videos\Store 2\Store 2\billing_area.mp4"

cap = cv2.VideoCapture(VIDEO_PATH)

times = [10, 30, 60, 90]

for t in times:

    cap.set(
        cv2.CAP_PROP_POS_MSEC,
        t * 1000
    )

    success, frame = cap.read()

    if success:

        cv2.imwrite(
            f"billing_{t}.jpg",
            frame
        )

        print(
            f"saved billing_{t}.jpg"
        )

cap.release()