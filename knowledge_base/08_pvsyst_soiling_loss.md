DOC_ID: D8
SOURCE_URL: https://www.pvsyst.com/help/project-design/array-and-system-losses/soiling-loss.html
# Soiling Loss menurut dokumentasi teknis PVsyst

**Sumber rujukan:** Dokumentasi Resmi PVsyst — *Project Design > Array and System Losses > Soiling Loss*, https://www.pvsyst.com/help/project-design/array-and-system-losses/soiling-loss.html.

## Perlakuan Soiling dalam Simulasi PVsyst
Dalam simulasi PVsyst, *soiling loss* merepresentasikan berkurangnya energi akibat akumulasi debu, partikel tanah, polusi, kotoran burung, atau lumut pada permukaan kaca modul fotovoltaik. Pengguna dapat menetapkan faktor rugi *soiling* sebagai satu nilai persentase tahunan rata-rata ataupun dua belas nilai persentase bulanan yang berbeda sesuai pola musim. Selama perhitungan simulasi berlangsung, PVsyst memperlakukan faktor *soiling loss* sebagai pengurangan langsung terhadap iradiasi efektif (*irradiance loss*) yang masuk ke permukaan modul.

## Pengaruh Lingkungan dan Curah Hujan
Dokumentasi PVsyst menjelaskan bahwa tingkat penumpukan kotoran sangat bergantung pada lingkungan sekitar instalasi serta rezim hujan setempat:
- Kawasan pertanian, jalur lalu lintas padat, area konstruksi, kawasan industri, dan daerah beriklim kering umumnya mengalami laju penumpukan debu yang jauh lebih tinggi dibandingkan area pedesaan bersih dengan curah hujan teratur.
- Hujan dengan intensitas memadai berperan sebagai pencuci alami permukaan modul, sedangkan gerimis ringan pada permukaan berdebu justru dapat meninggalkan kerak partikel setelah mengering.
- Kemiringan pemasangan modul yang landai memperlambat peluruhan kotoran oleh air hujan dan cenderung menahan endapan di sepanjang tepi bingkai bawah modul, yang pada kondisi tertentu dapat memicu efek bayangan lokal pada sel baris bawah.

## Keterkaitan dengan Performance Ratio dan Evaluasi Lapangan
Karena *soiling* menurunkan iradiasi efektif yang diterima sel surya sementara piranometer pemantau `GlobInc` yang dibersihkan rutin tetap membaca iradiasi penuh, kenaikan *soiling* di lapangan akan mengurangi produksi `E_Grid` dan secara proporsional menurunkan nilai *Performance Ratio* (PR) terukur. PVsyst menekankan bahwa literatur umum tidak dapat memberikan satu angka *soiling* baku yang berlaku universal untuk setiap proyek; oleh sebab itu, asumsi persentase *soiling* dalam simulasi maupun evaluasi kinerja harus disesuaikan dengan kondisi lokal dan dinyatakan secara jelas sebagai parameter masukan atau didukung pengukuran lapangan.
