# Hybrid Retrieval — Implementasi dan Protokol Evaluasi

## Status
Hybrid Retrieval telah diimplementasikan sebagai metode default aplikasi. TF-IDF tetap tersedia sebagai baseline pembanding dan dapat dipilih melalui konfigurasi.

## Arsitektur

1. BM25 memberi peringkat berdasarkan kemunculan istilah dengan pembobotan frekuensi dan panjang dokumen.
2. Dense LSA memetakan matriks TF-IDF ke representasi vektor laten berdimensi lebih rendah menggunakan TruncatedSVD.
3. Reciprocal Rank Fusion (RRF) menggabungkan peringkat BM25 dan Dense LSA. Skor dinormalisasi pada rentang 0–1.
4. Hasil akhir dibatasi oleh top-k dan threshold.

Dense LSA merupakan dense latent semantic representation berbasis dekomposisi matriks, bukan transformer sentence embedding. Metode ini dipilih agar prototype dapat dijalankan tanpa mengunduh model neural eksternal. Pada korpus kecil yang tidak memenuhi syarat proyeksi, sistem memakai dense TF-IDF sebagai fallback dan menampilkan backend aktif pada sidebar.

## Konfigurasi
Atur di file .env:
- RETRIEVAL_METHOD=hybrid untuk metode gabungan.
- RETRIEVAL_METHOD=tfidf untuk baseline.
- RETRIEVAL_TOP_K dan RETRIEVAL_THRESHOLD untuk jumlah hasil dan ambang skor.

Aplikasi perlu dimulai ulang setelah perubahan konfigurasi.

## Evaluasi
Jalankan:
~~~bash
python scripts/run_evaluasi_minggu_09.py
~~~

Skrip membandingkan dua metode pada 20 pertanyaan yang sama. Hasil CSV dan JSON memuat target-document coverage, question hit rate, dan pemeriksaan negative query.

## Batas interpretasi
- Skor cosine similarity TF-IDF dan skor RRF Hybrid memiliki makna berbeda dan tidak boleh dibandingkan langsung sebagai ukuran kualitas.
- Target-document coverage tidak sama dengan akurasi jawaban generatif.
- Precision@k dan penilaian relevansi perlu dilengkapi melalui review manual.
- Tidak boleh menyatakan Hybrid lebih baik sebelum hasil evaluasi aktual mendukungnya.
- Dense LSA bukan sentence embedding neural; pemakaian model embedding multilingual dapat menjadi eksperimen berikutnya bila lisensi, perangkat, dan sumber daya komputasi tersedia.
