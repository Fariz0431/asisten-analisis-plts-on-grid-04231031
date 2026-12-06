# Panduan Demo Final — Asisten Analisis PLTS On-Grid

## Tujuan
Memperlihatkan Agent memilih tools, mengambil informasi dari Knowledge Base, menjalankan kalkulasi deterministik dengan Python, dan menampilkan sumber serta batasan.

## Persiapan
1. Sinkronkan branch main pada komputer.
2. Buat virtual environment, lalu pasang requirements.txt dan requirements-dev.txt.
3. Salin .env.example menjadi .env.
4. Atur RETRIEVAL_METHOD=hybrid.
5. Untuk Agent nyata, isi API key, model, dan base URL provider function-calling pada .env lokal. Jangan tampilkan atau commit file tersebut.
6. Jalankan python -m pytest -q.
7. Jalankan python scripts/run_evaluasi_minggu_09.py dan tinjau CSV/JSON.
8. Jalankan python scripts/smoke_test_provider.py.
9. Jalankan streamlit run app.py.

Jika provider tidak tersedia, tunjukkan retrieval-only dan kalkulator manual. Jangan menyebut Tool-Calling Agent telah teruji dengan provider nyata jika smoke test belum lulus.

## Urutan demo

### Demo 1 — CUF
Klik tombol Demo CUF atau masukkan:
- Energi aktual: 720 kWh
- Kapasitas terpasang: 10 kW
- Durasi: 720 jam

Hasil yang diharapkan: CUF 10%. Pada Agent aktif, tool yang diharapkan adalah calculate_cuf. Nilai dihitung oleh Python.

### Demo 2 — PR dan retrieval
Gunakan data uji:
- E_Grid: 900 kWh
- GlobInc: 150 kWh/m²
- Pnom PV: 10 kWp

Hasil kalkulator: PR 60%. Agent diharapkan memanggil search_knowledge_base untuk mengembalikan konteks PR, serta calculate_performance_ratio untuk menghitung nilai.

### Demo 3 — Pertanyaan di luar Knowledge Base
Tanyakan arti kode alarm inverter A999. Sistem harus menghindari interpretasi kode spesifik jika kode tersebut tidak tersedia pada dokumen.

### Demo 4 — Bandingkan retrieval
TF-IDF adalah baseline leksikal. Hybrid menggabungkan BM25, dense latent semantic representation LSA, dan RRF. Tampilkan hasil evaluasi 20 pertanyaan yang sama dan jelaskan bahwa cakupan dokumen target tidak sama dengan akurasi jawaban.

## Penjelasan arsitektur
Pertanyaan masuk ke Tool-Calling Agent. Model memilih tool. Tool retrieval mencari chunk dokumen, sedangkan tool kalkulator menjalankan formula Python. Hasil tool dikembalikan ke model untuk menyusun jawaban. Sistem menampilkan sumber, status, hasil hitung, dan batasan.

## Hal yang perlu dijelaskan
- Retrieval default: Hybrid BM25 + dense LSA + RRF; TF-IDF tersedia sebagai baseline.
- LLM mengatur pemilihan tool dan menyusun penjelasan; formula numerik dihitung Python.
- Knowledge Base terdiri atas enam catatan ringkas artikel dan dua catatan dokumentasi PVsyst.
- Sistem belum menarik data inverter/SCADA, tidak bekerja real-time, dan tidak mengendalikan perangkat.
- Sistem tidak menetapkan akar gangguan atau diagnosis final.
- Keberhasilan pemanggilan provider bergantung pada endpoint, model, konfigurasi, dan dukungan function calling.

## Kondisi demo dan mitigasi
| Kondisi | Tindakan |
|---|---|
| Provider tersedia dan smoke test lulus | Demo Agent lengkap |
| Provider gagal atau kuota habis | Demo retrieval-only dan kalkulator; jelaskan keterbatasannya |
| Sumber tidak ditemukan | Tampilkan abstention, jangan memaksakan jawaban |
| Sumber kurang relevan | Buka sumber asli dan jelaskan bahwa skor retrieval bukan bukti kebenaran |


## Hasil evaluasi awal untuk slide

Pada 20 pertanyaan uji, Hybrid mencapai target-document coverage 100% (24/24) dan question hit rate 95% (19/20). TF-IDF mencapai target-document coverage 91,67% (22/24) dan question hit rate 90% (18/20). Kedua metode menolak satu pertanyaan negatif dengan benar. Nyatakan bahwa hasil ini berlaku untuk dataset uji proyek dan bukan akurasi jawaban generatif. Rincian ada di docs/HASIL_EVALUASI_RETRIEVAL.md.


Lihat juga dokumen docs/TANYA_JAWAB_DEMO.md untuk jawaban singkat atas pertanyaan dosen/penguji.
