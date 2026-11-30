# Panduan Demo Progres Codebase 80%

## Persiapan
1. Tarik perubahan terbaru: git pull origin main.
2. Aktifkan virtual environment dan pasang requirements.
3. Jalankan pytest dan evaluasi retrieval 20 pertanyaan.
4. Jalankan Streamlit.
5. Jika ingin mendemonstrasikan function calling nyata, konfigurasi .env lokal dengan provider/model yang memang mendukung tools. Jangan bagikan API key dan jangan commit file .env.

## Demo A — Retrieval
Pertanyaan: "Apa definisi Performance Ratio menurut dokumentasi PVsyst?"
Tunjukkan sumber D7 atau chunk relevan, cuplikan sumber, skor retrieval, dan status jawaban.
Tanpa LLM, jelaskan bahwa aplikasi hanya menunjukkan kandidat dokumen retrieval dan belum membuat jawaban generatif.

## Demo B — Calculator Tool
Pertanyaan: "Hitungkan CUF jika energi 720 kWh, kapasitas 10 kW, dan durasi 720 jam."
Tool: calculate_cuf. Hasil pembanding: 10%.

## Demo C — Pertanyaan gabungan
Pertanyaan: "Jelaskan rumus PR dan hitung PR untuk E_Grid 900 kWh, GlobInc 150 kWh/m², dan Pnom PV 10 kWp."
Tool yang diharapkan: search_knowledge_base dan calculate_performance_ratio. Hasil pembanding: 60%.

## Demo D — Data belum cukup
Pertanyaan: "Hitungkan CUF PLTS saya."
Agent harus meminta energi aktual, kapasitas terpasang, dan durasi. Agent tidak boleh mengarang nilai.

## Demo E — Informasi tidak tersedia
Pertanyaan: "Apa arti kode alarm A999 pada inverter ini?" tanpa manual model yang sesuai.
Agent tidak boleh mengarang arti kode alarm. Jika tidak ada dokumen yang memadai, jawaban harus menyatakan keterbatasan.

## Catatan penilaian
Simulasi tool calling di unit test membuktikan alur kode dan payload dapat diproses. Simulasi tidak menggantikan uji provider LLM nyata. Metrik retrieval juga tidak sama dengan akurasi jawaban akhir.
