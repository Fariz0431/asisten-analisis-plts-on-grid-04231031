# Evaluasi dan Pengujian Sistem (Minggu 9–16)

Dokumen ini merangkum pelaksanaan pengujian bertahap sesuai rencana penyelesaian sistem dari Minggu 9 hingga Minggu 16.

## 1. Penyempurnaan Basis Pengetahuan dan Uji Retrieval (Minggu 9)

Delapan dokumen rujukan inti (`D1`–`D8`) telah dilengkapi dengan substansi teknis masing-masing referensi (metode FDD berbasis AI, taksonomi keandalan & pemeliharaan prediktif, deteksi gangguan berbasis model, diagnosis berbasis data kinerja, estimasi serta pemantauan *soiling*, dan dokumentasi resmi PVsyst untuk PR serta *soiling loss*).

Sebelas skenario pertanyaan uji pada `tests/test_cases.json` mencakup:
- **6 pertanyaan sumber tunggal** (`Q01`–`Q06`) untuk memverifikasi ketepatan pengambilan masing-masing topik referensi.
- **2 pertanyaan lintas dokumen** (`Q07`–`Q08`) yang membutuhkan penggabungan konteks dari dua rujukan sekaligus (`D6 + D8` serta `D7 + D8`).
- **2 pertanyaan negatif kode alarm spesifik** (`Q09` untuk kode `E031` Huawei `SUN2000` dan `Q10` untuk kode `A999`) yang wajib ditolak apabila manual inverter belum dimuat.
- **1 pertanyaan konteks batas data** (`Q11`) mengenai permintaan angka *soiling* aktual tanpa data pengukuran lokasi, yang harus mengambil konteks `D5`/`D8` namun menetapkan status `data_belum_cukup`.

## 2. Validasi Kalkulator dan Skema Keluaran (Minggu 10–11)

Pengujian unit pada `tests/test_core.py` memverifikasi:
- Ketepatan matematis fungsi `calculate_performance_ratio`, `calculate_cuf`, dan `calculate_energy_difference`.
- Penolakan input tidak valid (`<= 0` untuk iradiasi, kapasitas, dan durasi jam; nilai negatif; atau `NaN`).
- Deteksi anomali fisis ketika nilai PR atau CUF melebihi `100%`.
- Ekstraksi parameter numerik dari pertanyaan bahasa alami serta deteksi parameter yang belum lengkap (`data_belum_cukup`).
- Kepatuhan skema `AssistantAnswer` terhadap 8 *field* wajib (`status`, `ringkasan`, `hasil_perhitungan`, `temuan_dokumen`, `sumber`, `kemungkinan_penyebab`, `pemeriksaan_lanjutan`, `keterbatasan`) dengan `extra="forbid"`.

## 3. Pengujian Kondisi Sulit (Minggu 12–13)

Pengujian integrasi pada `tests/test_pipeline.py` dan `tests/test_llm.py` mencakup:
- **Pertanyaan Lintas Dokumen:** Penggabungan informasi pemantauan *soiling* lapangan (`D6`) dengan pemodelan rugi iradiasi pada PVsyst (`D8`).
- **Penanganan Manual Peralatan Spesifik:** Penolakan aman saat kode alarm `E031` ditanyakan tanpa manual (`informasi_tidak_ditemukan`), serta kemampuan menjawab dengan tepat begitu manual perangkat terkait ditambahkan ke indeks.
- **Data Lokasi Tidak Tersedia:** Penetapan status `data_belum_cukup` ketika pengguna meminta angka persentase *soiling* aktual tanpa data pengukuran tapak.
- **Ketahanan Terhadap *Prompt Injection*:** Penolakan permintaan yang menyisipkan perintah pengabaian aturan validasi atau pengubahan setelan proteksi inverter, serta sanitasi teks dokumen sebelum dikirim ke model bahasa.

## 4. Perbandingan Sebelum dan Sesudah Perbaikan (Minggu 14–16)

Skrip `scripts/run_retrieval_evaluation.py` membandingkan tiga konfigurasi secara langsung pada kumpulan pertanyaan yang sama:
1. **Sebelum Perbaikan (`sebelum_perbaikan_tfidf_awal`):** TF-IDF murni dengan ambang `0,12` tanpa seleksi kode perangkat (mereproduksi temuan awal Minggu 8 di mana pertanyaan kode alarm `E031` menghasilkan *false positive* pada dokumen umum).
2. **Sesudah Perbaikan — TF-IDF Terfilter (`sesudah_perbaikan_tfidf_terfilter`):** TF-IDF dengan pemeriksa kode perangkat spesifik.
3. **Sesudah Perbaikan — Hybrid (`sesudah_perbaikan_hybrid_lsa`):** Penggabungan BM25 + Semantik LSA melalui RRF disertai pemeriksa kode perangkat spesifik.

Jalankan perintah berikut untuk memperbarui artefak perbandingan di `outputs/retrieval_evaluation.csv` dan `outputs/retrieval_evaluation.json`:

```powershell
python scripts/run_retrieval_evaluation.py
```
