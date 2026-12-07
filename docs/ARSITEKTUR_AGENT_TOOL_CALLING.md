# Arsitektur Tool-Calling Agent

## 1. Tujuan
Agent memilih alat berdasarkan pertanyaan pengguna. Sistem dapat mencari Knowledge Base lokal, mencari informasi web, atau menjalankan kalkulator Python.

## 2. Komponen
| Komponen | Tugas |
|---|---|
| Streamlit | Menerima pertanyaan dan menampilkan hasil |
| ToolCallingAgent | Menjalankan siklus function calling dan mengatur tool |
| search_knowledge_base | Mengambil chunk melalui Hybrid atau TF-IDF |
| search_web | Mencari maksimum lima metadata dan cuplikan halaman web |
| calculate_performance_ratio | Menghitung PR secara deterministik |
| calculate_cuf | Menghitung CUF secara deterministik |
| calculate_energy_difference | Menghitung selisih energi |
| LLM opsional | Memilih tool dan menyusun jawaban |
| Pydantic | Memvalidasi struktur jawaban serta sumber lokal/web |

## 3. Alur
1. Pengguna memasukkan pertanyaan di tab Asisten & Agent.
2. Jika LLM dan function calling tersedia, pertanyaan dikirim ke model bersama definisi tool.
3. Model memilih satu atau beberapa tool.
4. Agent menjalankan pencarian lokal, pencarian web, atau kalkulator yang dipilih.
5. Hasil tool dikembalikan ke model.
6. Model menyusun JSON akhir.
7. ID chunk dan URL web divalidasi secara terpisah terhadap hasil tool yang benar-benar dijalankan.
8. Keluaran divalidasi dan ditampilkan oleh Streamlit.

## 4. Tool
- `search_knowledge_base(query)`
- `search_web(query, timelimit?)`
- `calculate_performance_ratio(energy_grid_kwh, glob_inc_kwh_m2, installed_power_kwp)`
- `calculate_cuf(energy_kwh, installed_power_kw, period_hours)`
- `calculate_energy_difference(actual_energy_kwh, reference_energy_kwh)`

Kalkulator tidak memperkirakan data yang hilang. Jika parameter wajib tidak tersedia, Agent harus meminta data tambahan.

## 5. Pencarian web
Tab **Pencarian Web** menyediakan pencarian manual tanpa LLM. Implementasi memakai pustaka DDGS (metasearch), region `id-id`, SafeSearch moderat, dan maksimum lima hasil per permintaan. Agent dapat memanggil `search_web` jika function calling aktif.

Hasil pencarian web terdiri atas metadata, URL, dan cuplikan mesin pencari. Modul ini belum mengunduh atau memverifikasi isi penuh halaman. Buka halaman asli dan periksa tanggal, penulis/lembaga, metodologi, serta kredibilitas sumber sebelum menggunakan informasi sebagai rujukan.

## 6. Mode tanpa LLM
Jika LLM tidak dikonfigurasi, pemanggilan tool otomatis oleh Agent tidak aktif. Namun, tab Pencarian Web, retrieval lokal, dan Kalkulator PLTS tetap dapat digunakan secara manual.

## 7. Batasan
- Pencarian web memerlukan internet; layanan mesin pencari dapat membatasi permintaan atau tidak tersedia sementara.
- Cuplikan dapat tidak lengkap, tidak akurat, atau tidak memuat tanggal publikasi.
- Modul belum mengambil artikel/PDF secara penuh, belum memeriksa DOI, dan belum menilai kualitas metodologi ilmiah.
- Function calling memerlukan provider dan model yang mendukung tool calling.
- Sistem tidak membaca inverter, logger, atau SCADA dan bukan alat diagnosis definitif.
- Dense LSA bukan transformer sentence embedding.

## 8. Pengujian
Unit test Agent memakai fungsi pencarian tiruan agar CI tidak bergantung pada layanan internet eksternal. Uji pencarian live dilakukan langsung melalui tab Pencarian Web pada komputer yang terkoneksi internet.
