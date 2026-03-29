#! /usr/bin/python

# import cac thu vien can thiet
from picamera2 import Picamera2
from imutils.video import FPS
import face_recognition
import imutils
import pickle
import time
import cv2
import numpy as np
import RPi.GPIO as GPIO

# Cau hinh Relay
RELAY = 17
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAY, GPIO.OUT)
GPIO.output(RELAY, GPIO.LOW)

currentname = "unknown"
encodingsP = "encodings.pickle"

# Load du lieu khuon mat 
print("[INFO] dang tai du lieu encodings...")
data = pickle.loads(open(encodingsP, "rb").read())

print("[INFO] dang khoi dong camera...")
picam2 = Picamera2()
config = picam2.create_video_configuration(main={"size": (640, 480), "format": "BGR888"})
picam2.configure(config)
picam2.start()

time.sleep(2.0)

fps = FPS().start()
prevTime = 0
doorUnlock = False

# NGUONG CHAP NHAN (TOLERANCE) 
TOLERANCE = 0.45 

while True:
    frame = picam2.capture_array()
    
    frame = imutils.resize(frame, width=400)
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    frame = cv2.flip(frame, 1)
    
    # face_recognition (dlib) yêu cầu ảnh hệ màu RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    boxes = face_recognition.face_locations(rgb, model="hog")

    # Tinh toan facial embeddings
    encodings = face_recognition.face_encodings(rgb, boxes)
    names = []

    for encoding in encodings:
        # Tính toán khoảng cách (độ lệch) giữa khuôn mặt trên camera và dữ liệu đã lưu
        face_distances = face_recognition.face_distance(data["encodings"], encoding)
        
        name = "Unknown"
        
        if len(face_distances) > 0:
            # Tìm người có khoảng cách thấp nhất (độ giống cao nhất)
            best_match_index = np.argmin(face_distances)
            
            # Kiểm tra xem độ lệch có thỏa mãn ngưỡng khắt khe không
            if face_distances[best_match_index] < TOLERANCE:
                name = data["names"][best_match_index]
                
                # Mở khóa (chỉ kích hoạt nếu chưa mở)
                if not doorUnlock:
                    GPIO.output(RELAY, GPIO.HIGH)
                    doorUnlock = True
                    print(f"door unlock for {name}")

                prevTime = time.time()

                if currentname != name:
                    currentname = name
                    print(currentname)
        
        names.append(name)

    # Tu dong khoa cua sau 5 giay
    if doorUnlock and (time.time() - prevTime > 5):
        doorUnlock = False
        GPIO.output(RELAY, GPIO.LOW)
        print("door lock")

    for ((top, right, bottom, left), name) in zip(boxes, names):
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        y = top - 15 if top - 15 > 15 else top + 15
        cv2.putText(frame, name, (left, y), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)

    cv2.imshow("Facial Recognition is Running", frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break

    fps.update()

fps.stop()
print("[INFO] thoi gian da troi qua: {:.2f}".format(fps.elapsed()))
print("[INFO] FPS xap xi: {:.2f}".format(fps.fps()))

cv2.destroyAllWindows()
picam2.stop()
picam2.close()

