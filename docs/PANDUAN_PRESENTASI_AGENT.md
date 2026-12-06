# Panduan Presentasi — Tool-Calling Agent dan Retrieval

## Slide 1 — Tujuan pengembangan
Sistem ditingkatkan agar Agent dapat memilih pencarian dokumen atau kalkulator berdasarkan pertanyaan pengguna.

## Slide 2 — Arsitektur Agent
Tampilkan Streamlit → ToolCallingAgent → Search Tool / Calculator Tools → hasil tool → jawaban dengan sumber.

## Slide 3 — Pemanggilan kalkulator
Demonstrasikan pertanyaan CUF: energi 720 kWh, kapasitas 10 kW, durasi 720 jam. Agent harus memanggil calculate_cuf dan mengembalikan 10%.

## Slide 4 — Retrieval
Jelaskan metode default Hybrid Retrieval: BM25 + dense latent semantic representation berbasis LSA + Reciprocal Rank Fusion (RRF). TF-IDF + cosine similarity tetap tersedia sebagai baseline. Top-k 4 dan threshold 0,12 merupakan nilai awal, bukan parameter optimum. Dense LSA bukan transformer sentence embedding.

## Slide 5 — Evaluasi perbandingan
Tampilkan hasil skrip evaluasi yang membandingkan TF-IDF dan Hybrid pada 20 pertanyaan yang sama. Jelaskan target-document coverage, question hit rate, dan negative query accuracy. Metrik retrieval tidak membuktikan akurasi jawaban generatif.

## Slide 6 — Evaluasi dan batasan
Tunjukkan output tool_calls, dokumen yang ditemukan, hasil kalkulator, dan mode retrieval-only ketika LLM tidak dikonfigurasi.

## Naskah
"Pada pengembangan ini ditambahkan Tool-Calling Agent. Agent menerima pertanyaan pengguna, lalu model memilih tool yang sesuai. Untuk pertanyaan teori, Agent menggunakan search_knowledge_base dengan metode retrieval aktif. Untuk pertanyaan hitung, Agent memanggil fungsi kalkulator Python. Jika pertanyaan menggabungkan keduanya, Agent dapat menggunakan kedua tool. Retrieval default menggunakan BM25 dan dense latent semantic representation LSA yang peringkatnya digabungkan dengan Reciprocal Rank Fusion. TF-IDF dipertahankan sebagai baseline dan kedua metode dibandingkan pada 20 pertanyaan yang sama."

## Demo
- Teori: "Apa definisi PR menurut PVsyst?"
- Hitung: "Hitung CUF 720 kWh, 10 kW, 720 jam."
- Gabungan: "Jelaskan PR dan hitung nilai dari data yang saya berikan."
- Tidak cukup data: "Hitung CUF PLTS saya."
- Tidak tersedia: "Apa arti alarm A999?" tanpa manual spesifik.
