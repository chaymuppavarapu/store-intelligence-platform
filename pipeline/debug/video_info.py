import cv2

video_path = "data/videos/Store 2/Store 2/zone_events.mp4"

cap = cv2.VideoCapture(video_path)

fps = cap.get(cv2.CAP_PROP_FPS)
frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

duration = frames / fps

print(f"Width: {width}")
print(f"Height: {height}")
print(f"FPS: {fps}")
print(f"Frames: {frames}")
print(f"Duration: {duration:.2f} seconds")

cap.release()