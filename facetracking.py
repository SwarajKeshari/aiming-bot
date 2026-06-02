import cv2
from cvzone.FaceDetectionModule import FaceDetector
import pyfirmata
import numpy as np

# Initialize the camera
cap = cv2.VideoCapture(0)
ws, hs = 640, 480  # Frame width and height
cap.set(3, ws)
cap.set(4, hs)

if not cap.isOpened():
    print("Camera couldn't Access!!!")
    exit()

# Initialize Arduino
port = "COM3"
try:
    board = pyfirmata.Arduino(port)
except Exception as e:
    print(f"Error connecting to Arduino: {e}")
    exit()

# Servo pin connections
servo_pinX = board.get_pin('d:9:s')  # Pin 9 for X-axis servo
servo_pinY = board.get_pin('d:10:s')  # Pin 10 for primary Y-axis servo
servo_pinOppY = board.get_pin('d:11:s')  # Pin 11 for opposite Y-axis servo

# Initialize the face detector and servo positions
detector = FaceDetector()
servoPos = [90, 90]  # Initial positions for X and Y servos

while True:
    success, img = cap.read()
    if not success:
        print("Failed to read from the camera.")
        break

    # Detect faces
    img, bboxs = detector.findFaces(img, draw=False)

    if bboxs:
        # Get the center coordinates of the detected face
        fx, fy = bboxs[0]["center"]
        servoX = np.clip(np.interp(fx, [0, ws], [180, 0]), 0, 180)
        servoY = np.clip(np.interp(fy, [0, hs], [180, 0]), 0, 180)
        servoOppY = 180 - servoY  # Calculate the opposite Y servo angle

        # Update servo positions only if there's significant change
        if abs(servoPos[0] - servoX) > 2 or abs(servoPos[1] - servoY) > 20:
            servo_pinX.write(servoX)       # Write to X-axis servo
            servo_pinY.write(servoY)       # Write to primary Y-axis servo
            servo_pinOppY.write(servoOppY)  # Write to opposite Y-axis servo
            servoPos = [servoX, servoY]

        # Draw tracking visuals
        cv2.circle(img, (fx, fy), 80, (0, 0, 255), 2)
        cv2.putText(img, f"Face at: {fx}, {fy}", (fx + 15, fy - 15),
                    cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
        cv2.putText(img, "TARGET LOCKED", (850, 50),
                    cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
    else:
        # No face detected: Reset servos to neutral position
        servo_pinX.write(90)
        servo_pinY.write(90)
        servo_pinOppY.write(90)  # Reset opposite Y-axis servo
        cv2.putText(img, "NO TARGET", (880, 50),
                    cv2.FONT_HERSHEY_PLAIN, 3, (0, 0, 255), 3)

    # Display servo angles on the screen
    cv2.putText(img, f'Servo X: {int(servoPos[0])} deg', (50, 50),
                cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
    cv2.putText(img, f'Servo Y: {int(servoPos[1])} deg', (50, 100),
                cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
    cv2.putText(img, f'Opp Y: {int(180 - servoPos[1])} deg', (50, 150),
                cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)

    # Show the output image
    cv2.imshow("Image", img)

    # Quit the program on pressing 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
board.exit()
