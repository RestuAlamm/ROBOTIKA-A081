# Rancang Bangun Sistem Kendali Otonom dan Surveillance pada Unmanned Ground Vehicle (UGV) Skid-Steer Berbasis MediaPipe BlazePose

**Restu Alam**  
Program Studi Informatika, Fakultas Ilmu Komputer  
Universitas Pembangunan Nasional "Veteran" Jawa Timur, Surabaya, Indonesia  

---

## Abstrak
Pengembangan *Unmanned Ground Vehicle* (UGV) untuk tugas pengikutan target manusia (*person-following*) dan pemantauan keamanan (*surveillance*) umumnya mengandalkan algoritma deteksi objek berbasis *deep learning* yang membutuhkan komputasi tinggi dan akselerator GPU. Penelitian ini mengusulkan rancang bangun sistem kendali otonom dan *surveillance* pada UGV *skid-steer* berbasis mikrokontroler Arduino dan driver motor arus tinggi BTS7960 dengan memanfaatkan arsitektur jaringan saraf ringan **MediaPipe Pose (BlazePose)**. Dengan mengekstraksi 33 titik *landmark* anatomi tubuh manusia secara *real-time* pada CPU standar, satu model kecerdasan buatan yang sama dimanfaatkan untuk dua fungsi utama: (1) **AI Kendali**, yang menghitung titik tengah dan lebar bahu (*landmark* 11 dan 12) guna mengirimkan perintah gerak Serial (`F`, `B`, `L`, `R`, `S`) ke Arduino dengan pengaman *timeout failsafe* 500 ms; serta (2) **AI Surveillance**, yang menganalisis posisi vertikal bahu, pinggul, dan lutut untuk mengklasifikasikan postur manusia (berdiri, duduk, tegak, atau terjatuh/rendah), menyimpan bukti gambar otomatis (*auto-snapshot*), dan mencatat riwayat aktivitas ke dalam file `surveillance_log.csv`. Hasil pengujian integrasi menunjukkan bahwa UGV mampu merespons pergerakan target secara stabil tanpa osilasi berlebih berkat penerapan *deadzone* lateral ±65 piksel, serta berhasil menjalankan pencatatan *surveillance* otomatis dengan jeda *cooldown* 5 detik.

**Kata Kunci:** *Unmanned Ground Vehicle*, *Skid-Steer*, *MediaPipe BlazePose*, *AI Control*, *AI Surveillance*, *BTS7960*.

---

## 1. Pendahuluan
Robot darat tanpa awak atau *Unmanned Ground Vehicle* (UGV) memiliki peran penting dalam aplikasi patroli keamanan, inspeksi area berisiko, hingga asisten logistik [18]. Salah satu fungsi yang banyak dikembangkan pada robot bergerak adalah kemampuan mengikuti manusia (*person-following*) sekaligus memantau kondisi lingkungan secara otonom [10]. Tantangan utama dalam implementasi UGV berbiaya rendah adalah mengintegrasikan sistem persepsi berbasis kecerdasan buatan (*Artificial Intelligence*) yang tetap berjalan secara *real-time* tanpa bergantung pada perangkat komputasi berspesifikasi tinggi.

Sebagian besar penelitian UGV *person-following* menggunakan detektor objek berbasis kotak pembatas (*bounding box*) 2D seperti YOLO atau SSD [8], [9], serta arsitektur jaringan saraf ringan berbasis MobileNet untuk efisiensi perangkat *edge* [6], [7]. Meskipun efektif untuk lokalisasi umum, pendekatan kotak pembatas 2D tidak memberikan informasi struktur sendi maupun postur tubuh manusia secara mendetail. Perkembangan metode estimasi pose tubuh manusia berbasis *deep learning* seperti DeepPose dan OpenPose membuka peluang pemanfaatan titik kunci anatomi tubuh untuk interaksi robot [4], [5]. Namun, model tersebut relatif berat untuk perangkat CPU standar.

