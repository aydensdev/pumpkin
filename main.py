import cv2
import pigpio

pi = pigpio.pi()

# Maps 0-1 camera coordinates to 500-2500 (servo pulse length)
min_us = 500
max_us = 2500
def pos_to_us(pos):
    return int(min_us + (max_us - min_us) * pos)

# 0.5 is the former zero, offset to true center
x_pos, y_pos = 0.6, 0.2

k = 0.01 # How much pixel difference changes eye speed
x_vel, y_vel = 0.0, 0.0

X_SERVO = 2
Y_SERVO = 3

face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 6)

    if len(faces) > 0:
        (x, y, w, h) = faces[0]
        faceX = x + w / 2
        faceY = y + h / 2

        offset_x = faceX - (frame.shape[1] / 2)
        offset_y = faceY - (frame.shape[0] / 2)

        x_vel = k*offset_x
        y_vel = k*offset_y
    else:
        print("No faces detected")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    x_pos = max(0, min(1, x_pos + x_vel))
    y_pos = max(0, min(1, y_pos + y_vel))
    pi.set_servo_pulsewidth(X_SERVO, pos_to_us(x_pos))
    pi.set_servo_pulsewidth(Y_SERVO, pos_to_us(y_pos))

cap.release()
cv2.destroyAllWindows()
