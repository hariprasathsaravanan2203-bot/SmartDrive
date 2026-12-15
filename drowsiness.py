import cv2
import time
import winsound

camera = cv2.VideoCapture(0)

eye_closed_start = None
DROWSY_TIME = 2
alert_played = False

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

eye_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_eye.xml"
)

while True:
    success, frame = camera.read()

    if not success:
        print("Camera not detected!")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_detector.detectMultiScale(
        gray, 1.3, 5
    )

    for (x, y, w, h) in faces:

        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

        face_roi = gray[y:y+h, x:x+w]

        eyes = eye_detector.detectMultiScale(
            face_roi,
            scaleFactor=1.1,
            minNeighbors=5
        )

        eye_count = len(eyes)

        if eye_count >= 2:
            eye_status = "Eyes Open"
            eye_closed_start = None
            alert_played = False

        else:
            eye_status = "Eyes Closed"

            if eye_closed_start is None:
                eye_closed_start = time.time()

            elif time.time() - eye_closed_start >= DROWSY_TIME:
                eye_status = "DROWSINESS ALERT!"

                if not alert_played:
                    winsound.Beep(1000, 500)
                    alert_played = True

        alert_color = (
            (0, 0, 255)
            if eye_status == "DROWSINESS ALERT!"
            else (0, 255, 0)
        )

        cv2.putText(
            frame,
            eye_status,
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            alert_color,
            2
        )

        for (ex, ey, ew, eh) in eyes:
            cv2.rectangle(
                frame,
                (x + ex, y + ey),
                (x + ex + ew, y + ey + eh),
                (255, 0, 0),
                2
            )

    cv2.imshow("SmartDrive AI Eye Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()