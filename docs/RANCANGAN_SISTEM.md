# Rancangan Sistem — Asisten Analisis Kinerja dan Gangguan PLTS On-Grid

## 1. Latar Belakang Persoalan

Penurunan produksi energi pada sistem PLTS *On-Grid* dapat dipicu oleh beragam faktor, mulai dari pengotoran permukaan modul (*soiling*), bayangan parsial, kenaikan suhu kerja sel, degradasi komponen DC, hingga pembatasan daya atau gangguan pada inverter. Dalam praktik pemeliharaan maupun kegiatan studi mahasiswa Teknik Elektro, proses penelusuran penyebab penurunan kinerja sering memerlukan pemeriksaan data monitoring, perhitungan ulang indikator kinerja, serta pembacaan literatur atau manual peralatan secara terpisah.

Sistem ini dirancang untuk mengintegrasikan penelusuran rujukan teknis berbasis *Retrieval-Augmented Generation* (RAG) dengan kalkulator parameter kinerja PLTS berbasis Python yang dapat diverifikasi secara matematis.

## 2. Alur Kerja Sistem

```text
[A. Persiapan Basis Pengetahuan]
Dokumen Teknis (D1-D8 & Manual PDF/MD/TXT)
        │
        ▼
Ekstraksi Teks, Metadata, & Chunking (maks. 1.100 karakter, overlap 160)
        │
        ▼
Indeks Pencarian (Baseline TF-IDF & Hybrid BM25 + Semantik LSA)

[B. Proses Saat Pengguna Bertanya]
Input Pengguna (Pertanyaan Teknis + Data Pengukuran PLTS Opsional)
        │
        ▼
Validasi Input & Pemeriksaan Keamanan Instruksi
        │
        ▼
Retrieval Dokumen + Seleksi Kecocokan Kode Perangkat
        │
   ┌────┴─────────────────────┐
   │ Sumber Tidak Ditemukan   │ Sumber Relevan Tersedia
   ▼                          ▼
Status:                    Kalkulator Python (PR, CUF, Selisih Energi)
informasi_tidak_ditemukan     │
atau data_belum_cukup         ▼
   │                       Penyusunan Penjelasan (Model Generatif / Sintesis Rujukan)
   │                          │
   │                          ▼
   │                       Validasi Pydantic (Skema JSON 8 Field & Kecocokan ID Chunk)
   └────────────┬─────────────┘
                ▼
     Output Sistem Terstruktur
```

## 3. Komponen Utama

| Komponen | Peran Teknis |
|---|---|
| `documents.py` | Membaca teks Markdown, TXT, dan PDF; mengekstrak metadata (`DOC_ID`, judul, URL, nomor halaman); serta membagi dokumen menjadi *chunk*. |
| `retrieval.py` | Menjalankan pencarian leksikal *baseline* TF-IDF + *cosine similarity* serta memeriksa keberadaan kode alarm/model spesifik di dalam korpus. |
| `hybrid_retrieval.py` | Menggabungkan skor leksikal BM25 dan kemiripan vektor semantik laten (LSA) menggunakan *Reciprocal Rank Fusion* (RRF). |
| `calculator.py` | Menghitung *Performance Ratio* (PR), *Capacity Utilization Factor* (CUF), dan selisih produksi energi lengkap dengan pemeriksaan batas kewajaran fisis. |
| `llm.py` & `pipeline.py` | Mengatur penyusunan penjelasan berbasis konteks, menangkal *prompt injection*, serta menyediakan mekanisme *fallback* saat koneksi model gagal. |
| `schemas.py` | Menegakkan validasi skema JSON 8 *field* dan kesesuaian tipe data menggunakan Pydantic. |

## 4. Mitigasi Risiko Teknis

1. **Kesalahan Pengambilan Sumber (*False Positive*):** Ketika pengguna menanyakan kode alarm spesifik (seperti `E031` pada Huawei `SUN2000` atau `A999`) tanpa adanya manual inverter terkait di dalam basis pengetahuan, pencocokan kata umum pada TF-IDF murni dapat mengambil artikel gangguan umum. Sistem mengatasi risiko ini melalui pemeriksa kode perangkat (`has_unmatched_equipment_code`) sehingga sistem menolak menebak dan meminta manual resmi perangkat.
2. **Klaim Tanpa Bukti:** Seluruh ID rujukan (`id_chunk`) yang dikembalikan model dicocokkan terhadap daftar *chunk* yang benar-benar terambil. Apabila sumber kosong, sistem menetapkan status `informasi_tidak_ditemukan`.
3. **Kesalahan Satuan atau Ketidakcocokan Periode Data:** Kalkulator memeriksa nilai negatif, pembagi nol, serta memberi peringatan validasi apabila hasil PR atau CUF melampaui `100%` akibat ketidaksinkronan periode pengukuran atau kekeliruan satuan.
4. **Upaya Manipulasi Instruksi (*Prompt Injection*):** Teks pertanyaan maupun dokumen disaring dari pola pengabaian aturan serta perintah pengubahan setelan peralatan.
