# Asisten Analisis Kinerja dan Gangguan PLTS On-Grid

Proyek ini merupakan prototipe aplikasi berbasis Python dan Streamlit untuk membantu analisis awal kinerja PLTS On-Grid. Sistem menggabungkan Hybrid Retrieval (BM25 + dense LSA + RRF), TF-IDF sebagai baseline, kalkulator deterministik PR/CUF/selisih energi, serta Tool-Calling Agent berbasis LLM opsional.

> **Batasan penting:** aplikasi ini hanya membantu analisis awal berdasarkan dokumen dan angka yang dimasukkan. Aplikasi tidak melakukan diagnosis kerusakan definitif, pemantauan inverter secara real-time, perubahan setelan peralatan, atau pengendalian perangkat PLTS. Hasil harus diperiksa kembali terhadap sumber asli dan data lapangan.

## Fitur

- Hybrid Retrieval aktif menggabungkan BM25, dense latent semantic representation berbasis LSA, dan Reciprocal Rank Fusion (RRF).
- TF-IDF + cosine similarity dipertahankan sebagai baseline yang dapat dipilih.
- Metadata sumber, ID chunk, cuplikan, dan tautan rujukan ditampilkan bersama hasil.
- Pencarian web langsung tersedia pada tab **Pencarian Web** menggunakan DDGS (tanpa API key tambahan), dengan filter waktu dan tautan sumber.
- Tool-Calling Agent dapat memilih tool `search_web` ketika LLM/function calling aktif; hasil web tetap ditandai perlu verifikasi.
- Status jawaban dibatasi menjadi `cukup_data`, `data_belum_cukup`, `informasi_tidak_ditemukan`, atau `perlu_verifikasi`.
- Tool-Calling Agent dapat memilih retrieval Knowledge Base atau kalkulator Python saat LLM dan function calling provider tersedia.
- LLM bersifat opsional. Tanpa konfigurasi LLM, aplikasi berjalan dalam mode retrieval-only dan kalkulator tetap tersedia pada tab manual.
- Kalkulasi Performance Ratio (PR), Capacity Utilization Factor (CUF), dan selisih energi dilakukan oleh fungsi Python.
- Knowledge base awal terdiri atas enam catatan ringkas artikel dan dua catatan dokumentasi teknis PVsyst. Catatan artikel bukan salinan atau pengganti artikel asli.
- Pengujian unit dan skrip evaluasi retrieval disediakan.

## Struktur repository

```text
.
├── app.py
├── plts_assistant/
│   ├── agent.py           # Tool-Calling Agent dan definisi tools
│   ├── hybrid_retrieval.py # BM25 + dense LSA + RRF
│   ├── calculator.py
│   ├── config.py
│   ├── documents.py
│   ├── llm.py
│   ├── pipeline.py
│   ├── retrieval.py
│   └── schemas.py
├── knowledge_base/       # 8 catatan sumber awal
├── tests/                # unit test, skenario Agent, evaluasi 10/20 pertanyaan
├── scripts/              # skrip evaluasi retrieval
├── docs/                 # rancangan, batasan, dan catatan progres
├── outputs/              # keluaran evaluasi yang dihasilkan saat skrip dijalankan
├── .env.example
├── .gitignore
└── requirements.txt
```

## Panduan langkah demi langkah untuk demo

Petunjuk lengkap untuk memperbarui repository, menyiapkan VS Code/Python, mengatur .env, menguji provider, menjalankan aplikasi, serta melaksanakan skenario demo tersedia pada:

- [Langkah Persiapan dan Demonstrasi Project](docs/LANGKAH_PERSIAPAN_DAN_DEMO.md)
- [Panduan Pencarian Web](docs/PANDUAN_PENCARIAN_WEB.md)
- [Panduan Aktivasi LLM](docs/PANDUAN_AKTIVASI_LLM.md)

## Persyaratan

