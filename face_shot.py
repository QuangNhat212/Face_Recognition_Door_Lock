import cv2
from picamera2 import Picamera2
import os

name = 'Nhat'  

# 1. Khoi tao camera b?ng Picamera2
picam2 = Picamera2()
picam2.start()

cv2.namedWindow("press space to take a photo", cv2.WINDOW_NORMAL)
cv2.resizeWindow("press space to take a photo", 500, 300)

img_counter = 0

while True:
    # 2. Lay anh tu camera (Picamera2 tra ve mang Numpy)
    frame = picam2.capture_array()
    
    # 3. Chuyen mau tu RGB sang BGR vi OpenCV mac dinh dung BGR
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    frame = cv2.flip(frame, 1)

    cv2.imshow("press space to take a photo", frame)

    k = cv2.waitKey(1)
    if k % 256 == 27:
        # ESC pressed
        print("Escape hit, closing...")
        break
    elif k % 256 == 32:
        # SPACE pressed
        img_name = "dataset/"+ name +"/image_{}.jpg".format(img_counter)
        cv2.imwrite(img_name, frame)
        print("{} written!".format(img_name))
        img_counter += 1

# 4. Giai phong tai nguyen
picam2.stop()
cv2.destroyAllWindows()
  