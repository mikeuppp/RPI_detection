import cv2
from picamera2 import Picamera2
import time

picam2 = Picamera2()
#picam2.preview_configuration.main.size = (640, 480)
#picam2.preview_configuration.main.format = "RGB888"
#picam2.configure("preview")
picam2.configure(picam2.create_video_configuration(main={"size": (640, 480)}))

picam2.start()
time.sleep(1)
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('out.mp4', fourcc, 20.0, (640, 480))

start_time = time.time()
k = 0
while True: #time.time()-start_time<20: #True:
    frame = picam2.capture_array()
    h, w = frame.shape[:2]
    print(h)
    print(w)
    out.write(frame)
    k = k + 1
    print(k)
    cv2.imshow("Camera", frame)
    cv2.imwrite(f"frame{k}.jpg", frame)
    if cv2.waitKey(1) == ord('q'):
        break

out.release()
cv2.destroyAllWindows()
#cv2.imwrite("frame.jpg", frame)
#print("Saved frame successfully!")

picam2.close()
