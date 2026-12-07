# Panduan Pencarian Web

## 1. Tujuan
Fitur ini memperluas Asisten Analisis Kinerja dan Gangguan PLTS On-Grid untuk menemukan informasi eksternal ketika Knowledge Base lokal belum mencukupi atau ketika pengguna memerlukan dokumentasi/perkembangan terbaru.

Implementasi memakai DDGS (Dux Distributed Global Search) sebagai metasearch. Pencarian dasar tidak memerlukan API key tambahan. Pengaturan default: region `id-id`, SafeSearch moderat, dan maksimum lima hasil.

## 2. Cara menggunakan
1. Perbarui repository lokal dari branch `main`.
2. Aktifkan virtual environment.
3. Jalankan `pip install -r requirements-dev.txt` agar dependensi DDGS terpasang.
4. Jalankan `streamlit run app.py`.
5. Buka tab **Pencarian Web**.
6. Masukkan kata kunci spesifik, misalnya:
   - `PVsyst official performance ratio documentation`
   - `PVsyst soiling loss documentation`
   - `grid connected PV fault detection review journal`
   - `Indonesia PLTS rooftop regulation official`
7. Pilih rentang waktu jika diperlukan dan tekan **Cari di internet**.
8. Buka sumber asli untuk memeriksa informasi sebelum digunakan.

## 3. Tool-Calling Agent
Jika LLM dan function calling aktif, Agent dapat memakai `search_web(query, timelimit=None)`. Filter waktu: `d` satu hari, `w` satu minggu, `m` satu bulan, `y` satu tahun, atau kosong untuk semua waktu.

URL yang dikembalikan sebagai sumber Agent dibatasi pada URL yang benar-benar ditemukan oleh tool pencarian. Tanpa konfigurasi LLM, pencarian tetap tersedia melalui tab manual.

## 4. Batasan dan verifikasi sumber
- Hasil pencarian adalah metadata dan cuplikan mesin pencari, bukan isi lengkap halaman.
- Modul belum melakukan ekstraksi artikel, PDF, atau penilaian kualitas metodologi.
- Tanggal mungkin tidak tersedia atau berbeda dari tanggal pembaruan halaman; periksa tanggal pada sumber asli.
- Mesin pencari dapat membatasi permintaan, berubah, atau tidak tersedia sementara.
- Hasil pencarian tidak boleh langsung diperlakukan sebagai sitasi akademik. Periksa penulis/lembaga, judul lengkap, tahun, DOI/identitas dokumen, metode, serta akses ke sumber primer.
- Untuk standar, regulasi, kode alarm, dan spesifikasi inverter, utamakan regulator, produsen, manual resmi, badan standar, atau dokumentasi resmi.
- Jangan menggunakan cuplikan pencarian sebagai dasar diagnosis gangguan definitif.
- Sistem tetap tidak terhubung langsung ke inverter, logger, SCADA, atau sistem kendali.

## 5. Skenario demonstrasi
**Pertanyaan:** "Carikan dokumentasi resmi mengenai Performance Ratio PVsyst."

Tunjukkan kata kunci, daftar hasil dan domain, tautan dokumentasi resmi, serta perbedaan antara cuplikan mesin pencari dan isi halaman resmi. Periksa tanggal/versi dokumentasi.

**Pertanyaan:** "Cari penelitian tentang soiling loss pada PLTS."

Tunjukkan bahwa hasil perlu disaring berdasarkan judul, jurnal/penerbit, tahun, metodologi, dan ketersediaan naskah asli. Hasil mesin pencari saja belum membuktikan kualitas ilmiah artikel.

## 6. Referensi implementasi
- DDGS di PyPI: https://pypi.org/project/ddgs/
- Repositori DDGS: https://github.com/deedy5/ddgs
- Modul implementasi: `plts_assistant/web_search.py`
