# Asisten Analisis Kinerja dan Gangguan PLTS On-Grid

**Pengembang:** Fariz Ridhwan — 04231031  
**Program Studi:** Teknik Elektro

Aplikasi berbasis Python dan Streamlit untuk membantu analisis penurunan kinerja serta identifikasi awal indikasi gangguan pada sistem Pembangkit Listrik Tenaga Surya (PLTS) *On-Grid*. Sistem memadukan penelusuran dokumen teknis (*Retrieval-Augmented Generation* / RAG), kalkulator deterministik Python untuk perhitungan parameter kinerja, dan validasi skema keluaran menggunakan Pydantic.

---

## Ruang Lingkup & Arsitektur Sistem

Sistem dirancang untuk menyatukan pembacaan referensi teknis dan perhitungan parameter kinerja PLTS dalam satu alur kerja yang dapat ditelusuri sumbernya:

1. **Persiapan Basis Pengetahuan**
   - Membaca dokumen teknis berformat `.md`, `.txt`, dan `.pdf` berlapis teks.
   - Memotong dokumen menjadi *chunk* sepanjang maksimum `1.100` karakter dengan *overlap* `160` karakter beserta metadata `id_chunk`, judul, berkas sumber, tautan URL, dan nomor halaman (untuk PDF).
   - Membangun indeks pencarian menggunakan **TF-IDF (Cosine Similarity)** sebagai *baseline* serta **Hybrid Retrieval (BM25 + Semantik LSA + RRF)**.

2. **Proses Analisis Saat Pengguna Bertanya**
   - **Validasi Input:** Memeriksa kelengkapan pertanyaan, satuan parameter numerik, serta menangkal upaya injeksi instruksi (*prompt injection*) atau perintah pengendalian perangkat.
   - **Retrieval & Seleksi Kode Perangkat:** Mengambil `Top-4` potongan dokumen yang melewati ambang relevansi (`0,12`) serta mencegah pencocokan palsu (*false positive*) pada kode alarm atau tipe inverter spesifik yang manualnya belum tersedia.
   - **Kalkulator Python Deterministik:** Menghitung *Performance Ratio* (PR), *Capacity Utilization Factor* (CUF), dan selisih produksi energi terhadap nilai acuan tanpa menyerahkan hitungan numerik ke model bahasa.
   - **Sintesis Penjelasan:** Menyusun penjelasan berbasis dokumen menggunakan model AI generatif (opsional melalui endpoint kompatibel OpenAI/Gemini) atau sintesis ekstraktif rujukan secara lokal apabila API eksternal tidak dihubungkan.
   - **Validasi Output (Pydantic):** Memastikan keluaran sesuai skema JSON 8 *field* dan memverifikasi bahwa seluruh `id_chunk` rujukan benar-benar berasal dari hasil *retrieval*.

---

## Kendali Output

Setiap hasil analisis divalidasi mengikuti skema terstruktur pada `plts_assistant/schemas.py`:

```json
{
  "status": "perlu_verifikasi",
  "ringkasan": "Ringkasan hasil analisis teknis PLTS",
  "hasil_perhitungan": {},
  "temuan_dokumen": [],
  "sumber": [],
  "kemungkinan_penyebab": [],
  "pemeriksaan_lanjutan": [],
  "keterbatasan": []
}
```

Nilai `status` dibatasi pada empat kategori: `cukup_data`, `data_belum_cukup`, `informasi_tidak_ditemukan`, dan `perlu_verifikasi`.

---

## Rumus Parameter Kinerja

- **Performance Ratio (PR)** *(sistem grid-connected standar menurut PVsyst)*:
  $$PR = \frac{E_{Grid}}{GlobInc \times P_{nom,PV}} \times 100\%$$
  dengan $E_{Grid}$ dalam `kWh`, iradiasi bidang miring modul $GlobInc$ dalam `kWh/m²` pada periode yang sama, dan daya puncak STC $P_{nom,PV}$ dalam `kWp`.

- **Capacity Utilization Factor (CUF)**:
  $$CUF = \frac{E_{aktual}}{P_{terpasang} \times t_{jam}} \times 100\%$$

- **Selisih Produksi Energi**:
  $$\Delta E = E_{aktual} - E_{acuan}$$

---

## Basis Pengetahuan Rujukan

Folder `knowledge_base/` memuat delapan dokumen rujukan inti:

