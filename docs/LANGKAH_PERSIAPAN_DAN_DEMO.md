# Langkah Persiapan dan Demonstrasi Project

Dokumen ini berisi urutan kerja untuk menyiapkan project pada komputer Windows menggunakan VS Code, menjalankan pengujian, mengaktifkan provider LLM bila tersedia, dan melaksanakan demonstrasi.

Repository: https://github.com/Fariz0431/asisten-analisis-plts-on-grid-04231031

## 1. Persiapan awal

Pastikan perangkat telah memiliki:
- Git.
- Python 3.10 atau lebih baru (panduan ini menggunakan Python 3.11).
- Visual Studio Code.
- Koneksi internet untuk memasang dependensi.
- Browser untuk membuka Streamlit.

### Jika folder project sudah ada di komputer

1. Buka folder project di VS Code.
2. Buka menu Terminal → New Terminal.
3. Pastikan terminal berada pada direktori utama repository.
4. Jalankan:

~~~powershell
git pull origin main
git log -1 --oneline
~~~

Pastikan commit lokal sudah memuat pembaruan terbaru dari branch main.

### Jika folder project belum ada

Jalankan:

~~~powershell
git clone https://github.com/Fariz0431/asisten-analisis-plts-on-grid-04231031.git
cd asisten-analisis-plts-on-grid-04231031
~~~

Kemudian buka folder tersebut di VS Code.

## 2. Membuat virtual environment

Dari terminal PowerShell pada direktori utama project, jalankan:

~~~powershell
py -3.11 -m venv .venv
~~~

Aktifkan virtual environment:

~~~powershell
.\.venv\Scripts\Activate.ps1
~~~

Jika PowerShell menolak eksekusi script karena Execution Policy, izinkan hanya untuk sesi terminal saat ini:

~~~powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
~~~

Apabila berhasil, awalan terminal akan menampilkan (.venv).

## 3. Memasang dependensi

Dengan virtual environment aktif, jalankan:

~~~powershell
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
~~~

File requirements-dev.txt juga memasang requirements utama aplikasi.

## 4. Membuat konfigurasi lokal

Jika file .env belum tersedia, salin template:

~~~powershell
Copy-Item .env.example .env
~~~

Jangan menjalankan perintah salin tersebut untuk menimpa konfigurasi .env yang sudah ada.

Buka file .env di VS Code. Konfigurasi retrieval yang disarankan:

~~~dotenv
RETRIEVAL_METHOD=hybrid
RETRIEVAL_TOP_K=4
RETRIEVAL_THRESHOLD=0.12
CHUNK_SIZE=1100
CHUNK_OVERLAP=160
~~~

Untuk menggunakan Tool-Calling Agent dengan provider LLM, lengkapi variabel berikut menggunakan kredensial dan nama model dari provider yang dipilih:

~~~dotenv
LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=gpt-5.6-terra
LLM_TIMEOUT_SECONDS=45
~~~

Catatan:
- Jangan menaruh API key di source code, chat, README, screenshot, atau commit Git.
- Jangan mengunggah file .env ke repository.
- LLM_BASE_URL dapat dibiarkan kosong bila SDK/provider menggunakan endpoint default.
- Nama model harus benar-benar tersedia dan mendukung function calling/tool calling.
- Jangan menganggap Agent aktif hanya karena API key dan nama model telah diisi. Lakukan smoke test pada langkah 7.
- Tanpa konfigurasi LLM yang valid, aplikasi tetap dapat digunakan dalam mode retrieval-only dan kalkulator manual.

## 5. Aktivasi LLM provider

Untuk mengaktifkan Agent otomatis, ikuti [Panduan Aktivasi LLM](PANDUAN_AKTIVASI_LLM.md). Ringkasnya, isi `LLM_API_KEY` dan `LLM_MODEL=gpt-5.6-terra` pada file `.env` lokal, biarkan `LLM_BASE_URL` kosong untuk OpenAI API, lalu jalankan `python scripts/smoke_test_provider.py`.

Kunci API tidak boleh diunggah ke GitHub atau dibagikan. Penggunaan API ditagihkan terpisah dari langganan ChatGPT.

## 6. Pemeriksaan kode dan unit test

Jalankan kompilasi modul:

~~~powershell
python -m compileall -q app.py plts_assistant scripts tests
~~~

