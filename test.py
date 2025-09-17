import cv2
from picamera2 import Picamera2
from tracker import*
import time



bg_subtractor = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=25, detectShadows=False)
# Small kernel for opening to remove tiny noise
kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
# Larger kernel for closing to fill gaps within detected objects
kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (20, 20))

# Open a video capture
picam2 = Picamera2()
picam2.preview_configuration.main.size = (600, 480)
picam2.preview_configuration.main.format = "RGB888"
picam2.configure("preview")

picam2.start()
time.sleep(1)        

tracker=Tracker()
cy1=303  
cy2=223
cy3=121

offset=20

going_in={}
counter1=[]
going_out={}
counter2=[]


count=0
while True:
    #ret, frame = video_capture.read()
    frame = picam2.capture_array()
    #if not ret:
        #break
    count += 1
    if count % 3 != 0:
        continue
    
    #frame=cv2.resize(frame,(600,480))
  
    mask = bg_subtractor.apply(frame)
    _, mask = cv2.threshold(mask, 120, 255, cv2.THRESH_BINARY)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel_open)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel_close)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    list=[]
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 2000:
#           cv2.drawContours(frame, [cnt], -1, (0, 255, 0), 2)
           x, y, w, h = cv2.boundingRect(cnt)
           list.append([x,y,w,h])
    bbox_idx=tracker.update(list)
    for bbox in bbox_idx:
        x1,y1,x2,y2,id=bbox
        cx=int(x1+x1+x2)//2
        cy=int(y1+y1+y2)//2
        cv2.rectangle(frame, (x1, y1), (x2+x1, y2+y1), (255, 0, 0), 3)
        cv2.circle(frame,(cx,cy),4,(255,0,255),-1)
        
        
        if cy2<(cy+offset) and cy2>(cy-offset):
           going_out[id]=(cx,cy)
        if id in going_out:
           if cy3<(cy+offset) and cy3>(cy-offset):
              cv2.rectangle(frame, (x1, y1), (x2+x1, y2+y1), (255, 0, 255), 3)
              #cvzone.putTextRect(frame,f'{id}',(x1,y1),2,2)
              cv2.circle(frame,(cx,cy),4,(255,0,255),-1)
              counter1.append(id)
        if cy3<(cy+offset) and cy3>(cy-offset):      
           going_in[id]=(cx,cy)
        if id in going_in:
           if cy1<(cy+offset) and cy1>(cy-offset):
              cv2.rectangle(frame, (x1, y1), (x2+x1, y2+y1), (0, 0, 255), 3)
              #cvzone.putTextRect(frame,f'{id}',(x1,y1),2,2)
              cv2.circle(frame,(cx,cy),4,(255,0,255),-1)
              counter2.append(id)
    cv2.line(frame,(10,cy1),(598,cy1),(255,255,255),2)
    cv2.line(frame,(8,cy2),(598,cy2),(255,255,255),2)
    cv2.line(frame,(10,cy3),(596,cy3),(255,255,255),2)
    
    cv2.putText(frame, "Line1",(10, cy1-4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.putText(frame, "Line2",(290, cy2-4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.putText(frame, "Line3",(550, cy3-4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    #cvzone.putTextRect(frame,f'line1',(10,253),1,1)
    #cvzone.putTextRect(frame,f'line2',(288,225),1,1)
    #cvzone.putTextRect(frame,f'line3',(552,118),1,1)


    p_out=len(counter1)
    p_in=len(counter2)
    #cvzone.putTextRect(frame,f'P_OUT:-{p_out}',(50,60),1,1)
    #cvzone.putTextRect(frame,f'P_IN:-{p_in}',(428,56),1,1)
    cv2.putText(frame, f"In:  {p_in}",(10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.putText(frame, f"Out: {p_out}",(10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.putText(frame, f"{count} Frames",(430, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.imshow('RGB', frame)    
    if cv2.waitKey(1) & 0xFF == 27:  # Press 'Esc' to exit
        break
    
# Release the video capture and close windows
cv2.destroyAllWindows()
picam2.close()