# Panduan Aktivasi LLM

Panduan ini menghubungkan Tool-Calling Agent ke provider LLM melalui file konfigurasi lokal. Contoh utama memakai OpenAI API dan model `gpt-5.6-terra`, yang didokumentasikan mendukung Chat Completions serta function calling.

## 1. Prasyarat

- Repository lokal sudah diperbarui dari branch `main`.
- Python dan dependensi project sudah terpasang.
- Anda memiliki akses API dari provider yang akan digunakan.
- Untuk penggunaan OpenAI API, model dan akses API pada organisasi/proyek Anda harus tersedia.
- Penggunaan API memiliki sistem penagihan tersendiri; langganan ChatGPT tidak otomatis membayar penggunaan API.

## 2. Siapkan akses API

Untuk OpenAI API, kunci API dibuat dan dikelola melalui halaman API Keys pada platform OpenAI. Simpan nilai rahasia itu hanya di komputer lokal. Jangan menaruhnya di GitHub, chat, screenshot, README, atau source code.

**Catatan akun dan keamanan:** jika pengaturan akun atau pembayaran diperlukan, mintalah bantuan orang tua/wali. Jangan menggunakan metode pembayaran atau identitas milik orang lain tanpa izin. Aplikasi ini sebaiknya dijalankan secara lokal saat menguji kunci API.

## 3. Perbarui project

Dari terminal VS Code di folder utama repository:

```powershell
git pull origin main
pip install -r requirements-dev.txt
```

Pastikan file `.env` sudah ada. Jika belum, buat dari template:

```powershell
Copy-Item .env.example .env
```

Jangan menimpa `.env` yang sudah berisi konfigurasi pribadi.

## 4. Isi konfigurasi .env

Buka `.env` di VS Code dan isi bagian LLM seperti berikut:

```dotenv
LLM_API_KEY=MASUKKAN_KUNCI_API_DI_KOMPUTER_LOKAL
LLM_BASE_URL=
LLM_MODEL=gpt-5.6-terra
LLM_TIMEOUT_SECONDS=45
```

Ganti nilai contoh `LLM_API_KEY` dengan kunci API milik Anda sendiri. Jangan menambahkan tanda kutip kecuali diwajibkan provider. Untuk OpenAI API, biarkan `LLM_BASE_URL` kosong.

Jika menggunakan provider lain yang kompatibel dengan OpenAI SDK, gunakan alamat base URL dan nama model yang disediakan provider tersebut, serta pastikan model mendukung function calling.

## 5. Pastikan file rahasia tidak akan dikirim ke GitHub

Repository sudah mengabaikan file `.env` melalui `.gitignore`. Anda tetap dapat memeriksa status:

```powershell
git status --short
```

File `.env` tidak boleh muncul sebagai file yang akan di-commit. Jangan pernah menghapus aturan `.gitignore` untuk file rahasia.

## 6. Uji koneksi dan function calling

Dari terminal yang virtual environment-nya aktif:

```powershell
python scripts/smoke_test_provider.py
```

Skrip melakukan permintaan nyata ke provider untuk memeriksa:
1. Function calling kalkulator CUF.
2. Function calling pencarian Knowledge Base.

Hasil yang diharapkan adalah kedua pemeriksaan berstatus `LULUS` dan menampilkan `UJI PROVIDER BERHASIL`.

Jika uji gagal:
- `401/AuthenticationError`: periksa kunci API dan pastikan tidak ada spasi yang ikut tersalin.
- `404/NotFoundError`: periksa nama model dan endpoint.
- Error tool/function calling: pastikan model/provider mendukung function calling.
- `429` atau billing error: periksa limit, kuota, dan pengaturan penagihan provider.
- Timeout atau koneksi: periksa jaringan dan coba lagi kemudian.

Jangan memasukkan kunci API ke laporan error atau membagikan log yang mungkin memuat data rahasia.

## 7. Jalankan ulang aplikasi

Hentikan proses Streamlit dengan `Ctrl + C`, kemudian jalankan kembali:

```powershell
streamlit run app.py
```

Jika konfigurasi berhasil dibaca, sidebar akan menampilkan **Klien LLM siap** beserta nama model. Status tersebut berarti klien berhasil dibuat; keberhasilan function calling tetap harus dibuktikan dengan smoke test.

## 8. Uji Agent dari website

Masukkan pertanyaan contoh:
- "Jelaskan Performance Ratio dan carikan dokumentasi resminya."
- "Hitung CUF jika energi aktual 720 kWh, kapasitas 10 kW, dan durasi 720 jam."
- "Carikan informasi terbaru tentang metode pemantauan soiling loss pada PLTS."

Periksa daftar tools yang digunakan Agent. Pertanyaan pertama seharusnya dapat memakai pencarian lokal dan/atau web, pertanyaan kedua memakai kalkulator CUF, dan pertanyaan ketiga dapat memakai `search_web`.

## 9. Hal yang perlu diingat

- Klien LLM siap tidak berarti jawaban pasti benar; selalu periksa sumber dan hasil tool.
- API dikenai biaya sesuai penggunaan dan model. Periksa harga, penggunaan, dan batas pengeluaran pada platform provider sebelum menggunakannya.
- Jangan masukkan data pribadi, kredensial, atau data pelanggan ke prompt.
- Sistem tetap merupakan prototype analisis awal dan bukan diagnosis gangguan definitif.
- Pencarian web yang tersedia di tab Pencarian Web dapat digunakan tanpa LLM; integrasi otomatis melalui Agent memerlukan LLM dan function calling.