Untuk mengatasi keterbatasan komputasi tersebut, penelitian ini menerapkan arsitektur **BlazePose** melalui kerangka kerja **MediaPipe** [1], [2]. Model ini memetakan 33 titik *landmark* tubuh secara langsung dan ringan pada CPU, sehingga memungkinkan satu sistem AI menjalankan dua tugas sekaligus: navigasi pengikut manusia (*AI untuk Kendali*) dan pemantauan postur objek (*AI untuk Surveillance*) pada platform UGV *skid-steer*.

---

## 2. Metodologi dan Perancangan Sistem

### 2.1 Arsitektur Perangkat Keras (*Hardware*)
Platform UGV dirancang menggunakan mekanisme kemudi diferensial empat roda (**skid-steer**) yang memanfaatkan perbedaan kecepatan putar motor sisi kiri dan kanan untuk melakukan gerak lurus maupun putar di tempat (*pivot*) [16], [17]. Arsitektur perangkat keras terdiri atas tiga lapisan utama:
1. **Unit Pemrosesan AI (*Companion Computer*):** Laptop/komputer yang membaca aliran video kamera dan menjalankan inferensi MediaPipe BlazePose [1], [2] dengan dukungan pustaka OpenCV [3].
2. **Unit Kendali Aktuator:** Mikrokontroler Arduino yang menerima perintah karakter melalui antarmuka Serial (115200 bps) dan menerjemahkannya menjadi sinyal PWM.
3. **Driver Motor dan Penggerak:** Dua modul *H-Bridge* arus tinggi **BTS7960** untuk menggerakkan motor DC sisi kiri dan kanan secara independen.

![Prototipe Fisik UGV Skid-Steer](images/IMG_0971.PNG)  
*Gambar 1. Prototipe fisik Unmanned Ground Vehicle (UGV) skid-steer tampak keseluruhan.*

![Rangkaian Elektronik UGV](images/IMG_0922.HEIC)  
*Gambar 2. Susunan rangkaian elektronik Arduino, driver motor BTS7960, dan sistem distribusi daya UGV.*

**Tabel 1. Pemetaan Pin Arduino ke Driver Motor BTS7960**

| Sisi Motor | Fungsi Pin BTS7960 | Pin Arduino | Keterangan |
| :--- | :--- | :---: | :--- |
| **Motor Kiri** | RPWM (Maju) | D5 (`~`) | Sinyal PWM 8-bit |
| **Motor Kiri** | LPWM (Mundur) | D6 (`~`) | Sinyal PWM 8-bit |
| **Motor Kiri** | R_EN & L_EN | D7 | Pengunci *Enable* (*Hardware Safety*) |
| **Motor Kanan** | RPWM (Maju) | D3 (`~`) | Sinyal PWM 8-bit |
| **Motor Kanan** | LPWM (Mundur) | D11 (`~`) | Sinyal PWM 8-bit |
| **Motor Kanan** | R_EN & L_EN | D8 | Pengunci *Enable* (*Hardware Safety*) |

### 2.2 Metode AI untuk Kendali Gerak (`1_AI_Kendali`)
Kendali gerak UGV mengadopsi prinsip *visual servoing* berbasis citra (*Image-Based Visual Servoing*) yang memanfaatkan fitur visual pada bidang gambar secara langsung untuk menghitung galat arah dan jarak [11]–[13]. Dari 33 titik *landmark* yang dihasilkan BlazePose pada setiap *frame* berdimensi $W \times H$, sistem mengekstraksi koordinat bahu kiri $(x_{11}, y_{11})$ dan bahu kanan $(x_{12}, y_{12})$ untuk menghitung:
* **Titik tengah horizontal target:** $c_x = \frac{x_{11} + x_{12}}{2}$
* **Galat lateral (*error* arah):** $e_x = c_x - \frac{W}{2}$
* **Lebar bahu dalam piksel (proksi jarak):** $L_{bahu} = |x_{11} - x_{12}|$

