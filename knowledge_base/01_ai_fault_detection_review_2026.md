DOC_ID: D1
SOURCE_URL: https://doi.org/10.1016/j.nxener.2026.100739
# Fault detection and diagnosis of grid-connected photovoltaic systems using artificial intelligence: A comprehensive review

**Sumber publikasi:** K. Ratsheola, D. Setlhaolo, A. Rasool, dan E. Esenogho (2026), *Next Energy*, DOI: 10.1016/j.nxener.2026.100739.

## Pokok Bahasan Teknis
Artikel tinjauan ini mengulas penerapan metode kecerdasan buatan (*artificial intelligence* / AI) untuk deteksi dan diagnosis gangguan (*fault detection and diagnosis* / FDD) pada sistem PLTS yang terhubung ke jaringan (*grid-connected photovoltaic systems*). Sistem PLTS rentan terhadap gangguan elektris, mekanis, dan lingkungan seperti hubung singkat antar-saluran (*line-to-line fault*), bayangan parsial (*partial shading*), degradasi modul, serta gangguan pada sisi inverter yang sulit dipisahkan oleh metode ambang batas konvensional saat cuaca berubah cepat.

## Metode AI yang Dikaji
1. **Klasifikasi Machine Learning Terawasi:** Algoritma seperti *Random Forest* (RF), *Support Vector Machine* (SVM), *Decision Tree*, dan *K-Nearest Neighbors* (KNN) digunakan untuk mengklasifikasikan kategori gangguan berdasarkan ekstraksi ciri kurva arus-tegangan ($I\text{–}V$), daya keluaran, iradiasi, dan suhu modul.
2. **Arsitektur Deep Learning:** Jaringan *Convolutional Neural Network* (CNN), *Recurrent Neural Network* (RNN), *Long Short-Term Memory* (LSTM), dan *Autoencoder* dimanfaatkan untuk mengekstraksi pola spasial-temporal langsung dari data deret waktu sensor maupun citra termografi tanpa rekayasa fitur manual yang rumit.
3. **Kerangka Hibrida:** Penggabungan deteksi anomali tak terawasi (misalnya *Autoencoder* yang dilatih pada data operasi normal) dengan pengklasifikasi terawasi seperti *Random Forest* membantu mengatasi keterbatasan ketersediaan data gangguan berlabel sekaligus menekan tingkat alarm palsu (*false alarm*).

## Catatan Penerapan
Keandalan diagnosis berbasis AI sangat bergantung pada kualitas sensor pemantauan, kelengkapan distribusi data pada berbagai kondisi iradiasi serta suhu operasi, dan validasi lintas lokasi. Hasil klasifikasi model tetap berperan sebagai pendukung keputusan teknis yang perlu diverifikasi melalui pengukuran lapangan sebelum tindakan perbaikan dilakukan.
