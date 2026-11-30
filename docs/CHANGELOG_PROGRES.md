# Changelog Progres Codebase

## 30 November 2026 — Perapian dan penguatan progres 80%
- Merapikan tab Asisten agar menggunakan ToolCallingAgent; kalkulator manual tetap terpisah di tab Kalkulator PLTS.
- Menghapus fungsi UI perhitungan tambahan yang tidak lagi dipakai.
- Memperjelas status tool-calling, partial tool execution, dan retrieval-only.
- Memperkuat sanitasi keluaran list pada Agent.
- Menambahkan simulasi end-to-end tool calling memakai fake client, tanpa API key.
- Menambahkan uji pertanyaan gabungan retrieval + kalkulator.
- Menambahkan uji agar hasil kalkulasi parsial tidak hilang bila panggilan akhir LLM gagal.
- CI kini menjalankan compileall, pytest, evaluasi retrieval 20 pertanyaan, dan mengunggah artefak evaluasi.
- Menambahkan status progres codebase, panduan demo, dan panduan evaluasi.
- Hybrid Retrieval tetap dicatat sebagai pekerjaan berikutnya, bukan diklaim sudah aktif.