Berdasarkan nilai tersebut, sistem menetapkan perintah gerak dengan parameter *deadzone* ±65 piksel dan ambang jarak aman 170 piksel sebagaimana dirangkum pada Tabel 2.

**Tabel 2. Logika Keputusan Kendali dan Sinyal Aktuator UGV**

| Kondisi Deteksi AI | Aksi UGV | Kode Serial | Motor Kiri (PWM) | Motor Kanan (PWM) |
| :--- | :--- | :---: | :---: | :---: |
| $e_x < -65\text{ px}$ | Belok Kiri (*Pivot*) | `L` | -95 (Mundur) | +95 (Maju) |
| $e_x > +65\text{ px}$ | Belok Kanan (*Pivot*) | `R` | +95 (Maju) | -95 (Mundur) |
| $|e_x| \le 65\text{ px}$ dan $L_{bahu} < 170\text{ px}$ | Maju Mengikuti | `F` | +110 (Maju) | +110 (Maju) |
| $|e_x| \le 65\text{ px}$ dan $L_{bahu} \ge 170\text{ px}$ | Berhenti (Sudah Dekat) | `S` | 0 (`EN = LOW`) | 0 (`EN = LOW`) |
| Tidak ada manusia / Serial terputus > 500 ms | *Failsafe Stop* | `S` / *Timeout* | 0 (`EN = LOW`) | 0 (`EN = LOW`) |

Mekanisme *timeout failsafe* selama 500 ms pada *firmware* Arduino memastikan pin `EN` kedua driver BTS7960 langsung dikunci ke kondisi `LOW` apabila program Python berhenti atau koneksi kabel terlepas, sehingga mencegah UGV bergerak liar.

### 2.3 Metode AI untuk *Surveillance* (`2_AI_Surveillance`)
Pemantauan berbasis visi komputer banyak dimanfaatkan untuk mendeteksi anomali postur maupun kejadian terjatuh secara otomatis pada sistem *surveillance* [14], [15]. Modul *surveillance* pada UGV memanfaatkan koordinat vertikal ternormalisasi dari *landmark* bahu (11, 12), pinggul (23, 24), dan lutut (25, 26) untuk menghitung dua rasio utama:
$$\Delta y_{torso} = \left| y_{pinggul} - y_{bahu} \right|, \quad \Delta y_{paha} = \left| y_{lutut} - y_{pinggul} \right|$$

Klasifikasi status postur dilakukan secara berjenjang sebagai berikut:
* **`PERINGATAN: POSTUR TERJATUH / RENDAH`:** Jika $\Delta y_{torso} < 0{,}15$ atau posisi bahu turun melewati batas bawah layar ($y_{bahu} > 0{,}75$).
* **`MANUSIA TERDETEKSI (DUDUK)`:** Jika pinggul dan lutut terlihat jelas di dalam *frame* (*visibility* > 0,5) serta jarak vertikal paha memendek ($\Delta y_{paha} < 0{,}65 \times \Delta y_{torso}$).
* **`MANUSIA TERDETEKSI (BERDIRI)`:** Jika pinggul dan lutut terlihat jelas dengan proporsi kaki memanjang secara vertikal.
* **`MANUSIA TERDETEKSI (TEGAK)`:** Jika kamera berada pada jarak dekat sehingga hanya tubuh bagian atas yang terlihat dalam kondisi tegak.

Setiap kali manusia terdeteksi, sistem otomatis menyimpan tangkapan gambar bukti ke direktori `snapshots/` (`capture_YYYYMMDD_HHMMSS.jpg`) dan mencatat *timestamp*, status postur, serta lokasi file ke dalam `surveillance_log.csv` dengan jeda *cooldown* 5 detik untuk mencegah duplikasi data berlebih.

---

## 3. Hasil Pengujian dan Pembahasan

### 3.1 Pengujian Respons AI Kendali
Pengujian integrasi dilakukan dengan menggerakkan target manusia di depan kamera UGV pada jarak dan posisi lateral yang bervariasi.

