# Hasil Evaluasi Retrieval — 7 Desember 2026

## Lingkup pengujian

- Dataset: 20 pertanyaan pada tests/test_cases_minggu_09.json.
- Knowledge Base: 8 dokumen.
- Indeks: 10 chunk.
- Dokumen target: 24 pasangan pertanyaan-dokumen.
- Metode: TF-IDF + cosine similarity sebagai baseline dan Hybrid BM25 + dense LSA + RRF.
- Konfigurasi: top-k 4 dan threshold 0,12.
- Dense backend terdeteksi: LSA, 9 dimensi.

## Hasil CI

| Metrik | TF-IDF | Hybrid |
|---|---:|---:|
| Dokumen target ditemukan | 22/24 | 24/24 |
| Target-document coverage | 91,67% | 100% |
| Question hit rate | 90% (18/20) | 95% (19/20) |
| Negative no-hit check | 1/1 (100%) | 1/1 (100%) |

Pada kumpulan pertanyaan ini, Hybrid menemukan seluruh dokumen target. Baseline TF-IDF tidak menemukan dokumen target D6 pada pertanyaan Q15 mengenai pemantauan soiling. Hybrid berhasil menemukan dokumen target tersebut.

## Sumber hasil

- GitHub Actions: https://github.com/Fariz0431/asisten-analisis-plts-on-grid-04231031/actions/runs/47681936546
- Commit yang diuji: 1ac9a7e59b97c366748fbca15b57fc813e895161
- Ketiga job Python 3.10, 3.11, dan 3.12 berhasil.
- Setiap job melaporkan 34 test passed, kompilasi modul berhasil, evaluasi selesai, dan artefak berhasil diunggah.

## Interpretasi dan batasan

1. Hasil menunjukkan Hybrid lebih baik untuk target-document coverage pada dataset uji ini; hasil tidak membuktikan Hybrid selalu lebih baik pada kumpulan pertanyaan lain.
2. Negative no-hit accuracy berasal dari hanya satu pertanyaan negatif. Jumlah ini terlalu kecil untuk kesimpulan umum tentang kemampuan abstain.
3. Target-document coverage dan question hit rate mengukur retrieval, bukan kebenaran jawaban generatif.
4. Evaluasi tidak memvalidasi diagnosis gangguan, kutipan akademik, atau kecocokan semua sumber terhadap dokumen asli.
5. Perbandingan skor mentah cosine similarity dengan skor RRF tidak dilakukan karena skala dan maknanya berbeda.
6. Perlu ditambah variasi pertanyaan, dokumen sumber, pertanyaan ambigu, dan penilaian relevansi manual untuk evaluasi lanjutan.

## Kalimat yang aman untuk presentasi

“Pada pengujian awal dengan 20 pertanyaan, Hybrid Retrieval mencapai target-document coverage 100%, sedangkan baseline TF-IDF mencapai 91,67%. Hasil ini menunjukkan peningkatan cakupan dokumen pada dataset proyek yang digunakan. Namun, pengujian ini belum mengukur akurasi jawaban LLM atau keberhasilan diagnosis gangguan.”