- Python 3.10 atau lebih baru.
- pip dan akses internet untuk memasang dependensi serta (bila diperlukan) mengambil dokumentasi/data eksternal.
- Browser untuk membuka antarmuka Streamlit.

## Instalasi

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

## Menjalankan aplikasi

```bash
streamlit run app.py
```

Streamlit akan menampilkan alamat lokal pada terminal. Buka alamat tersebut melalui browser.

## Mengaktifkan LLM (opsional)

Aplikasi dapat dijalankan tanpa LLM. Untuk mengaktifkan generasi jawaban, isi `.env` dengan kredensial dan model dari provider yang menyediakan endpoint kompatibel:

```dotenv
LLM_API_KEY=isi_api_key_di_lingkungan_lokal
LLM_BASE_URL=
LLM_MODEL=gpt-5.6-terra
LLM_TIMEOUT_SECONDS=45
RETRIEVAL_METHOD=hybrid
```

- `LLM_API_KEY` wajib diisi untuk mengaktifkan LLM.
- `LLM_MODEL` harus sesuai model yang tersedia; untuk OpenAI API, contoh project memakai `gpt-5.6-terra` yang mendukung Chat Completions dan function calling.
- `LLM_BASE_URL` boleh dikosongkan untuk endpoint default SDK, atau diisi dengan base URL dari provider kompatibel.
- Jangan pernah mengunggah `.env`, API key, token, atau kredensial ke repository publik.
- Penggunaan API ditagihkan terpisah dari langganan ChatGPT. Provider, model, biaya, dan kebijakan retensi data perlu diperiksa sebelum digunakan. Jika pengaturan akun atau pembayaran diperlukan, minta bantuan orang tua/wali.

Jika provider tidak dapat diakses, aplikasi akan menampilkan mode retrieval-only dan bukan hasil generasi LLM. Untuk uji provider nyata setelah konfigurasi, jalankan `python scripts/smoke_test_provider.py`. Skrip memeriksa pemanggilan tool kalkulator CUF dan retrieval Knowledge Base tanpa mencetak API key.

## Menjalankan pengujian

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

## Menjalankan evaluasi retrieval 10 pertanyaan

```bash
python scripts/run_retrieval_evaluation.py
```

Hasil CSV dan JSON akan ditulis ke `outputs/`. Skrip ini mengukur apakah sumber target muncul pada hasil retrieval. Untuk pertanyaan negatif, kemunculan sumber apa pun perlu ditinjau manual sebagai kandidat false positive. **Evaluasi retrieval tidak membuktikan kebenaran jawaban generatif atau diagnosis lapangan.**

## Menjalankan evaluasi retrieval 20 pertanyaan

```bash
python scripts/run_evaluasi_minggu_09.py
```

Evaluasi 20 pertanyaan menghasilkan CSV dan JSON di `outputs/`. Skrip ini juga dijalankan oleh GitHub Actions. Hasil mengukur ketercakupan dokumen target dan pemeriksaan pertanyaan negatif, bukan akurasi jawaban generatif.

## Pencarian informasi web

Tab **Pencarian Web** dapat digunakan tanpa LLM untuk mencari informasi PLTS dari internet. Implementasi memakai pustaka DDGS (metasearch), dengan region `id-id`, SafeSearch moderat, dan maksimum lima hasil per pencarian. Tidak diperlukan API key mesin pencari untuk konfigurasi dasar.

Hasil hanya berupa metadata halaman dan cuplikan dari mesin pencari, bukan ekstraksi atau pemeriksaan isi penuh halaman. Periksa halaman asli, tanggal, penulis, dokumen pendukung, dan kredibilitas domain sebelum menggunakan klaim sebagai rujukan akademik. Ketersediaan hasil bergantung pada koneksi dan layanan mesin pencari; pencarian dapat terkena pembatasan atau gagal sementara.

## Aktivasi LLM