**Tabel 3. Hasil Pengujian Respons Kendali UGV**

| Skenario Pengujian | Posisi Target di Kamera | Perintah Serial | Respons Fisik UGV | Status |
| :--- | :--- | :---: | :--- | :---: |
| Target bergeser ke kiri | $e_x < -65\text{ px}$ | `L` | Berputar ke kiri mengikuti target | Berhasil |
| Target bergeser ke kanan | $e_x > +65\text{ px}$ | `R` | Berputar ke kanan mengikuti target | Berhasil |
| Target menjauh di tengah | $|e_x| \le 65\text{ px}$, $L_{bahu} < 170$ | `F` | Bergerak maju mendekati target | Berhasil |
| Target berhenti dekat kamera | $|e_x| \le 65\text{ px}$, $L_{bahu} \ge 170$ | `S` | Berhenti stabil, motor terkunci (`EN = LOW`) | Berhasil |
| Target keluar dari *frame* | Tidak terdeteksi | `S` | Berhenti otomatis dalam < 0,5 detik | Berhasil |

![Pengujian AI Kendali UGV](images/IMG_0989.PNG)  
*Gambar 3. Dokumentasi pengujian sistem kendali gerak UGV berbasis MediaPipe BlazePose.*

Penerapan *deadzone* ±65 piksel terbukti efektif meredam gerak osilasi kiri-kanan (*jitter*) ketika target berdiri diam di tengah pandangan kamera. Selain itu, penggunaan pin `EN` pada BTS7960 memastikan roda tidak mengalami *drift* saat kondisi berhenti.

### 3.2 Pengujian Modul AI *Surveillance*
Pengujian *surveillance* menunjukkan bahwa skrip `ai_surveillance.py` mampu memetakan kerangka tubuh (*skeleton*) secara *real-time* di CPU tanpa memerlukan GPU eksternal. Sistem berhasil membedakan postur normal dengan kondisi rendah/terjatuh, menyimpan citra bukti otomatis ke folder `2_AI_Surveillance/snapshots/`, serta mencatat seluruh entri secara berurutan pada `2_AI_Surveillance/surveillance_log.csv`.

![Hasil Deteksi AI Surveillance Normal](../2_AI_Surveillance/snapshots/capture_20261222_220429.jpg)  
*Gambar 4. Hasil tangkapan otomatis AI Surveillance pada kondisi postur normal (tegak/duduk/berdiri).*

![Hasil Deteksi AI Surveillance Peringatan](../2_AI_Surveillance/snapshots/capture_20261222_220439.jpg)  
*Gambar 5. Hasil tangkapan otomatis AI Surveillance saat mendeteksi postur rendah/peringatan.*

---

## 4. Kesimpulan dan Saran Pengembangan
Sistem kendali otonom dan *surveillance* pada UGV *skid-steer* berbasis **MediaPipe BlazePose**, Arduino, dan driver motor BTS7960 telah berhasil dirancang dan diimplementasikan. Satu model AI ringan terbukti mampu menjalankan fungsi navigasi pengikut manusia sekaligus pemantauan postur dan pencatatan bukti otomatis secara *real-time* pada perangkat CPU standar, dilengkapi perlindungan *failsafe* 500 ms.

Untuk pengembangan tahap selanjutnya, sistem dapat ditingkatkan dengan menerapkan kendali PID proporsional agar transisi kecepatan motor lebih halus, serta mengintegrasikan *flight/rover controller* berbasis **Pixhawk** dan kerangka kerja **PX4 / ArduRover** guna mendukung navigasi *waypoint* GPS untuk operasi patroli luar ruangan (*outdoor*) [19], [20].

---

