# UAS Robotika — UGV Skid-Steer Berbasis AI (MediaPipe BlazePose)

Repositori ini berisi dokumentasi dan implementasi Tugas UAS Mata Kuliah Robotika berupa pengembangan **Unmanned Ground Vehicle (UGV) Skid-Steer** yang mengintegrasikan kecerdasan buatan (*Deep Learning*) **MediaPipe Pose (BlazePose)** untuk **Kendali Otonom** dan **Surveillance**.

## Metode AI yang Digunakan
* **Model:** MediaPipe Pose (*BlazePose*, arsitektur CNN ringan untuk estimasi 33 titik *landmark* tubuh manusia secara *real-time* di CPU).
* **AI untuk Kendali:** Menggunakan titik tengah bahu (*shoulder midpoint*) dan lebar bahu dalam piksel untuk mengarahkan UGV mengikuti target manusia secara otomatis melalui komunikasi Serial ke Arduino & driver motor BTS7960.
* **AI untuk Surveillance:** Mendeteksi keberadaan manusia beserta analisis postur (berdiri / membungkuk / terjatuh) yang secara otomatis menyimpan bukti gambar (*auto-snapshot*) dan mencatat log aktivitas ke file CSV lengkap dengan *timestamp*.

## Struktur Folder
* `1_AI_Kendali/` — Kode Python deteksi BlazePose untuk kendali gerak (`ai_kendali_ugv.py`) dan firmware Arduino driver motor BTS7960 (`ugv_arduino_bts7960.ino`).
* `2_AI_Surveillance/` — Kode Python sistem pemantauan otomatis (`ai_surveillance.py`), log deteksi (`surveillance_log.csv`), dan folder tangkapan gambar (`snapshots/`).
* `3_Draft_Paper/` — Naskah *draft paper* penelitian (`draft_paper.md` / PDF) beserta daftar referensi jurnal.
* `4_Presentasi_dan_Demo/` — Tautan video rekaman presentasi dan demo UGV (`link_video.txt`) serta file slide presentasi.

## Cara Menjalankan
1. Instal dependensi Python:
   ```bash
   pip install opencv-python mediapipe==0.10.21 pyserial
   ```
2. Unggah `1_AI_Kendali/ugv_arduino_bts7960.ino` ke Arduino.
3. Sesuaikan port Serial (`COM3` / `/dev/ttyUSB0`) pada skrip Python, lalu jalankan kendali UGV:
   ```bash
   python 1_AI_Kendali/ai_kendali_ugv.py
   ```
4. Untuk menjalankan modul *surveillance* (menghasilkan `snapshots/` dan `surveillance_log.csv`):
   ```bash
   python 2_AI_Surveillance/ai_surveillance.py
   ```

## Video Presentasi & Demo UGV
* **Link Video:** [![Tonton Video Demo UGV](https://img.youtube.com/vi/sV5OeyPggmw/hqdefault.jpg)](https://youtube.com/shorts/sV5OeyPggmw?si=fgFOLkqf7diWLPOSO)