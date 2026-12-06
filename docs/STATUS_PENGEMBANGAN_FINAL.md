# Status Pengembangan Final — Persiapan Demo

Tanggal pembaruan: 7 Desember 2026.

## Komponen implementasi

| Komponen | Implementasi | Validasi yang tetap diperlukan |
|---|---|---|
| Streamlit UI | Antarmuka demo dan preset pertanyaan | Uji browser di perangkat presentasi |
| Knowledge Base | Delapan dokumen dimuat dan diindeks | Enam catatan artikel perlu dicocokkan dengan artikel asli |
| TF-IDF | Baseline leksikal dan cosine similarity | Periksa hasil evaluasi |
| Hybrid Retrieval | BM25 + dense LSA + RRF | Pilih metode berdasarkan metrik dan review manual |
| Kalkulator | PR, CUF, selisih energi | Unit test |
| Tool-Calling Agent | Empat tool dan alur gabungan | Uji provider nyata dengan smoke test |
| Fallback | Retrieval-only dan penanganan sebagian tool | Skenario otomatis |
| Evaluasi | Perbandingan dua metode pada 20 pertanyaan | Baca hasil CSV/JSON dan review relevansi |
| CI | Compile, pytest, evaluasi pada Python 3.10–3.12 | Lulus pada commit 1ac9a7e: 34 test per versi, kompilasi dan evaluasi berhasil |
| Dokumentasi demo | Panduan final dan urutan skenario | Latihan demo manual |

## Validasi yang tidak boleh diklaim sebelum dilakukan

1. Uji provider nyata memerlukan API key, model, dan endpoint yang dipakai pada komputer demo. Jalankan python scripts/smoke_test_provider.py. Kode tidak menyatakan provider lulus sebelum skrip berhasil.
2. Enam catatan ringkas artikel harus diperiksa ke sumber asli, termasuk metadata dan halaman/bagian yang dirujuk, sebelum dipakai sebagai sitasi laporan.
3. Aplikasi Streamlit perlu diuji di browser komputer demo.
4. Metode retrieval tidak otomatis lebih baik hanya karena memakai Hybrid. Gunakan hasil evaluasi dan review manual.

## Pemeriksaan lokal
~~~bash
python -m compileall -q app.py plts_assistant scripts tests
python -m pytest -q
python scripts/run_evaluasi_minggu_09.py
python scripts/smoke_test_provider.py
streamlit run app.py
~~~

Kriteria demo: seluruh test lulus, hasil evaluasi diperiksa, aplikasi dapat dibuka, pertanyaan demo dapat dijalankan, sumber dapat ditelusuri, dan keterbatasan dijelaskan secara jujur.


## Bukti evaluasi CI terbaru

Pada GitHub Actions run 47681936546, setiap versi Python 3.10, 3.11, dan 3.12 menjalankan 34 test dan lulus. Evaluasi 20 pertanyaan menghasilkan target-document coverage 91,67% untuk TF-IDF dan 100% untuk Hybrid. Question hit rate masing-masing 90% dan 95%. Pemeriksaan satu pertanyaan negatif berhasil pada kedua metode.

Rincian, tautan CI, dan batas interpretasi tercantum pada docs/HASIL_EVALUASI_RETRIEVAL.md.

## Status penyelesaian

Implementasi codebase dan pemeriksaan otomatis pada repository telah selesai untuk ruang lingkup prototype demo. Validasi provider LLM nyata, uji browser pada komputer presentasi, dan verifikasi enam catatan artikel terhadap sumber asli tetap memerlukan pelaksanaan pada lingkungan pengguna atau pemeriksaan dokumen sumber. Hal tersebut tidak boleh diberi label lulus sebelum buktinya tersedia.
