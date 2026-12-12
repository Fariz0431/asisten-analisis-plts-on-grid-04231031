DOC_ID: D7
SOURCE_URL: https://www.pvsyst.com/help/project-design/results/performance-ratio-pr.html
# Performance Ratio (PR) menurut dokumentasi teknis PVsyst

**Sumber rujukan:** Dokumentasi Resmi PVsyst — *Project Design > Results > Performance Ratio (PR)*, https://www.pvsyst.com/help/project-design/results/performance-ratio-pr.html.

## Definisi dan Rumus Sistem Grid-Connected Standar
Menurut dokumentasi PVsyst, pada sistem PLTS *grid-connected* standar tanpa penyimpanan baterai maupun koreksi pemakaian sendiri, *Performance Ratio* (PR) didefinisikan sebagai perbandingan antara energi efektif yang berhasil disalurkan ke jaringan listrik (`E_Grid`) terhadap energi teoretis yang akan diproduksi susunan PV jika beroperasi terus-menerus pada efisiensi kondisi uji standar (STC) di bawah iradiasi bidang kolektor yang diterima:

`PR = E_Grid / (GlobInc × PnomPV)`

Keterangan besaran dan satuan:
- `E_Grid`: energi listrik AC aktual yang diinjeksikan ke jaringan pada periode evaluasi (kWh).
- `GlobInc`: akumulasi iradiasi matahari global yang jatuh pada bidang miring modul (*plane-of-array irradiance*) selama periode yang sama (kWh/m²), di mana iradiasi referensi STC setara 1 kW/m².
- `PnomPV`: daya puncak nominal susunan modul fotovoltaik pada kondisi STC berdasarkan spesifikasi pabrikan (kWp).

## Interpretasi Teknis dan Cakupan Rugi
Nilai PR menggambarkan kualitas konversi energi sistem secara menyeluruh yang tidak bergantung langsung pada kapasitas ukuran pembangkit maupun fluktuasi total iradiasi lokasi, tetapi merangkum gabungan seluruh rugi sistem:
1. **Rugi Optik:** Refleksi sudut datang (*Incidence Angle Modifier* / IAM), bayangan dekat (*near shadings*), serta kotoran permukaan modul (*soiling*).
2. **Rugi Array DC:** Penurunan efisiensi akibat suhu operasi sel melebihi 25 °C, toleransi kualitas modul, rugi *LID*, ketidakcocokan karakteristik antar-modul (*mismatch*), dan jatuh tegangan ohmik kabel DC.
3. **Rugi Sistem Konversi AC:** Efisiensi konversi inverter, ambang daya mulai inverter, pemotongan daya puncak (*inverter clipping* pada rasio DC/AC tinggi), serta rugi kabel AC dan transformator ekspor.

## Catatan Penerapan dan Batas Rumus
- Periode pengamatan antara `E_Grid` dan `GlobInc` wajib identik (harian, bulanan, atau tahunan), serta `GlobInc` harus merupakan iradiasi pada bidang miring modul, bukan iradiasi horizontal global (`GlobHor`) kecuali modul dipasang mendatar.
- Karena PR mencakup rugi termal sel surya, nilai PR alami cenderung lebih rendah pada periode siang atau musim bersuhu tinggi meskipun tidak terjadi kerusakan komponen.
- Pada sistem PLTS yang dilengkapi beban konsumsi langsung (*self-consumption*) atau baterai penyimpanan (*storage*), PVsyst mencatat bahwa energi efektif sistem melibatkan `E_Grid + E_Solar` beserta koreksi perubahan energi tersimpan, sehingga rumus `E_Grid / (GlobInc × PnomPV)` hanya berlaku bagi sistem *grid-connected* ekspor standar.