## Daftar Pustaka
1. V. Bazarevsky, I. Grishchenko, K. Raveendran, T. Zhu, F. Zhang, and M. Grundmann, "BlazePose: On-device Real-time Body Pose Tracking," *arXiv preprint arXiv:2006.10204*, 2020.
2. C. Lugaresi *et al.*, "MediaPipe: A Framework for Building Perception Pipelines," *arXiv preprint arXiv:1906.08172*, 2019.
3. G. Bradski, "The OpenCV Library," *Dr. Dobb's Journal of Software Tools*, 2000.
4. Z. Cao, G. Hidalgo, T. Simon, S.-E. Wei, and Y. Sheikh, "OpenPose: Realtime Multi-Person 2D Pose Estimation using Part Affinity Fields," *IEEE Transactions on Pattern Analysis and Machine Intelligence*, vol. 43, no. 1, pp. 172–186, Jan. 2021.
5. A. Toshev and C. Szegedy, "DeepPose: Human Pose Estimation via Deep Neural Networks," in *Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)*, 2014, pp. 1653–1660.
6. A. G. Howard *et al.*, "MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications," *arXiv preprint arXiv:1704.04861*, 2017.
7. M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, and L.-C. Chen, "MobileNetV2: Inverted Residuals and Linear Bottlenecks," in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, 2018, pp. 4510–4520.
8. J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You Only Look Once: Unified, Real-Time Object Detection," in *Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)*, 2016, pp. 779–788.
9. W. Liu *et al.*, "SSD: Single Shot MultiBox Detector," in *Proc. European Conf. Computer Vision (ECCV)*, 2016, pp. 21–37.
10. M. J. Islam, J. Hong, and J. Sattar, "Person-following by autonomous robots: A categorical overview," *The International Journal of Robotics Research*, vol. 38, no. 14, pp. 1581–1618, 2019.
11. F. Chaumette and S. Hutchinson, "Visual servo control. I. Basic approaches," *IEEE Robotics & Automation Magazine*, vol. 13, no. 4, pp. 82–90, Dec. 2006.
12. F. Chaumette and S. Hutchinson, "Visual servo control. II. Advanced approaches," *IEEE Robotics & Automation Magazine*, vol. 14, no. 1, pp. 109–118, Mar. 2007.
13. S. Hutchinson, G. D. Hager, and P. I. Corke, "A tutorial on visual servo control," *IEEE Transactions on Robotics and Automation*, vol. 12, no. 5, pp. 651–670, Oct. 1996.
14. M. Mubashir, L. Shao, and L. Seed, "A survey on fall detection: Principles and approaches," *Neurocomputing*, vol. 100, pp. 144–152, Jan. 2013.
15. C. Rougier, J. Meunier, A. St-Arnaud, and J. Rousseau, "Robust Video Surveillance for Fall Detection Based on Human Shape Deformation," *IEEE Transactions on Circuits and Systems for Video Technology*, vol. 21, no. 5, pp. 611–622, May 2011.
16. K. Kozłowski and D. Pazderski, "Modeling and control of a 4-wheel skid-steering mobile robot," *International Journal of Applied Mathematics and Computer Science*, vol. 14, no. 4, pp. 477–496, 2004.
17. L. Caracciolo, A. De Luca, and S. Iannitti, "Trajectory tracking control of a four-wheel differentially driven mobile robot," in *Proc. IEEE Int. Conf. Robotics and Automation (ICRA)*, 1999, pp. 2632–2638.
18. R. Siegwart, I. R. Nourbakhsh, and D. Scaramuzza, *Introduction to Autonomous Mobile Robots*, 2nd ed. Cambridge, MA, USA: MIT Press, 2011.
19. L. Meier, P. Tanskanen, F. Fraundorfer, and M. Pollefeys, "PIXHAWK: A system for autonomous flight using onboard computer vision," in *Proc. IEEE Int. Conf. Robotics and Automation (ICRA)*, 2011, pp. 2992–2997.
20. L. Meier, D. Honegger, and M. Pollefeys, "PX4: A node-based multithreaded open source robotics framework for deeply embedded platforms," in *Proc. IEEE Int. Conf. Robotics and Automation (ICRA)*, 2015, pp. 6235–6240.
