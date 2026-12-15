import cv2
import winsound
import time

eye_closed_start = None
alert_played = False
DROWSY_TIME = 2
drowsy_status = "NORMAL"

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

eye_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_eye.xml"
)

camera = None


def start_camera():
    global camera

    if camera is not None and camera.isOpened():
        return True

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        camera.release()
        camera = None
        print("Camera could not open")
        return False

    print("Camera started")
    return True


def stop_camera():
    global camera, drowsy_status
    global eye_closed_start, alert_played

    if camera is not None:
        camera.release()
        camera = None

    drowsy_status = "NORMAL"
    eye_closed_start = None
    alert_played = False


def generate_frames():
    global eye_closed_start, alert_played, drowsy_status

    print("GENERATE FRAMES STARTED")

    while camera is not None and camera.isOpened():

        success, frame = camera.read()

        if not success:
            print("Camera frame could not be read")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_detector.detectMultiScale(
            gray, 1.3, 5
        )

        for (x, y, w, h) in faces:

            face_roi = gray[y:y+h, x:x+w]

            eyes = eye_detector.detectMultiScale(
                face_roi,
                scaleFactor=1.1,
                minNeighbors=5
            )

            eye_count = len(eyes)
            print("Detected Eyes:", eye_count)

            if eye_count >= 2:
                status = "Eyes Open"
                drowsy_status = "NORMAL"
                eye_closed_start = None
                alert_played = False

            else:
                status = "Eyes Closed"

                if eye_closed_start is None:
                    eye_closed_start = time.time()

                elif time.time() - eye_closed_start >= DROWSY_TIME:
                    status = "DROWSINESS ALERT!"
                    drowsy_status = "DROWSY"

                    if not alert_played:
                        print("SmartDrive Alert: Driver Drowsy!")
                        winsound.Beep(1000, 500)
                        alert_played = True

            cv2.putText(
                frame,
                status,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255) if status == "DROWSINESS ALERT!" else (0, 255, 0),
                2
            )

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

        ret, buffer = cv2.imencode(".jpg", frame)

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame_bytes +
            b'\r\n'
        )