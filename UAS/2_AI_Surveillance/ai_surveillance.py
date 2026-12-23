import sys

sys.modules["tensorflow"] = None

import cv2
import mediapipe as mp
import csv
import os
import time
from datetime import datetime

# --- KONFIGURASI FOLDER & LOG ---
SNAPSHOT_DIR = "snapshots"
LOG_FILE = "surveillance_log.csv"
COOLDOWN_DETIK = 5

os.makedirs(SNAPSHOT_DIR, exist_ok=True)
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, mode="w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Status_Postur", "File_Snapshot"])

# --- INISIALISASI MEDIAPIPE BLAZEPOSE ---
mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

cap = cv2.VideoCapture(1)
terakhir_simpan = 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    hasil = pose.process(rgb)

    status = "TIDAK ADA MANUSIA"
    warna = (200, 200, 200)

    if hasil.pose_landmarks:
        mp_draw.draw_landmarks(frame, hasil.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        lm = hasil.pose_landmarks.landmark

        # posisi vertikal (0 = atas frame, 1 = bawah frame)
        bahu_y = (lm[11].y + lm[12].y) / 2
        pinggul_y = (lm[23].y + lm[24].y) / 2
        lutut_y = (lm[25].y + lm[26].y) / 2

        selisih_torso = abs(pinggul_y - bahu_y)
        selisih_paha = abs(lutut_y - pinggul_y)

        pinggul_terlihat = (
            lm[23].visibility > 0.5 or lm[24].visibility > 0.5
        ) and pinggul_y < 0.95
        lutut_terlihat = (
            lm[25].visibility > 0.5 or lm[26].visibility > 0.5
        ) and lutut_y < 0.95

        if selisih_torso < 0.15 or bahu_y > 0.75:
            status = "PERINGATAN: POSTUR TERJATUH / RENDAH"
            warna = (0, 0, 255)
        elif pinggul_terlihat and lutut_terlihat:
            if selisih_paha < (selisih_torso * 0.65):
                status = "MANUSIA TERDETEKSI (DUDUK)"
                warna = (0, 255, 255)
            else:
                status = "MANUSIA TERDETEKSI (BERDIRI)"
                warna = (0, 255, 0)
        else:
            status = "MANUSIA TERDETEKSI (TEGAK)"
            warna = (0, 255, 0)

        # Auto-snapshot & logging setiap jeda cooldown
        sekarang = time.time()
        if sekarang - terakhir_simpan >= COOLDOWN_DETIK:
            waktu_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            nama_file = f"{SNAPSHOT_DIR}/capture_{waktu_str}.jpg"
            cv2.imwrite(nama_file, frame)

            with open(LOG_FILE, mode="a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(
                    [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), status, nama_file]
                )

            print(f"[SURVEILLANCE] Tersimpan: {nama_file} | {status}")
            terakhir_simpan = sekarang

    cv2.putText(
        frame, f"STATUS: {status}", (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, warna, 2
    )

    cv2.imshow("AI Surveillance UGV - MediaPipe BlazePose", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
