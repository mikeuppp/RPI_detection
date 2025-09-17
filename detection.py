import os
from ultralytics import YOLO
import cv2
import pandas as pd
from picamera2 import Picamera2
import numpy as np
import math
from tracker import*
import time

picam2 = Picamera2()
picam2.preview_configuration.main.size = (600, 480)
picam2.preview_configuration.main.format = "RGB888"
picam2.configure("preview")

picam2.start()
time.sleep(1)

# Load a model
model_path = os.path.join('.', 'best.pt')
model = YOLO(model_path)  # load a custom model
tracker=Tracker()
threshold = 0.7

cy1=323  
cy2=223
cy3=121

offset=20

going_in={}
counter1=[]
going_out={}
counter2=[]

while True:
# for i in range(4865):
    frame = picam2.capture_array()
    # frame = cv2.imread(f"./frames/frame{i+1}.jpg")
    results = model(frame)[0]
    list = []
    for result in results.boxes.data.tolist():
        x1, y1, x2, y2, score, class_id = result
        if score > threshold:       
            cx = int(x1+x2)//2
            cy = int(y1+y2)//2
            list.append([x1, y1, x2-x1, y2-y1])
            cv2.circle(frame, (cx, cy), 4, (255, 0, 255), -1)
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
    cv2.line(frame,(10,cy1),(598,cy1),(255,255,255),2)
    cv2.line(frame,(8,cy2),(598,cy2),(255,255,255),2)
    cv2.line(frame,(10,cy3),(596,cy3),(255,255,255),2)

    bbox_idx=tracker.update(list)        
    for bbox in bbox_idx:
        x1,y1,x2,y2,id=bbox
        cx=int(x1+x1+x2)//2
        cy=int(y1+y1+y2)//2       
        
        if cy1<(cy+offset) and cy1>(cy-offset):
           going_out[id]=(cx,cy)
        if id in going_out:
           if cy3<(cy+offset) and cy3>(cy-offset):
              counter1.append(id)
              going_out.pop(id)
        if cy3<(cy+offset) and cy3>(cy-offset):      
           going_in[id]=(cx,cy)
        if id in going_in:
           if cy1<(cy+offset) and cy1>(cy-offset):   
              counter2.append(id)
              going_in.pop(id)

    print("=================================================")
    print(counter1)
    print(counter2)
    if len(counter1) == 3:
        s = 0
    cv2.putText(frame, f"In:  {len(counter2)}",(10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.putText(frame, f"Out: {len(counter1)}",(10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.imshow("IMG", frame)
    time.sleep(0.1)
    if cv2.waitKey(1) & 0xFF == 27:  # Press 'Esc' to exit
        break

cv2.destroyAllWindows()

picam2.close()