Jika tidak muncul pesan error, proses kompilasi berhasil.

Selanjutnya jalankan unit dan integration test:

~~~powershell
python -m pytest -q
~~~

Catat hasil yang ditampilkan. Pada CI repository terakhir, 34 test lulus pada masing-masing Python 3.10, 3.11, dan 3.12. Hasil tersebut adalah bukti CI, bukan pengganti pengujian lokal.

## 7. Menjalankan evaluasi retrieval

Jalankan:

~~~powershell
python scripts/run_evaluasi_minggu_09.py
~~~

Skrip membandingkan TF-IDF baseline dan Hybrid pada 20 pertanyaan yang sama. Hasil akan dibuat di:

- outputs/retrieval_evaluation_minggu_09.csv
- outputs/retrieval_evaluation_minggu_09.json

Periksa hasil CSV/JSON. Metrik retrieval mengukur kemunculan dokumen target, bukan akurasi jawaban generatif atau keberhasilan diagnosis gangguan.

Hasil evaluasi CI yang tercatat:
- TF-IDF: target-document coverage 22/24 atau 91,67%; question hit rate 18/20 atau 90%.
- Hybrid: target-document coverage 24/24 atau 100%; question hit rate 19/20 atau 95%.
- Pemeriksaan pertanyaan negatif: 1 dari 1 ditolak oleh kedua metode.

Hasil ini berlaku pada kumpulan pertanyaan proyek, bukan jaminan kinerja pada semua pertanyaan.

## 8. Menguji provider LLM sungguhan

Langkah ini hanya dilakukan setelah konfigurasi provider pada file .env dilengkapi.

Jalankan:

~~~powershell
python scripts/smoke_test_provider.py
~~~

Skrip menguji:
1. Pemanggilan kalkulator CUF melalui function calling.
2. Pemanggilan pencarian Knowledge Base melalui function calling.

Hasil yang diharapkan adalah kedua pemeriksaan berstatus LULUS dan skrip menampilkan UJI PROVIDER BERHASIL.

Jika gagal:
- Periksa API key dan nama model.
- Periksa endpoint/base URL.
- Pastikan model/provider mendukung function calling.
- Periksa ketersediaan layanan dan kuota provider.
- Jangan menampilkan atau menyalin API key ke log publik.

Apabila provider belum tersedia, lanjutkan demonstrasi retrieval-only dan kalkulator manual. Jelaskan dengan jujur bahwa pemanggilan Agent melalui provider nyata belum tervalidasi.

## 9. Menjalankan aplikasi

Dari terminal dengan virtual environment aktif:

~~~powershell
streamlit run app.py
~~~

Buka alamat lokal yang ditampilkan Streamlit pada browser, biasanya:

~~~text
http://localhost:8501
~~~

Periksa sidebar:
- Retrieval aktif: HYBRID.
- Dense backend: LSA atau fallback yang ditampilkan aplikasi.
- Top-k: 4.
- Threshold: 0.12.
- Dokumen Knowledge Base: 8.
- Jumlah chunk ditampilkan oleh aplikasi.
- Status LLM sesuai konfigurasi dan inisialisasi klien.

## 10. Urutan demonstrasi aplikasi

### Demo 1 — Kalkulasi CUF

Pada tab Asisten & Agent, klik tombol Demo CUF.

Pertanyaan dan input:
- Energi aktual = 720 kWh.
- Kapasitas terpasang = 10 kW.
- Periode = 720 jam.

Rumus:

~~~text
CUF = E_actual / (P_installed × t) × 100%
CUF = 720 / (10 × 720) × 100%
CUF = 10%
~~~

Jika Agent/provider aktif, periksa bahwa tool calculate_cuf dipanggil. Nilai numerik dihitung oleh fungsi Python.

### Demo 2 — Pertanyaan gabungan PR dan retrieval

Pada tab Asisten & Agent, klik tombol Demo gabungan.

Input:
- E_Grid = 900 kWh.
- GlobInc = 150 kWh/m².
- Pnom PV = 10 kWp.

Rumus sesuai kalkulator:

~~~text
PR = E_Grid / (GlobInc × Pnom PV) × 100%
PR = 900 / (150 × 10) × 100%
PR = 60%
~~~

Jika Agent/provider aktif, periksa pemanggilan:
- search_knowledge_base.
- calculate_performance_ratio.