LLM diaktifkan melalui file `.env` lokal. Template `.env.example` menyediakan `gpt-5.6-terra` sebagai contoh model OpenAI API untuk Chat Completions + function calling; `LLM_API_KEY` tetap harus diisi sendiri. Kunci API tidak boleh di-commit. API mempunyai sistem penagihan yang terpisah dari langganan ChatGPT. Lihat [Panduan Aktivasi LLM](docs/PANDUAN_AKTIVASI_LLM.md).

## Tool-Calling Agent

Modul `plts_assistant/agent.py` menambahkan Agent dengan lima tools:

- `search_knowledge_base`: pencarian dokumen menggunakan metode retrieval aktif (Hybrid atau TF-IDF baseline).
- `search_web`: pencarian metadata dan cuplikan halaman web eksternal; URL ditampilkan pada bagian sumber web.
- `calculate_performance_ratio`: kalkulasi PR dengan fungsi Python.
- `calculate_cuf`: kalkulasi CUF dengan fungsi Python.
- `calculate_energy_difference`: kalkulasi selisih energi dengan fungsi Python.

Agent meminta LLM memilih tool. Fungsi kalkulator tetap deterministik dan tidak menyerahkan perhitungan numerik kepada model. Pada pertanyaan gabungan, model dapat memanggil retrieval dan kalkulator. Tool calling memerlukan provider/model yang mendukung function calling; kompatibilitas harus diuji. Tanpa konfigurasi LLM, sistem secara eksplisit berada pada mode retrieval-only dan perhitungan dilakukan melalui tab Kalkulator PLTS. Ikuti `docs/LANGKAH_PERSIAPAN_DAN_DEMO.md` untuk urutan setup dan pengujian provider.

Keluaran menyertakan `agent_mode` dan `tool_calls` agar mode kerja dan tool yang dipanggil dapat diperiksa.

## Retrieval aktif dan baseline

Metode default adalah Hybrid Retrieval: BM25 + dense latent semantic representation berbasis LSA + Reciprocal Rank Fusion (RRF). TF-IDF + cosine similarity dipertahankan sebagai baseline pembanding. Atur `RETRIEVAL_METHOD=hybrid` atau `RETRIEVAL_METHOD=tfidf` pada `.env`, lalu mulai ulang aplikasi. Dense LSA bukan transformer sentence embedding; backend yang aktif ditampilkan di sidebar. Rincian metode dan batasannya ada di `docs/RENCANA_HYBRID_RETRIEVAL.md`.

## Evaluasi progres mingguan

- Evaluasi 10 pertanyaan awal: `scripts/run_retrieval_evaluation.py`.
- Evaluasi 20 pertanyaan lanjutan: `scripts/run_evaluasi_minggu_09.py`.
- Skenario tool-calling Agent: `tests/test_agent_scenarios.json`.
- Unit test Agent: `tests/test_agent.py` (termasuk simulasi tool-calling end-to-end tanpa API sungguhan).
- Uji provider aktual: `scripts/smoke_test_provider.py` (memerlukan kredensial provider lokal).
- Panduan demonstrasi final: `docs/PANDUAN_DEMO_FINAL.md`.
- Tanya jawab untuk sesi demo: `docs/TANYA_JAWAB_DEMO.md`.
- Daftar status dan sisa pekerjaan: `docs/STATUS_PENGEMBANGAN_80_PERSEN.md`.

Jalankan evaluasi 20 pertanyaan dengan:

```bash
python scripts/run_evaluasi_minggu_09.py
```

Skrip menghasilkan CSV dan JSON di `outputs/`. Metrik target-document coverage tidak sama dengan akurasi jawaban generatif. Review manual tetap wajib.

## Rumus kalkulator

### Performance Ratio

Untuk sistem grid-connected tanpa penyesuaian self-consumption/storage, kalkulator menggunakan:

