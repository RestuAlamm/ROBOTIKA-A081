# UAS Robotika — UGV Skid-Steer Berbasis AI (MediaPipe BlazePose)

| Informasi | Detail |
| :--- | :--- |
| **Nama** | Restu Alam |
| **NPM** | 24081010352 |
| **Program Studi** | Informatika — UPN "Veteran" Jawa Timur |
| **Topik** | Kendali Otonom & *Surveillance* UGV *Skid-Steer* Berbasis MediaPipe BlazePose |

Repositori ini berisi dokumentasi dan implementasi Tugas UAS Mata Kuliah Robotika berupa pengembangan **Unmanned Ground Vehicle (UGV) Skid-Steer** yang mengintegrasikan kecerdasan buatan (*Deep Learning*) **MediaPipe Pose (BlazePose)** untuk **Kendali Otonom** dan **Surveillance** secara *real-time* di CPU.

![Prototipe UGV Skid-Steer](3_Draft_Paper/images/IMG_0971.PNG)

---

## Ringkasan Pemenuhan Syarat UAS

| Syarat Tugas UAS | Implementasi pada Proyek | Lokasi File |
| :--- | :--- | :--- |
| **Metode AI** | **MediaPipe Pose (BlazePose)** — estimasi 33 *landmark* tubuh manusia (*real-time* di CPU) | [`1_AI_Kendali/`](1_AI_Kendali/) & [`2_AI_Surveillance/`](2_AI_Surveillance/) |
| **AI untuk Kendali** | *Person-following* dari titik tengah & lebar bahu via Serial ke Arduino + BTS7960 (*failsafe* 500 ms) | [`ai_kendali_ugv.py`](1_AI_Kendali/ai_kendali_ugv.py) & [`ugv_arduino_bts7960.ino`](1_AI_Kendali/ugv_arduino_bts7960.ino) |
| **AI untuk Surveillance** | Klasifikasi postur (berdiri, duduk, tegak, terjatuh/rendah) + *auto-snapshot* & log CSV | [`ai_surveillance.py`](2_AI_Surveillance/ai_surveillance.py), [`surveillance_log.csv`](2_AI_Surveillance/surveillance_log.csv), [`snapshots/`](2_AI_Surveillance/snapshots/) |
| **Draft Paper** | Naskah draf paper lengkap (Abstrak–Kesimpulan, tabel uji, dokumentasi foto, 20 referensi IEEE) | [`draft_paper.md`](3_Draft_Paper/draft_paper.md) |
| **Presentasi & Demo** | Video rekaman demo UGV (YouTube) dan dokumentasi presentasi | [`4_Presentasi_dan_Demo/`](4_Presentasi_dan_Demo/) |

---

## Arsitektur Singkat Sistem
* **Persepsi AI:** Python + OpenCV + MediaPipe BlazePose (`mediapipe==0.10.21`).
* **Kendali & Aktuator:** Arduino menerima karakter Serial (`F`, `B`, `L`, `R`, `S` pada 115200 bps) untuk menggerakkan dua driver motor arus tinggi **BTS7960** (*skid-steer*), dilengkapi *deadzone* ±65 piksel dan penguncian pin `EN` saat *failsafe*.
* **Surveillance:** Menganalisis rasio vertikal bahu, pinggul, dan lutut untuk memicu *auto-snapshot* dan pencatatan *timestamp* ke `surveillance_log.csv` dengan *cooldown* 5 detik.

---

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

---

## Video Presentasi & Demo UGV
Klik gambar di bawah untuk menonton video demo UGV di YouTube:

[![Tonton Video Demo UGV](https://img.youtube.com/vi/sV5OeyPggmw/hqdefault.jpg)](https://youtube.com/shorts/sV5OeyPggmw?si=fgFOLkqf7diWLPOSO)

* **Tautan Langsung:** [https://youtube.com/shorts/sV5OeyPggmw](https://youtube.com/shorts/sV5OeyPggmw?si=fgFOLkqf7diWLPOSO)