Tunjukkan hasil perhitungan dan dokumen yang ditemukan. Pastikan sumber memang relevan sebelum menjelaskan isi dokumen.

### Demo 3 — Pertanyaan di luar Knowledge Base

Pada tab Asisten & Agent, klik tombol Demo batasan.

Contoh pertanyaan: apakah sistem dapat memastikan penyebab kode alarm inverter A999?

Sistem tidak boleh mengarang arti kode tersebut. Jika kode/model spesifik tidak ditemukan di Knowledge Base, tunjukkan status informasi tidak ditemukan atau data belum cukup.

### Demo 4 — Kalkulator manual

Buka tab Kalkulator PLTS. Tunjukkan tiga pilihan:
- Performance Ratio (PR).
- Capacity Utilization Factor (CUF).
- Selisih energi.

Jelaskan bahwa seluruh nilai dimasukkan oleh pengguna dan dihitung melalui fungsi Python, bukan dibaca langsung dari inverter.

### Demo 5 — Knowledge Base dan arsitektur

Buka tab Knowledge Base untuk menunjukkan delapan dokumen yang dimuat.

Buka tab Tentang Sistem untuk menjelaskan alur:
1. Pertanyaan pengguna diterima.
2. Tool-Calling Agent memilih tool.
3. Search tool mengambil potongan dokumen atau calculator tool menghitung nilai.
4. Hasil tool dikembalikan ke Agent.
5. Jawaban dan sumber ditampilkan pada aplikasi.

Jelaskan bahwa metode default adalah Hybrid BM25 + dense LSA + RRF, sedangkan TF-IDF dipertahankan sebagai baseline.

## 11. Batasan yang harus dijelaskan saat presentasi

- Sistem merupakan prototype untuk analisis awal, bukan diagnosis gangguan definitif.
- Sistem belum mengambil data secara langsung dari inverter, logger, atau SCADA.
- Sistem belum menjalankan pemantauan real-time atau kendali perangkat.
- Knowledge Base awal berisi enam catatan ringkas artikel dan dua catatan dokumentasi PVsyst.
- Ringkasan artikel perlu diperiksa terhadap artikel asli sebelum digunakan sebagai sitasi akademik.
- Dense LSA bukan transformer sentence embedding.
- Target-document coverage retrieval tidak sama dengan akurasi jawaban AI.
- Hasil perhitungan bergantung pada ketepatan nilai, satuan, dan periode input.

## 12. Checklist sebelum presentasi

- [ ] Repository lokal sudah diperbarui dari branch main.
- [ ] Virtual environment aktif.
- [ ] Dependensi sudah terpasang.
- [ ] File .env tersedia dan API key tidak dibagikan.
- [ ] RETRIEVAL_METHOD diatur menjadi hybrid.
- [ ] Kompilasi modul berhasil.
- [ ] Unit dan integration test lokal berhasil.
- [ ] Evaluasi TF-IDF dan Hybrid sudah dijalankan dan diperiksa.
- [ ] Smoke test provider berhasil, atau mode retrieval-only sudah disiapkan.
- [ ] Streamlit dapat dibuka melalui browser.
- [ ] Demo CUF berhasil dicoba.
- [ ] Demo gabungan PR dan retrieval berhasil dicoba.
- [ ] Demo pertanyaan di luar Knowledge Base berhasil dicoba.
- [ ] Tab Kalkulator, Knowledge Base, dan Tentang Sistem sudah diperiksa.
- [ ] Penjelasan batasan aplikasi sudah dipahami.

## 13. Menghentikan aplikasi

Untuk menghentikan Streamlit, kembali ke terminal yang menjalankan aplikasi dan tekan:

~~~text
Ctrl + C
~~~

Untuk keluar dari virtual environment:

~~~powershell
deactivate
~~~

## Dokumen pendamping

- docs/PANDUAN_DEMO_FINAL.md — ringkasan urutan demonstrasi.
- docs/TANYA_JAWAB_DEMO.md — bahan jawaban untuk pertanyaan dosen/penguji.
- docs/ARSITEKTUR_AGENT_TOOL_CALLING.md — arsitektur Tool-Calling Agent.
- docs/HASIL_EVALUASI_RETRIEVAL.md — hasil perbandingan retrieval.
- docs/STATUS_PENGEMBANGAN_FINAL.md — status implementasi dan validasi.
