# Tanya Jawab Demo — Asisten Analisis Kinerja dan Gangguan PLTS On-Grid

## 1. Apa fungsi utama aplikasi?
Aplikasi membantu analisis awal kinerja dan gangguan PLTS On-Grid melalui pencarian dokumen teknis dan kalkulasi parameter. Hasilnya merupakan bahan pemeriksaan awal, bukan diagnosis akhir.

## 2. Apa perbedaan RAG dan Agent pada proyek ini?
RAG mengambil potongan dokumen yang relevan sebagai konteks jawaban. Agent menambahkan kemampuan memilih tindakan atau tool. Pada proyek ini, Agent memilih pencarian Knowledge Base, kalkulator PR, kalkulator CUF, atau kalkulator selisih energi.

## 3. Bagaimana Agent memanggil kalkulator?
LLM menentukan tool dan parameter dari pertanyaan. Fungsi Python menerima parameter, memvalidasi nilai, lalu menghitung hasil secara deterministik. Model tidak menjadi pihak yang melakukan aritmetika utama.

## 4. Retrieval apa yang digunakan?
Metode default adalah Hybrid Retrieval yang menggabungkan BM25, dense latent semantic representation berbasis LSA, dan Reciprocal Rank Fusion (RRF). TF-IDF + cosine similarity dipertahankan sebagai baseline.

## 5. Apa itu BM25?
BM25 merupakan metode pencarian leksikal yang memberi skor berdasarkan frekuensi istilah pada dokumen, kelangkaan istilah di korpus, dan panjang dokumen.

## 6. Apa itu Dense LSA dan apakah sama dengan embedding neural?
Dense LSA membentuk representasi vektor laten dari matriks TF-IDF menggunakan TruncatedSVD. Hasilnya berupa vektor dense untuk pencocokan kemiripan. Metode ini bukan transformer sentence embedding atau model embedding neural.

## 7. Apa fungsi RRF?
RRF menggabungkan peringkat dari BM25 dan Dense LSA. Penggabungan dilakukan berdasarkan posisi dokumen pada masing-masing ranking, sehingga skala skor asli dari dua metode tidak harus disamakan.

## 8. Mengapa TF-IDF tetap dipertahankan?
TF-IDF menjadi baseline agar hasil Hybrid dapat dibandingkan pada pertanyaan dan Knowledge Base yang sama. Perbandingan membantu melihat apakah metode gabungan meningkatkan cakupan dokumen target.

## 9. Apa arti hasil evaluasi proyek?
Pada 20 pertanyaan, Hybrid mencapai target-document coverage 100% (24/24) dan question hit rate 95% (19/20). TF-IDF mencapai 91,67% (22/24) dan 90% (18/20). Ini adalah hasil retrieval pada dataset proyek, bukan akurasi jawaban LLM. Hanya ada satu pertanyaan negatif pada evaluasi ini, sehingga hasil abstain masih perlu diuji lebih luas.

## 10. Apakah aplikasi dapat memastikan sumber gangguan?
Tidak. Sistem hanya memberikan kemungkinan yang dapat diperiksa berdasarkan dokumen yang tersedia. Diagnosis harus dilakukan melalui data lapangan, manual peralatan yang sesuai, dan pemeriksaan oleh personel berwenang.

## 11. Apakah aplikasi membaca inverter secara langsung?
Belum. Aplikasi belum mengambil data logger, inverter, atau SCADA secara otomatis dan belum melakukan pemantauan real-time.

## 12. Bagaimana jika API provider tidak tersedia?
Aplikasi tetap dapat menampilkan kandidat dokumen melalui retrieval-only dan kalkulasi manual melalui tab Kalkulator PLTS. Mode ini tidak melakukan pemanggilan tool otomatis oleh LLM.

## 13. Apakah semua sumber pada Knowledge Base sudah berupa artikel lengkap?
Belum. Enam dokumen pertama adalah catatan ringkas artikel, sedangkan dua dokumen lain merupakan catatan dokumentasi teknis PVsyst. Artikel asli harus diperiksa sebelum informasi digunakan sebagai sitasi akademik.

## 14. Bagaimana menjelaskan keterbatasan sistem?
Sistem merupakan prototype pendukung keputusan awal. Kualitasnya bergantung pada kelengkapan Knowledge Base, relevansi retrieval, ketepatan data input, dan provider LLM yang digunakan. Sistem tidak menggantikan engineer atau prosedur inspeksi lapangan.
