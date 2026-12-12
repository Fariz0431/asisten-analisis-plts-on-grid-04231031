DOC_ID: D3
SOURCE_URL: https://doi.org/10.1016/j.rineng.2024.101835
# Model-based fault detection in photovoltaic systems: A comprehensive review and avenues for enhancement

**Sumber publikasi:** B. Taghezouit, F. Harrou, Y. Sun, dan W. Merrouche (2024), *Results in Engineering*, Vol. 21, Artikel 101835, DOI: 10.1016/j.rineng.2024.101835.

## Pokok Bahasan Teknis
Artikel ini mengkaji metode deteksi gangguan berbasis model (*model-based fault detection*) pada sistem fotovoltaik, baik konfigurasi terhubung jaringan (*grid-connected*), mandiri (*stand-alone*), maupun hibrida. Pendekatan berbasis model membandingkan parameter kinerja aktual yang diukur sistem akuisisi data dengan keluaran ekspektasi yang dihitung oleh model matematis PLTS pada kondisi cuaca yang sama.

## Komponen Utama Pendekatan Berbasis Model
1. **Akuisisi Data Operasi dan Lingkungan:** Pengukuran sinkron terhadap iradiasi pada bidang modul (*plane-of-array irradiance*), suhu modul atau suhu lingkungan, tegangan dan arus DC array, serta daya keluaran AC inverter.
2. **Pemodelan Kinerja Referensi:** Penyusunan model sistem PV menggunakan pendekatan empiris, analitik rangkaian ekuivalen (model satu dioda atau dua dioda), maupun simulasi numerik untuk memprediksi daya sehat sistem.
3. **Evaluasi Residual dan Ambang Deteksi:** Selisih (*residual*) antara pengukuran aktual di lapangan dan estimasi model dianalisis secara statistik untuk mendeteksi anomali seperti kehilangan daya string, bayangan parsial, atau penurunan efisiensi konversi.

## Pentingnya Kalibrasi dan Validasi
Ketepatan deteksi berbasis model sangat bergantung pada proses kalibrasi dan validasi model terhadap karakteristik fisik instalasi nyata. Ketidakakuratan parameter datasheet, pergeseran kalibrasi sensor piranometer atau sensor suhu, serta laju degradasi alami tahunan modul dapat memperbesar galat prediksi model. Tanpa kalibrasi dan validasi berkala, galat pemodelan dapat disalahartikan sebagai gangguan sistem (*false positive*) atau justru menyamarkan gangguan berintensitas rendah.