\[
PR = \frac{E_{Grid}}{GlobInc \times P_{nom,PV}}
\]

`E_Grid` dimasukkan dalam kWh, `GlobInc` dalam kWh/m² untuk periode yang sama, dan `P_nom,PV` dalam kWp. Hasil ditampilkan dalam persen. Pastikan definisi energi dan periode konsisten. PVsyst menjelaskan variasi energi efektif untuk sistem dengan self-consumption/storage pada dokumentasinya.

### Capacity Utilization Factor

\[
CUF = \frac{E_{actual}}{P_{installed}\times t}\times100\%
\]

Energi harus dalam kWh, kapasitas dalam kW, dan durasi dalam jam untuk periode yang sama.

### Selisih energi

\[
\Delta E = E_{actual}-E_{reference}
\]

Persentase selisih dihitung relatif terhadap energi referensi. Jika energi referensi nol, persentase tidak dihitung.

## Knowledge base dan kehati-hatian sumber

- `D1`–`D6` merupakan catatan ringkas berdasarkan metadata, abstrak/uraian relevansi dan daftar sumber yang tercantum pada dokumen rancangan proyek. Catatan tersebut bukan teks lengkap artikel dan tidak boleh dikutip sebagai kutipan langsung.
- `D7`–`D8` merupakan catatan dari dokumentasi resmi PVsyst untuk PR dan soiling loss.
- Artikel, versi dokumen, temuan, dan halaman/section harus diverifikasi pada sumber asli sebelum dijadikan dasar laporan akademik.
- PDF pindai tanpa lapisan teks tidak diproses dengan OCR. Ekstraksi PDF menggunakan `pypdf` hanya mengambil teks yang tersedia.
- Tambahkan dokumen hanya jika hak penggunaan dan sumbernya jelas. Jangan mengunggah naskah berhak cipta tanpa izin.

## Publikasi GitHub

Sebelum repository dijadikan Public:

1. Periksa `git status` dan isi file yang akan diunggah.
2. Pastikan `.env`, API key, kredensial, data monitoring pribadi, dan file sensitif tidak ikut terunggah.
3. Hindari menaruh NIM, nomor identitas, atau data pribadi pada README, screenshot, nama file, maupun log publik.
4. Periksa lisensi setiap dokumen pada `knowledge_base/`.
5. Jalankan pengujian lokal.
6. Isi README ini dengan screenshot aplikasi yang benar-benar sudah dibuat (opsional).

Contoh perintah Git:

```bash
git init
git branch -M main
git add .
git status
git commit -m "Initial commit: PLTS analysis assistant"
git remote add origin https://github.com/USERNAME/REPOSITORY.git
git push -u origin main
```

Ganti `USERNAME` dan `REPOSITORY` sesuai repository yang dibuat. Periksa kembali daftar file sebelum menjalankan `git push`.

## Status implementasi dan validasi

Implementasi kode mencakup UI demo, TF-IDF baseline, Hybrid BM25 + dense LSA + RRF, kalkulator, Tool-Calling Agent, evaluasi perbandingan, dan CI. Provider LLM nyata harus diuji pada lingkungan lokal dengan `python scripts/smoke_test_provider.py`. Catatan artikel pada Knowledge Base masih berupa ringkasan dan perlu diverifikasi terhadap sumber asli. Hasil evaluasi aktual harus dibaca dari artefak skrip; target-document coverage bukan akurasi jawaban generatif. Lihat `docs/STATUS_PENGEMBANGAN_FINAL.md`, `docs/HASIL_EVALUASI_RETRIEVAL.md`, dan `docs/PANDUAN_DEMO_FINAL.md`.

## Referensi teknis utama

- [PVsyst – Performance Ratio PR](https://www.pvsyst.com/help/project-design/results/performance-ratio-pr.html)
- [PVsyst – Soiling loss](https://www.pvsyst.com/help/project-design/array-and-system-losses/soiling-loss.html)
