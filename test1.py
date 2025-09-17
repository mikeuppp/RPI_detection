import os
import cv2
from tracker import*
import time
from openpyxl import Workbook

# Path to the HTML file
html_file_path = "counter.html"
excel_file_path = "data.xlsx"
if os.path.exists(excel_file_path):
   os.remove(excel_file_path)
bg_subtractor = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=40, detectShadows=False)
# Small kernel for opening to remove tiny noise
kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
# Larger kernel for closing to fill gaps within detected objects
kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (20, 20))

tracker=Tracker()
threshold = 0.7

cy1=303  
cy2=223
cy3=121

offset=20

going_in={}
counter1=[]
going_out={}
counter2=[]

workbook = Workbook()
sheet = workbook.active
sheet.append(['In', 'Out', 'Time', 'Date', 'Total'])
t = 1

for i in range(1198):    
   frame = cv2.imread(f"./frames/frame{i+1}.jpg")
   #  if i%3 != 0:
   #     continue
   #  frame = cv2.GaussianBlur(frame, (5, 5), 0)
   mask = bg_subtractor.apply(frame)  
   _, mask = cv2.threshold(mask, 125, 255, cv2.THRESH_BINARY)
   mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel_open)
   mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel_close)
   contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
   list=[]
   k = 0
   for cnt in contours:
      area = cv2.contourArea(cnt)
      if 70000 > area > 1000:
            # cv2.drawContours(frame, [cnt], -1, (0, 255, 0), 2) 
         x, y, w, h = cv2.boundingRect(cnt)
         cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 3)
            # cv2.imshow("MASK", mask)
            # cv2.waitKey(0)
         list.append([x,y,w,h])
   bbox_idx=tracker.update(list) 
   time1 = time.strftime("%H:%M:%S", time.localtime())
   date1 = time.strftime("%Y-%m-%d", time.localtime())   
   for bbox in bbox_idx:
      x1,y1,x2,y2,id=bbox
      cx=int(x1+x1+x2)//2
      cy=int(y1+y1+y2)//2       
       
      if cy2<(cy+offset) and cy2>(cy-offset):
         going_out[id]=(cx,cy)
      if id in going_out:
         if cy3<(cy+offset) and cy3>(cy-offset):
            counter1.append(id)
            t = t - 1
            row = ['', 1, time1, date1, t]
            sheet.append(row)
            going_out.pop(id)
      if cy2<(cy+offset) and cy2>(cy-offset):      
         going_in[id]=(cx,cy)
      if id in going_in:
         if cy1<(cy+offset) and cy1>(cy-offset):   
            counter2.append(id)
            t = t + 1
            row = [1, '', time1, date1, t]
            sheet.append(row)
            going_in.pop(id)

   p_in = len(counter2)
   p_out = len(counter1)
   if i%10 == 0:
      # If the file exists, delete it
      if os.path.exists(html_file_path):
         os.remove(html_file_path)
      # Create new HTML content
      html_content = f"""
      <html>
      <head><title>Iteration {i}</title></head>
      <body>
         <h1>Number of people who entered: {p_in}</h1>
         <h1>Number of people who left: {p_out}</h1>
         <h1>Number of people who remained: {p_in - p_out}</h1>
      </body>
      </html>
      """

      # Write the HTML to a file
      with open(html_file_path, "w") as file:
         file.write(html_content)

   cv2.putText(frame, f"In:  {len(counter2)}",(10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
   cv2.putText(frame, f"Out: {len(counter1)}",(10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
   cv2.putText(frame, f"Total: {t}",(10, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
   cv2.putText(frame, f"{i} Frames",(430, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
   cv2.imshow("IMG", frame)
   if cv2.waitKey(1) & 0xFF == 27:  # Press 'Esc' to exit
      break

workbook.save("data.xlsx")
cv2.destroyAllWindows()

