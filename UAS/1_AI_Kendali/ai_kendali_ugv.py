import cv2
import mediapipe as mp
import serial
import time

# --- KONFIGURASI SERIAL ARDUINO ---
SERIAL_PORT = "COM3"  
BAUD_RATE = 115200
USE_SERIAL = True    

ser = None
if USE_SERIAL:
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print(f"Terhubung ke Arduino di {SERIAL_PORT}")
    except Exception as e:
        print(f"Gagal terhubung ke Serial ({e}). Berjalan dalam mode simulasi.")

# --- INISIALISASI MEDIAPIPE BLAZEPOSE ---
mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

cap = cv2.VideoCapture(0)

# --- PARAMETER KENDALI ---
DEADZONE_X = 65        
TARGET_BAHU_PX = 170   

def kirim_perintah(cmd):
    if ser and ser.is_open:
        ser.write(cmd.encode())

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    h, w, _ = frame.shape
    tengah_x = w // 2

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hasil = pose.process(rgb)

    aksi = "STOP"
    cmd_serial = "S"

    if hasil.pose_landmarks:
        mp_draw.draw_landmarks(frame, hasil.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        lm = hasil.pose_landmarks.landmark

        # Landmark 11 (Bahu Kiri) dan 12 (Bahu Kanan)
        bahu_kiri = lm[mp_pose.PoseLandmark.LEFT_SHOULDER]
        bahu_kanan = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER]

        x1, y1 = int(bahu_kiri.x * w), int(bahu_kiri.y * h)
        x2, y2 = int(bahu_kanan.x * w), int(bahu_kanan.y * h)

        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        lebar_bahu = abs(x1 - x2)

        cv2.circle(frame, (cx, cy), 6, (0, 0, 255), -1)
        cv2.putText(frame, f"Center X:{cx} | Lebar Bahu:{lebar_bahu}px", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)

        error_x = cx - tengah_x
        if error_x < -DEADZONE_X:
            aksi, cmd_serial = "BELOK KIRI", "L"
        elif error_x > DEADZONE_X:
            aksi, cmd_serial = "BELOK KANAN", "R"
        elif lebar_bahu < TARGET_BAHU_PX:
            aksi, cmd_serial = "MAJU", "F"
        else:
            aksi, cmd_serial = "STOP (DEKAT)", "S"

    kirim_perintah(cmd_serial)

    # deadzone dan status
    cv2.line(frame, (tengah_x - DEADZONE_X, 0), (tengah_x - DEADZONE_X, h), (255, 0, 0), 1)
    cv2.line(frame, (tengah_x + DEADZONE_X, 0), (tengah_x + DEADZONE_X, h), (255, 0, 0), 1)
    cv2.putText(frame, f"KENDALI: {aksi} ({cmd_serial})", (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 255), 2)

    cv2.imshow("AI Kendali UGV - MediaPipe BlazePose", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

kirim_perintah("S")
if ser and ser.is_open:
    ser.close()
cap.release()
cv2.destroyAllWindows()
