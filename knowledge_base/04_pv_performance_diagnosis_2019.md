DOC_ID: D4
SOURCE_URL: https://doi.org/10.1016/j.renene.2018.09.101
# Recent advances in failure diagnosis techniques based on performance data analysis for grid-connected photovoltaic systems

**Sumber publikasi:** A. Livera, M. Theristis, G. Makrides, dan G. E. Georghiou (2019), *Renewable Energy*, Vol. 133, hlm. 126–143, DOI: 10.1016/j.renene.2018.09.101.

## Pokok Bahasan Teknis
Penelitian ini meninjau teknik diagnosis kegagalan PLTS *grid-connected* yang memanfaatkan analisis data kinerja operasional (*performance data analysis*). Pemanfaatan data pemantauan rutin memungkinkan pendeteksian penurunan unjuk kerja secara kontinu tanpa harus memutus operasi pembangkit atau memasang instrumen uji khusus di luar sistem monitoring standar.

## Parameter dan Resolusi Pemantauan
Diagnosis berbasis data kinerja mengandalkan pencatatan parameter meteorologi (iradiasi bidang modul dan suhu modul/ambien) bersama parameter elektris (tegangan DC, arus DC, daya aktif AC, energi produksi, dan indikator rasio kinerja seperti *Performance Ratio*). Resolusi waktu perekaman data (misalnya interval menit atau jam) serta penyaringan data tidak valid (seperti kondisi iradiasi sangat rendah, gangguan komunikasi logger, atau pemadaman jaringan) menentukan ketajaman identifikasi anomali.

## Kelompok Teknik Diagnosis Data Kinerja
1. **Analisis Rasio dan Indikator Kinerja:** Pemantauan tren *Performance Ratio* (PR), rasio hasil energi (*yield*), serta perbandingan daya DC terhadap daya AC untuk mengenali penurunan efisiensi secara umum.
2. **Analisis Tanda Kelistrikan (Electrical Signature):** Penelaahan perubahan rasio tegangan dan arus array terhadap nilai referensi guna membedakan indikasi gangguan rangkaian terbuka/string terputus (penurunan arus pada tegangan relatif normal) dari indikasi modul terhubung singkat atau bayangan (pergeseran profil tegangan operasi).
3. **Metode Statistik dan Pembelajaran Data:** Uji batas kontrol statistik serta klasifikasi berbasis data historis untuk memisahkan fluktuasi cuaca normal dari anomali perangkat.

## Batasan Analisis Data Produksi
Data produksi energi bulanan atau nilai PR tunggal hanya mampu menunjukkan besarnya penurunan kinerja sistem, tetapi tidak cukup untuk memastikan akar kerusakan secara tunggal. Beberapa fenomena berbeda—seperti pengotoran permukaan modul (*soiling*), bayangan parsial, *derating* suhu inverter, *clipping* daya puncak, atau putusnya salah satu cabang string—dapat menurunkan PR dengan besaran serupa sehingga tetap memerlukan pemeriksaan profil arus-tegangan DC, log inverter, dan inspeksi fisik.