| ID | Sumber Rujukan | Topik Utama |
|---|---|---|
| `D1` | Ratsheola et al. (2026), *Next Energy* | Metode AI (*Machine Learning*, *Deep Learning*, Hibrida) untuk diagnosis gangguan PLTS *grid-connected* |
| `D2` | Kull et al. (2025), *Applied Sciences* | Taksonomi gangguan, keandalan komponen, dan pemeliharaan prediktif PLTS *grid-connected* |
| `D3` | Taghezouit et al. (2024), *Results in Engineering* | Deteksi gangguan berbasis model serta pentingnya kalibrasi dan validasi sensor/model |
| `D4` | Livera et al. (2019), *Renewable Energy* | Diagnosis kegagalan berbasis analisis data kinerja dan keterbatasan data produksi tunggal |
| `D5` | Agbogla et al. (2025), *Results in Engineering* | Metode estimasi *soiling loss* dan pengaruh variasi lingkungan |
| `D6` | Bessa et al. (2021), *iScience* | Strategi pemantauan *soiling* fotovoltaik dan pertimbangan jadwal pembersihan |
| `D7` | Dokumentasi Teknis PVsyst | Definisi, rumus, dan cakupan rugi pada *Performance Ratio* (PR) |
| `D8` | Dokumentasi Teknis PVsyst | Perlakuan *Soiling Loss* sebagai rugi iradiasi dalam simulasi dan faktor curah hujan |

Pengguna juga dapat mengunggah manual resmi inverter (`.pdf`, `.md`, `.txt`) melalui tab **Basis Pengetahuan** pada antarmuka aplikasi untuk pemeriksaan kode alarm sesuai merek dan seri perangkat.

---

## Struktur Proyek

```text
.
├── app.py                              # Antarmuka dasbor Streamlit
├── plts_assistant/
│   ├── calculator.py                   # Kalkulator deterministik PR, CUF, dan selisih energi
│   ├── config.py                       # Pembacaan konfigurasi environment
│   ├── documents.py                    # Ekstraksi MD/TXT/PDF, metadata, dan chunking
│   ├── hybrid_retrieval.py             # Hybrid retrieval (BM25 + Semantik LSA + RRF)
│   ├── llm.py                          # Klien LLM opsional & sanitasi prompt injection
│   ├── pipeline.py                     # Alur utama RAG, sintesis, dan validasi rujukan
│   ├── retrieval.py                    # Baseline TF-IDF & seleksi kode perangkat
│   └── schemas.py                      # Skema Pydantic kendali output (8 field)
├── knowledge_base/                     # Dokumen rujukan D1–D8
├── scripts/
│   └── run_retrieval_evaluation.py     # Evaluasi perbandingan sebelum vs sesudah perbaikan
├── tests/                              # Unit test, uji kondisi sulit, dan 11 kasus uji RAG
├── docs/                               # Dokumentasi rancangan sistem dan evaluasi
├── outputs/                            # Hasil evaluasi CSV/JSON
├── .env.example
└── requirements.txt
```

---

## Instalasi dan Penggunaan

### 1. Menyiapkan Lingkungan Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### 2. Menjalankan Aplikasi

```powershell
streamlit run app.py
```

### 3. Mengaktifkan Model AI Generatif (Opsional)

Aplikasi langsung dapat digunakan tanpa API eksternal. Apabila ingin menghubungkan model bahasa generatif (misalnya **OpenRouter**, Google Gemini, atau OpenAI), isi variabel pada berkas `.env` lokal atau melalui panel **Konfigurasi Endpoint Model** di *sidebar* aplikasi:

```dotenv
LLM_API_KEY=isi_api_key_openrouter_anda
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=openai/gpt-4o-mini
```

### 4. Menjalankan Pengujian dan Evaluasi Retrieval

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
python scripts/run_retrieval_evaluation.py
```

---

## Batas Akses & Peran Teknis Manusia

- Sistem tidak terhubung langsung ke inverter, *data logger*, maupun SCADA.
- Sistem tidak mengubah setelan proteksi dan tidak mengendalikan peralatan PLTS.
- Seluruh hasil analisis awal dan indikasi penyebab gangguan wajib diverifikasi melalui pengukuran fisik oleh teknisi atau personel yang berwenang sebelum tindakan pemeliharaan dilakukan.
