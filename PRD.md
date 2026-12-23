# PRD: Steganografi Gambar LSB + AES Manual

> Catatan paket: berkas ini adalah salinan setia PRD v1.3 (`prd-steganografi-lsb-aes.docx`) dalam bentuk teks Markdown, agar mudah dibaca agentic AI. Isi, angka, dan daftar uji tidak diubah.
>
> KEPUTUSAN SUDAH DIKUNCI, TIDAK ADA LAGI YANG MENUNGGU KESEPAKATAN KELOMPOK. Pada 20 Desember 2026 kelompok memutuskan memakai tiga rekomendasi rancangan (PRD v1.3 subbab 1.2):
>
> 1. AES-128, kunci 16 byte dengan 10 putaran, ditulis manual dan dibuktikan dengan vektor uji FIPS-197.
> 2. Mode CBC dengan IV acak 16 byte pada setiap penyisipan, dibuat dengan `os.urandom(16)` dan disimpan pada header.
> 3. Penurunan kunci dari password dengan SHA-256 melalui `hashlib`, yaitu `hashlib.sha256(password.encode("utf-8")).digest()[:16]` sebagai kunci 16 byte. Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai.
>
> SHA-256 satu kali tanpa salt dan tanpa pengulangan bukan fungsi penurunan kunci khusus password seperti PBKDF2, sehingga password yang lemah tetap dapat ditebak dengan percobaan berulang. Keterbatasan ini dicatat apa adanya pada PRD Bab 10 dan diterima untuk kebutuhan pembelajaran tugas akhir ini.
>
> Kelompok (PRD v1.3 subbab 11.1): M. Jottie Ramadhan Putu Sigit (NIM A11.2024.16048) — Kriptografi, `aes.py`, branch `feat/aes-128`; Najwa Handaria Suparna — Steganografi dan BMP, `bmp.py` dan `stego.py`, branch `feat/bmp-lsb`; Yola Enova Sabilla — Antarmuka, pengukuran, dan pengujian akhir, `main.py` dan `metrics.py`, branch `feat/gui-metrics`.

| Keterangan | Isi |
| --- | --- |
| Kelompok | 1. M. Jottie Ramadhan Putu Sigit (NIM A11.2024.16048); 2. Najwa Handaria Suparna; 3. Yola Enova Sabilla |
| Program studi | Teknik Informatika, Universitas Dian Nuswantoro |
| Bahasa pemrograman | Python 3.10 atau lebih baru |
| Versi dokumen | 1.3 |
| Status | Acuan pembangunan sebelum penulisan laporan, seluruh keputusan rancangan sudah dikunci dan pembagian kerja kelompok sudah dicantumkan |
| Revisi 1.1 | Empat catatan arahan dosen dimasukkan dan diselaraskan ke seluruh bab |
| Revisi 1.2 | Tiga keputusan kelompok dikunci pada 20 Desember 2026, yaitu AES-128, mode CBC dengan IV acak, dan penurunan kunci SHA-256 melalui hashlib |
| Revisi 1.3 | Nama ketiga anggota kelompok dan pembagian pengerjaan per anggota ditambahkan pada sampul dan subbab 11.1, termasuk modul, branch, kebutuhan fungsional, dan kasus uji yang menjadi tanggung jawab masing-masing |

Dokumen ini menetapkan apa yang dibangun, batasannya, dan cara membuktikan bahwa hasilnya benar. Laporan tugas akhir ditulis setelah produk memenuhi kriteria selesai pada Bab 9.

# Daftar Isi

- 1. Ringkasan dan keputusan yang sudah dikunci
- 2. Latar belakang dan masalah
- 3. Tujuan dan indikator keberhasilan
- 4. Ruang lingkup
- 5. Pengguna dan alur utama
- 6. Kebutuhan fungsional
- 7. Spesifikasi teknis
- 8. Kebutuhan nonfungsional, dataset, dan perangkat keras
- 9. Rencana pengujian dan kriteria selesai
- 10. Risiko, asumsi, dan keterbatasan
- 11. Tahapan pengerjaan dan pemetaan ke laporan
- 12. Referensi

# 1. Ringkasan dan keputusan yang sudah dikunci

Produk yang dibangun adalah aplikasi desktop untuk menyembunyikan pesan teks di dalam gambar. Pesan tidak langsung disisipkan apa adanya. Pesan terlebih dahulu dienkripsi dengan Advanced Encryption Standard (AES), kemudian hasil enkripsi disisipkan ke bit paling tidak signifikan (Least Significant Bit, LSB) dari piksel gambar. Penerima yang memiliki gambar hasil sisipan dan password yang benar dapat mengambil kembali pesan aslinya.

Keamanan produk ini bertumpu pada dua lapis. Lapis pertama adalah ketidakterlihatan, yaitu pihak lain tidak menyadari adanya pesan di dalam gambar. Lapis kedua adalah kerahasiaan, yaitu kalaupun keberadaan pesan diketahui, isinya tetap tidak terbaca tanpa password karena masih terenkripsi AES.

| Keputusan | Pilihan | Alasan |
| --- | --- | --- |
| Topik | Steganografi LSB + AES | Ide nomor 5 yang dipilih penyusun |
| Bahasa | Python | Sintaks ringkas, mudah dijelaskan di laporan |
| Enkripsi pesan | AES ditulis manual tanpa library | Arahan dosen, enkripsi plaintext tanpa library |
| RSA | Tidak dipakai | Arahan dosen, contoh library yang tidak boleh |
| Ukuran kunci | AES-128, kunci 16 byte dengan 10 putaran | Keputusan kelompok, cukup untuk tujuan pembelajaran dan dapat dibuktikan dengan vektor uji FIPS-197 |
| Mode operasi | CBC dengan IV acak 16 byte pada setiap penyisipan | Keputusan kelompok, pesan dan password yang sama tidak menghasilkan gambar stego yang sama |
| Hash | Boleh memakai library, dan hanya hash yang boleh | Arahan dosen, karena hash manual agak repot |
| Penurunan kunci | SHA-256 melalui hashlib, 16 byte pertama hasil hash menjadi kunci | Keputusan kelompok, menggantikan cara manual XOR dan rotasi pada rancangan awal |
| Library gambar | Tidak dipakai, BMP dibaca manual | Pengolahan gambar tetap manual, izin library hanya untuk hash |
| Format gambar | BMP 24 bit tanpa kompresi | Bit LSB tidak rusak saat disimpan |
| Antarmuka | GUI Tkinter (bawaan Python) | Arahan dosen agar produk makin baik, dan tidak perlu instalasi tambahan |

## 1.1 Catatan arahan dosen

Empat catatan berikut dicatat penyusun ketika dosen menjelaskan project ini. Keempatnya menjadi batas yang mengikat perancangan, penulisan kode, pengujian, dan penjelasan pada laporan. Apabila ada bagian lain yang bertentangan, catatan pada subbab ini yang dipakai.

| No. | Catatan dosen | Penerapan dalam PRD |
| --- | --- | --- |
| 1 | Tambahkan GUI supaya bisa makin baik. | GUI Tkinter dua tab menjadi bagian wajib produk, bukan tambahan pilihan. Alurnya ditetapkan pada Bab 5 dan kebutuhannya pada Bab 6. |
| 2 | GUI-nya tidak untuk demo, yang penting kita paham. | GUI tidak diperlakukan sebagai tampilan semata. Setiap anggota kelompok harus mampu menjelaskan proses di balik setiap tombol, yaitu penurunan kunci dari password, enkripsi atau dekripsi AES, penyisipan atau ekstraksi LSB, serta perhitungan MSE dan PSNR. Modul inti tetap dipisah dari modul antarmuka agar proses tersebut dapat dibaca dan diuji tanpa bergantung pada GUI. |
| 3 | Contoh library yang tidak boleh itu RSA, jangan. Untuk hash boleh, hash saja yang boleh, karena kalau bikin hash manual agak repot. | RSA tidak diimplementasikan dan library kriptografi lain tidak dipakai. Satu-satunya pengecualian adalah library hash, yaitu hashlib dari pustaka standar Python, dan pemakaiannya hanya untuk fungsi hash. |
| 4 | Enkripsi plaintext tanpa library. | Enkripsi dan dekripsi pesan teks ditulis manual sebagai AES-128 pada modul aes.py. Izin memakai library hash tidak berlaku untuk enkripsi, dekripsi, pembacaan BMP, maupun penyisipan LSB. |

Ringkasnya, AES tetap manual, LSB dan BMP tetap manual, GUI Tkinter wajib ada, hash boleh memakai library, sedangkan RSA dan library kriptografi lain tidak boleh. Penerapan hash untuk penurunan kunci ditetapkan pada subbab 7.3 sesuai keputusan kelompok pada subbab 1.2.

## 1.2 Keputusan kelompok yang sudah dikunci

Pada 20 Desember 2026 kelompok memutuskan memakai tiga rekomendasi rancangan yang sebelumnya masih terbuka. Ketiganya berlaku sebagai ketetapan, bukan lagi opsi, sehingga penulisan kode dapat dimulai dengan acuan yang sama untuk seluruh anggota dan laporan boleh menuliskannya sebagai keputusan.

| No. | Keputusan | Ketetapan |
| --- | --- | --- |
| 1 | AES-128 | Kunci 16 byte (128 bit) dengan 10 putaran, ditulis manual pada modul aes.py dan dibuktikan dengan vektor uji FIPS-197. Rinciannya pada subbab 7.2. |
| 2 | CBC dengan IV acak | Mode Cipher Block Chaining dengan Initialization Vector acak 16 byte yang dibuat baru pada setiap penyisipan dan disimpan pada header. Rinciannya pada subbab 7.2 dan 7.4. |
| 3 | SHA-256 melalui hashlib | Password di-hash dengan SHA-256 dari hashlib dan 16 byte pertama hasil hash dipakai sebagai kunci AES-128. Cara manual XOR dan rotasi pada rancangan awal tidak dipakai. Rinciannya pada subbab 7.3. |

Keputusan ketiga memakai izin dosen pada subbab 1.1 secara terbatas. Library hanya dipakai untuk fungsi hash, sedangkan enkripsi plaintext, dekripsi, pembacaan BMP, dan penyisipan LSB tetap ditulis manual dan RSA tetap tidak dipakai. Dengan dikuncinya ketiga keputusan ini, tidak ada lagi pilihan rancangan yang menunggu kesepakatan kelompok sebelum penulisan kode.

# 2. Latar belakang dan masalah

Mengirim pesan rahasia sebagai teks biasa membuat isi pesan mudah dibaca pihak yang menyadap. Mengenkripsi pesan memang menyembunyikan isinya, tetapi bentuk hasil enkripsi yang acak justru menandakan bahwa ada sesuatu yang dirahasiakan. Steganografi menjawab sisi lain masalah ini, yaitu menyembunyikan keberadaan pesan itu sendiri di dalam media yang tampak biasa, misalnya gambar.

Namun steganografi saja tidak cukup. Apabila pihak lain mengetahui cara penyisipannya, pesan dapat diambil dan langsung dibaca. Karena itu produk ini menggabungkan keduanya: AES menjaga isi pesan dan LSB menjaga keberadaannya. Kombinasi ini juga menjadi pola yang dipakai sejumlah penelitian terdahulu yang menjadi referensi pada Bab 12.

Batasan library membuat produk ini sekaligus menjadi sarana pembelajaran. Seluruh proses AES, pembacaan berkas BMP, penyisipan bit, dan perhitungan kualitas gambar harus ditulis sendiri sehingga dapat dijelaskan baris demi baris pada laporan dan saat presentasi. Satu-satunya pengecualian dari dosen adalah hash, yang boleh memakai library karena penulisan hash manual agak repot. GUI ditambahkan agar produk makin baik, tetapi GUI bukan tujuan demo semata karena yang terpenting adalah pemahaman kelompok terhadap prosesnya.

# 3. Tujuan dan indikator keberhasilan

- Mengimplementasikan AES-128 secara manual, meliputi enkripsi dan dekripsi, tanpa library kriptografi.
- Menyisipkan hasil enkripsi ke LSB gambar BMP 24 bit dan mengekstraknya kembali secara utuh.
- Menjaga perubahan gambar sekecil mungkin sehingga tidak terlihat oleh mata.
- Mengukur kualitas gambar hasil sisipan dengan Mean Squared Error (MSE) dan Peak Signal-to-Noise Ratio (PSNR).
- Menolak password yang salah dan masukan yang tidak valid dengan pesan kesalahan yang jelas, bukan dengan hasil yang rusak diam-diam.
- Menyediakan GUI yang membantu penggunaan dan pemahaman, dengan modul inti yang tetap dapat dijelaskan dan diuji secara terpisah.

| Indikator | Target |
| --- | --- |
| Kebenaran AES | Lolos vektor uji resmi FIPS-197 untuk AES-128 |
| Keutuhan pesan | Pesan hasil ekstraksi sama persis dengan pesan awal pada semua kasus uji |
| Kualitas gambar | PSNR di atas 40 dB pada kasus uji utama |
| Password salah | Dekripsi gagal dan aplikasi menampilkan pesan kesalahan |
| Kapasitas | Aplikasi menolak pesan yang melebihi kapasitas gambar sebelum menyisipkan |

# 4. Ruang lingkup

## 4.1 Termasuk dalam cakupan

- Enkripsi dan dekripsi pesan teks dengan AES-128 manual mode Cipher Block Chaining (CBC).
- Penyisipan dan ekstraksi data pada LSB gambar BMP 24 bit tanpa kompresi.
- Antarmuka grafis desktop yang wajib ada dengan dua tab, yaitu Sisipkan Pesan dan Ambil Pesan, beserta penjelasan proses di balik setiap tombolnya.
- Penurunan kunci dari password dengan SHA-256 melalui library hash hashlib sesuai subbab 7.3, dan hanya untuk fungsi hash tersebut.
- Perhitungan kapasitas gambar, MSE, dan PSNR secara manual.
- Pengujian dengan paket gambar uji dan pesan uji yang sudah disiapkan.

## 4.2 Di luar cakupan

- Format JPEG, PNG, dan format gambar lain. JPEG bersifat lossy sehingga merusak bit LSB.
- Penyisipan berkas selain teks, misalnya dokumen atau gambar di dalam gambar.
- Pengiriman gambar melalui jaringan, akun pengguna, dan penyimpanan awan.
- Ketahanan terhadap serangan steganalisis tingkat lanjut dan pengubahan ukuran atau kompresi ulang gambar hasil sisipan.
- Penggunaan untuk kebutuhan produksi. Produk ini adalah media pembelajaran tugas akhir.
- RSA dan library kriptografi selain library hash. Enkripsi plaintext, dekripsi, pembacaan BMP, dan penyisipan LSB tidak boleh diserahkan kepada library.

# 5. Pengguna dan alur utama

Pengguna produk ini adalah satu orang yang menjalankan aplikasi secara lokal di komputernya, baik sebagai pengirim maupun penerima. Tidak ada pembagian peran dan tidak ada proses masuk akun. Password disepakati pengirim dan penerima di luar aplikasi.

## 5.1 Alur menyisipkan pesan

1.  Pengguna memilih gambar penampung berformat BMP 24 bit.

2.  Aplikasi membaca gambar dan menampilkan ukurannya beserta kapasitas maksimum pesan.

3.  Pengguna menulis pesan dan memasukkan password.

4.  Aplikasi memeriksa kapasitas, lalu mengenkripsi pesan dengan AES-128.

5.  Hasil enkripsi beserta header disisipkan ke LSB piksel gambar.

6.  Pengguna menyimpan gambar hasil sisipan (gambar stego) sebagai berkas BMP baru.

7.  Aplikasi menampilkan nilai MSE dan PSNR antara gambar asli dan gambar stego.

## 5.2 Alur mengambil pesan

1.  Pengguna memilih gambar stego berformat BMP 24 bit.

2.  Pengguna memasukkan password yang sama dengan saat penyisipan.

3.  Aplikasi mengekstrak header dan data terenkripsi dari LSB piksel.

4.  Aplikasi mendekripsi data dengan AES-128.

5.  Pesan asli ditampilkan. Apabila password salah, aplikasi menampilkan pesan kesalahan dan tidak menampilkan teks acak sebagai hasil.

# 6. Kebutuhan fungsional

Setiap kebutuhan diberi kode FR agar dapat ditelusuri ke kasus uji pada Bab 9 dan ke bab pengujian pada laporan.

| Kode | Kebutuhan | Kriteria terima |
| --- | --- | --- |
| FR-01 | Memilih gambar BMP 24 bit sebagai penampung | Gambar terbaca dan ukuran serta kapasitasnya ditampilkan |
| FR-02 | Menolak berkas bukan BMP 24 bit tanpa kompresi | Muncul pesan kesalahan yang menyebut alasannya |
| FR-03 | Menulis pesan teks dan memasukkan password | Pesan kosong dan password kosong ditolak |
| FR-04 | Mengenkripsi pesan dengan AES-128 manual mode CBC | Hasil sesuai vektor uji FIPS-197 |
| FR-05 | Menyisipkan header dan hasil enkripsi ke LSB | Gambar stego tersimpan sebagai BMP dan dapat dibuka kembali |
| FR-06 | Memeriksa kapasitas sebelum menyisipkan | Pesan melebihi kapasitas ditolak sebelum proses berjalan |
| FR-07 | Mengekstrak data dari gambar stego | Data yang diambil sama dengan data yang disisipkan |
| FR-08 | Mendekripsi data dengan password | Pesan asli kembali utuh, termasuk karakter non-ASCII |
| FR-09 | Menangani password yang salah | Muncul pesan kesalahan, tidak ada teks acak yang ditampilkan |
| FR-10 | Menangani gambar tanpa pesan tersembunyi | Muncul pesan bahwa tidak ditemukan pesan |
| FR-11 | Menghitung MSE dan PSNR | Nilai tampil setelah penyisipan dan dapat dihitung ulang manual |
| FR-12 | Menampilkan pratinjau gambar asli dan gambar stego | Kedua gambar tampil berdampingan untuk perbandingan visual |

# 7. Spesifikasi teknis

## 7.1 Arsitektur modul

Kode dipisah menjadi modul inti dan modul antarmuka. Pemisahan ini membuat logika kriptografi dan steganografi dapat diuji tanpa membuka antarmuka, serta memudahkan penjelasan struktur program pada laporan.

| Modul | Tanggung jawab |
| --- | --- |
| aes.py | AES-128 manual: key expansion, SubBytes, ShiftRows, MixColumns, AddRoundKey, beserta inversnya, mode CBC dengan IV acak, padding PKCS#7, dan penurunan kunci SHA-256 melalui hashlib |
| bmp.py | Membaca dan menulis berkas BMP 24 bit secara manual, termasuk penanganan padding baris |
| stego.py | Penyisipan dan ekstraksi bit LSB, pembentukan dan pembacaan header, pemeriksaan kapasitas |
| metrics.py | Perhitungan MSE dan PSNR secara manual |
| main.py | Antarmuka grafis Tkinter dan penghubungan antar modul |

Modul pustaka standar yang boleh dipakai adalah modul pendukung umum, yaitu struct untuk membaca byte, os untuk berkas dan byte acak, math untuk logaritma pada PSNR, dan tkinter untuk antarmuka. Sesuai arahan dosen, hashlib juga boleh dipakai dan hanya untuk fungsi hash. Modul kriptografi seperti Crypto dan cryptography tidak dipakai, RSA tidak diimplementasikan, dan enkripsi plaintext tetap manual. Modul gambar seperti PIL dan OpenCV juga tidak dipakai.

## 7.2 AES-128 manual

- Ukuran kunci 128 bit (16 byte) dengan 10 putaran (round).
- Tahapan tiap putaran ditulis manual, yaitu SubBytes dengan S-Box, ShiftRows, MixColumns dengan perkalian Galois Field GF(2^8), dan AddRoundKey. Putaran terakhir tanpa MixColumns.
- Dekripsi memakai tahapan invers, yaitu InvShiftRows, InvSubBytes, AddRoundKey, dan InvMixColumns.
- Mode operasi CBC dengan Initialization Vector (IV) acak 16 byte untuk setiap penyisipan, dibuat dengan os.urandom(16) dan disimpan pada header sesuai subbab 7.4, sehingga pesan dan password yang sama tidak menghasilkan gambar stego yang sama. Ketetapan ini adalah keputusan kelompok pada subbab 1.2.
- Padding PKCS#7 agar panjang pesan selalu kelipatan 16 byte. Padding yang tidak valid saat dekripsi menjadi penanda password salah.
- Pesan dikodekan ke UTF-8 sebelum dienkripsi agar karakter di luar ASCII tetap utuh.

## 7.3 Penurunan kunci dari password

Kelompok memutuskan kunci AES-128 diturunkan dari password dengan SHA-256 melalui hashlib, yaitu library hash dari pustaka standar Python yang diizinkan dosen sesuai subbab 1.1. Cara manual sederhana pada rancangan awal, yaitu pengulangan byte password dengan XOR bergiliran serta penambahan dan rotasi bit, tidak dipakai karena polanya mudah ditebak dan tidak setara fungsi hash standar.

- Password dikodekan ke UTF-8, kemudian di-hash satu kali dengan SHA-256 sehingga menghasilkan 32 byte.
- Enam belas byte pertama hasil hash dipakai sebagai kunci AES-128, sedangkan 16 byte sisanya tidak dipakai.
- Bentuknya dalam kode adalah hashlib.sha256(password.encode("utf-8")).digest()[:16].
- Password yang sama selalu menghasilkan kunci yang sama, sehingga penerima cukup memasukkan password yang sama tanpa perlu menerima kunci secara terpisah. Kunci tidak disimpan pada header maupun pada gambar stego.
- Panjang password bebas, karena SHA-256 mengubah masukan berapa pun panjangnya menjadi keluaran yang tetap 32 byte. Password kosong tetap ditolak sesuai FR-03.

Izin library pada subbab ini terbatas pada fungsi hash saja. Enkripsi plaintext dan dekripsi tetap AES manual tanpa library, pembacaan BMP dan penyisipan LSB tetap manual, dan RSA tetap tidak dipakai. Perlu dicatat dengan jujur pada laporan bahwa SHA-256 satu kali tanpa salt dan tanpa pengulangan bukan fungsi penurunan kunci khusus password seperti PBKDF2, sehingga password yang lemah tetap dapat ditebak dengan percobaan berulang. Keterbatasan ini dicatat pada Bab 10 dan diterima untuk kebutuhan pembelajaran tugas akhir ini. Kebenaran penurunan kunci dibuktikan pada kasus uji U-12.

## 7.4 Format header data tersembunyi

Data yang disisipkan bukan hanya hasil enkripsi. Di depannya diletakkan header agar aplikasi penerima tahu di mana data berada dan berapa panjangnya. Header disimpan apa adanya, tidak ikut terenkripsi, karena penerima membutuhkannya sebelum dekripsi dan isinya tidak membocorkan isi pesan.

| Bagian | Ukuran | Isi |
| --- | --- | --- |
| Magic | 4 byte | Penanda tetap STEG, untuk mengenali gambar yang berisi pesan |
| Versi | 1 byte | Versi format, bernilai 1 |
| IV | 16 byte | Initialization Vector untuk dekripsi CBC |
| Panjang ciphertext | 4 byte | Panjang hasil enkripsi dalam byte, urutan big-endian |
| Ciphertext | Sesuai panjang | Hasil enkripsi AES-128 mode CBC |

Total overhead header adalah 25 byte. Kapasitas bersih gambar adalah kapasitas kotor dikurangi 25 byte.

## 7.5 Pembacaan BMP dan penyisipan LSB

- Berkas BMP dibaca manual dari header-nya: tanda BM, offset data piksel, lebar, tinggi, jumlah bit per piksel, dan jenis kompresi.
- Hanya BMP 24 bit tanpa kompresi yang diterima. Format lain ditolak sesuai FR-02.
- Setiap baris piksel pada BMP dilengkapi padding hingga kelipatan 4 byte. Byte padding tidak dipakai untuk menyisipkan data dan tidak diubah.
- Urutan byte piksel mengikuti urutan pada berkas, yaitu biru, hijau, lalu merah (BGR). Urutan yang sama dipakai saat ekstraksi agar hasilnya konsisten.
- Satu bit data disisipkan pada LSB setiap byte kanal warna, dimulai dari byte piksel pertama, berurutan tanpa lompatan. Bit data diambil dari bit paling signifikan setiap byte terlebih dahulu.
- Nilai byte kanal berubah paling banyak sebesar 1, sehingga perubahan warna tidak terlihat oleh mata.

## 7.6 Kapasitas gambar

Kapasitas kotor dihitung dari jumlah piksel dikali 3 kanal warna, dibagi 8 untuk menjadi byte. Kapasitas bersih adalah kapasitas kotor dikurangi overhead header 25 byte. Panjang ciphertext adalah panjang pesan UTF-8 yang dibulatkan ke kelipatan 16 byte berikutnya karena padding PKCS#7.

| Ukuran gambar | Kapasitas kotor | Kapasitas bersih |
| --- | --- | --- |
| 256 x 256 | 24.576 byte (24 KB) | 24.551 byte |
| 512 x 512 | 98.304 byte (96 KB) | 98.279 byte |
| 1024 x 1024 | 393.216 byte (384 KB) | 393.191 byte |

## 7.7 Pengukuran kualitas gambar

MSE adalah rata-rata kuadrat selisih nilai byte kanal warna antara gambar asli dan gambar stego. PSNR dihitung dari MSE dengan rumus PSNR = 10 x log10(255^2 / MSE) dalam satuan desibel (dB). Semakin kecil MSE dan semakin besar PSNR, semakin mirip gambar stego dengan gambar aslinya. Nilai PSNR di atas 40 dB lazim dianggap menunjukkan perubahan yang tidak terlihat, sejalan dengan hasil penelitian referensi pada Bab 12.

# 8. Kebutuhan nonfungsional, dataset, dan perangkat keras

| Aspek | Kebutuhan |
| --- | --- |
| Kinerja | Penyisipan dan ekstraksi pada gambar 1024 x 1024 selesai dalam hitungan detik di laptop biasa |
| Kemudahan pakai | Dua tab yang jelas, label berbahasa Indonesia, pesan kesalahan menyebut sebabnya |
| Keandalan | Tidak ada kegagalan diam-diam: setiap masukan tidak valid menghasilkan pesan kesalahan |
| Keterjelasan kode | Setiap tahapan AES diberi komentar agar dapat dijelaskan pada laporan |
| Pemahaman kelompok | GUI bukan demo semata. Setiap anggota mampu menelusuri alur dari tombol GUI ke modul inti dan menjelaskan masukan, proses, serta keluarannya |
| Portabilitas | Berjalan di Windows dan Linux dengan Python 3.10 atau lebih baru, tanpa instalasi paket tambahan |

## 8.1 Dataset

Produk ini bukan pembelajaran mesin, sehingga tidak membutuhkan dataset besar dan tidak membutuhkan label. Yang dibutuhkan hanya gambar penampung dan pesan untuk pengujian. Paket pengujian sudah disiapkan dan terdiri atas 7 gambar BMP 24 bit, yaitu gambar berwarna ukuran 256 x 256, 512 x 512, dan 1024 x 1024, serta gambar gelap, terang, abu-abu, dan bertekstur ukuran 512 x 512. Paket yang sama berisi 3 pesan uji, yaitu pesan pendek, sedang, dan panjang, dengan pesan terpanjang 751 karakter sehingga muat di semua gambar pada paket tersebut.

## 8.2 Perangkat keras

Tidak dibutuhkan spesifikasi berat. AES manual dan penyisipan LSB adalah proses yang ringan, tidak memakai GPU, dan tidak ada proses pelatihan. Laptop biasa dengan RAM 4 GB dan prosesor apa pun sudah cukup. Ruang penyimpanan yang dibutuhkan untuk kode dan gambar uji tidak sampai 100 MB. Karena AES ditulis dengan Python murni, prosesnya memang lebih lambat daripada memakai library, tetapi untuk pesan teks berukuran kecil hal ini tidak terasa.

# 9. Rencana pengujian dan kriteria selesai

| Kode uji | Skenario | Hasil yang diharapkan | FR terkait |
| --- | --- | --- | --- |
| U-01 | Enkripsi vektor uji FIPS-197 AES-128 | Ciphertext sama persis dengan vektor resmi | FR-04 |
| U-02 | Dekripsi hasil U-01 | Plaintext kembali sama persis | FR-04, FR-08 |
| U-03 | Sisip lalu ambil 3 pesan uji pada 7 gambar uji | Pesan kembali utuh pada semua kombinasi | FR-05, FR-07, FR-08 |
| U-04 | Ambil pesan dengan password salah | Pesan kesalahan tampil, teks acak tidak tampil | FR-09 |
| U-05 | Ambil pesan dari gambar asli tanpa sisipan | Pesan tidak ditemukan | FR-10 |
| U-06 | Sisipkan pesan melebihi kapasitas gambar 256 x 256 | Ditolak sebelum proses penyisipan | FR-06 |
| U-07 | Pilih berkas JPEG dan BMP bukan 24 bit | Ditolak dengan alasan yang jelas | FR-02 |
| U-08 | Pesan berisi karakter non-ASCII dan baris baru | Pesan kembali utuh | FR-08 |
| U-09 | Hitung MSE dan PSNR pada setiap kombinasi U-03 | Nilai tercatat, PSNR kasus utama di atas 40 dB | FR-11 |
| U-10 | Bandingkan gambar asli dan gambar stego secara visual | Tidak ada perbedaan yang terlihat | FR-12 |
| U-11 | Sisipkan pesan dan password yang sama dua kali | Gambar stego berbeda karena IV acak, keduanya terbaca | FR-04, FR-05 |
| U-12 | Turunkan kunci SHA-256 dari password yang sama dua kali dan dari password yang berbeda | Kunci selalu 16 byte, password yang sama menghasilkan kunci yang sama, password yang berbeda menghasilkan kunci yang berbeda | FR-04, FR-08 |

Produk dianggap selesai apabila seluruh kasus uji U-01 sampai U-12 lolos, hasil MSE dan PSNR tercatat dalam tabel pengujian, dan penelusuran seluruh pernyataan impor membuktikan bahwa tidak ada RSA, modul kriptografi selain hashlib untuk fungsi hash, atau modul gambar yang terimpor di seluruh kode. Kelompok juga harus dapat menjelaskan proses di balik GUI tanpa hanya menjalankan demo, mulai dari password dan kunci, AES manual, header dan LSB, sampai MSE dan PSNR serta penanganan password yang salah.

# 10. Risiko, asumsi, dan keterbatasan

| Hal | Penjelasan dan penanganan |
| --- | --- |
| Keterbatasan penurunan kunci SHA-256 | Keputusan kelompok memakai SHA-256 satu kali melalui hashlib tanpa salt dan tanpa pengulangan. Cara ini lebih baik daripada XOR dan rotasi manual pada rancangan awal, tetapi bukan fungsi penurunan kunci khusus password seperti PBKDF2, sehingga password yang lemah tetap dapat ditebak dengan percobaan berulang. Keterbatasan ini dicatat apa adanya pada laporan. |
| Penyisipan berurutan | Bit disisipkan berurutan dari piksel pertama sehingga pola penyisipan mudah ditebak apabila cara kerjanya diketahui. Keamanan isi tetap dijaga AES. Pengembangan lanjutan dapat memakai urutan acak berbasis password. |
| Header tidak terenkripsi | Penanda STEG membuat keberadaan pesan dapat dikenali oleh pihak yang tahu formatnya. Isi pesan tetap terenkripsi. Dicatat sebagai keterbatasan. |
| Gambar stego tidak boleh diubah | Kompresi ulang, pengubahan ukuran, atau penyimpanan sebagai JPEG akan merusak bit LSB dan pesan hilang. Pengguna harus mengirim berkas BMP apa adanya. |
| Password salah terdeteksi dari padding | Deteksi mengandalkan padding PKCS#7 yang tidak valid dan kegagalan dekode UTF-8. Pada kasus yang sangat jarang password salah dapat lolos kedua pemeriksaan dan menghasilkan teks acak. |
| Asumsi format BMP | Gambar penampung diasumsikan BMP 24 bit tanpa kompresi. Di luar itu aplikasi menolak, bukan menebak. |

# 11. Tahapan pengerjaan dan pemetaan ke laporan

| Tahap | Pekerjaan | Bukti selesai | Bab laporan |
| --- | --- | --- | --- |
| 1 | Modul AES-128 manual mode CBC, penurunan kunci SHA-256, dan uji vektor FIPS-197 | U-01, U-02, dan U-12 lolos | Bab II dan Bab III |
| 2 | Modul BMP dan penyisipan LSB | U-03 lolos pada satu gambar | Bab III |
| 3 | Header, kapasitas, dan penanganan kesalahan | U-04 sampai U-08 lolos | Bab III dan Bab IV |
| 4 | Antarmuka Tkinter dua tab dan penelusuran alur GUI ke modul inti | Alur Bab 5 dapat dijalankan penuh dan proses di balik setiap tombol dapat dijelaskan kelompok | Bab IV |
| 5 | Pengujian lengkap dan pencatatan MSE serta PSNR | U-09 sampai U-11 lolos, tabel hasil terisi | Bab IV |
| 6 | Penulisan laporan berdasarkan hasil pengujian | Laporan selesai dengan data pengujian nyata | Seluruh bab |

Urutan ini disengaja: AES dibuktikan benar terlebih dahulu sebelum digabungkan dengan steganografi, sehingga apabila hasil akhir bermasalah, sumber masalahnya mudah dilacak ke modul yang tepat.

## 11.1 Pembagian pengerjaan kelompok

Kelompok terdiri atas tiga orang, yaitu M. Jottie Ramadhan Putu Sigit, Najwa Handaria Suparna, dan Yola Enova Sabilla. Pengerjaan dibagi menurut modul agar setiap anggota dapat bekerja pada branch-nya sendiri tanpa saling mengubah berkas yang sama. Pembagian ini tidak mengurangi kewajiban pemahaman bersama pada subbab 1.1, karena setiap anggota tetap harus mampu menjelaskan alur lengkap dari tombol GUI ke modul inti, bukan hanya bagian yang dikerjakannya.

| Anggota | Bagian dan modul | Branch | FR dan uji |
| --- | --- | --- | --- |
| M. Jottie Ramadhan Putu Sigit | Kriptografi, aes.py | feat/aes-128 | FR-04, FR-08, FR-09. Uji U-01, U-02, U-12, dan U-04 |
| Najwa Handaria Suparna | Steganografi dan BMP, bmp.py dan stego.py | feat/bmp-lsb | FR-01, FR-02, FR-05, FR-06, FR-07, FR-10. Uji U-03, U-05, U-06, dan U-07 |
| Yola Enova Sabilla | Antarmuka, pengukuran, dan pengujian akhir, main.py dan metrics.py | feat/gui-metrics | FR-03, FR-11, FR-12, serta integrasi seluruh FR. Uji U-03 sampai U-11 |

### Sigit, kriptografi

- Membuat aes.py berisi AES-128 manual, meliputi S-Box, SubBytes, ShiftRows, MixColumns, AddRoundKey, key expansion, dan tahapan inversnya untuk dekripsi.
- Menambahkan mode CBC dengan IV acak 16 byte, padding PKCS#7, dan penurunan kunci SHA-256 melalui hashlib sesuai subbab 7.2 dan 7.3.
- Menangani password yang salah agar menghasilkan pesan kesalahan, bukan teks acak.
- Selesai apabila aes.py lolos vektor uji FIPS-197 serta dapat mengenkripsi dan mendekripsi kembali pesan tanpa library kriptografi, dibuktikan dengan U-01, U-02, U-12, dan U-04.

### Najwa Handaria Suparna, steganografi dan BMP

- Membuat bmp.py untuk membaca dan menulis BMP 24 bit secara manual, termasuk padding baris dan urutan warna BGR.
- Membuat stego.py untuk menyisipkan dan mengekstrak bit LSB, membentuk dan membaca header 25 byte, serta memeriksa kapasitas gambar.
- Menolak berkas JPEG, BMP bukan 24 bit, pesan yang melebihi kapasitas, dan gambar tanpa pesan tersembunyi dengan pesan kesalahan yang jelas.
- Selesai apabila data dapat disisipkan lalu diambil kembali secara utuh dari BMP, dibuktikan dengan U-03 pada satu gambar terlebih dahulu, kemudian U-05, U-06, dan U-07.

### Yola Enova Sabilla, antarmuka, pengukuran, dan pengujian akhir

- Membuat main.py berisi GUI Tkinter dua tab, yaitu Sisipkan Pesan dan Ambil Pesan, dengan label berbahasa Indonesia dan pesan kesalahan yang jelas.
- Membuat metrics.py untuk menghitung MSE dan PSNR secara manual, serta menampilkan pratinjau gambar asli dan gambar stego berdampingan.
- Menggabungkan modul kriptografi dan steganografi, kemudian menjalankan pengujian lengkap U-03 sampai U-11 pada 7 gambar uji dan 3 pesan uji serta mencatat tabel MSE dan PSNR.
- Selesai apabila aplikasi dapat dipakai penuh dari GUI, tabel hasil pengujian terisi, dan PSNR kasus utama berada di atas 40 dB.

### Cara kerja branch

- Setiap anggota bekerja pada branch fiturnya sendiri, yaitu feat/aes-128, feat/bmp-lsb, dan feat/gui-metrics.
- Pekerjaan yang sudah lolos uji bagian masing-masing diajukan melalui Pull Request ke main dan tidak di-push langsung ke main.
- Penggabungan dilakukan bertahap mengikuti urutan Bab 11, yaitu AES dibuktikan terlebih dahulu, kemudian BMP dan LSB, lalu integrasi GUI dan pengujian akhir.
- Apabila sebuah modul membutuhkan perubahan pada modul anggota lain, perubahan itu disepakati terlebih dahulu agar nama fungsi dan format header 25 byte tetap sama untuk seluruh kelompok.

# 12. Referensi

Referensi berikut adalah jurnal terindeks Scopus kuartil Q2 dan Q3 serta jurnal nasional terakreditasi Sinta 2, terbitan 2019 sampai 2024, yang menjadi landasan perancangan produk ini. Referensi yang membahas RSA hanya dipakai sebagai bahan kajian penelitian terdahulu dan tidak berarti RSA diimplementasikan pada produk ini, sesuai arahan dosen pada subbab 1.1.

[1] Alanzy, M., Alomrani, R., Alqarni, B., & Almutairi, S. (2023). Image steganography using LSB and hybrid encryption algorithms. Applied Sciences, 13(21), 11771. https://doi.org/10.3390/app132111771

[2] Islam, M. R., Tanni, T. R., Parvin, S., Sultana, M. J., & Siddiqa, A. (2021). A modified LSB image steganography method using filtering algorithm and stream of password. Information Security Journal: A Global Perspective, 30(6), 359-370. https://doi.org/10.1080/19393555.2020.1854902

[3] Nie, S. A., Sulong, G., Ali, R., & Abel, A. (2019). The use of least significant bit (LSB) and knight tour algorithm for image steganography of cover image. International Journal of Electrical and Computer Engineering, 9(6), 5218-5226. https://doi.org/10.11591/ijece.v9i6.pp5218-5226

[4] Purwanto, Marjuni, A., Astuti, E. Z., Sari, C. A., Rijati, N., Andono, P. N., & Sarker, M. K. (2024). An image encryption based on Fibonacci sequence and fusion of advanced encryption standard-least significant bit method. TELKOMNIKA, 22(6), 1517-1528. https://doi.org/10.12928/TELKOMNIKA.v22i6.26078

[5] Sari, C. A., Ardiansyah, G., Setiadi, D. R. I. M., & Rachmawanto, E. H. (2019). An improved security and message capacity using AES and Huffman coding on image steganography. TELKOMNIKA, 17(5), 2400-2409. https://doi.org/10.12928/TELKOMNIKA.v17i5.9570

[6] AbdelWahab, O. F., Hussein, A. I., Hamed, H. F. A., Kelash, H. M., Khalaf, A. A. M., & Ali, H. M. (2019). Hiding data in images using steganography techniques with compression algorithms. TELKOMNIKA, 17(3), 1168-1175. https://doi.org/10.12928/TELKOMNIKA.v17i3.12230

[7] Rantelinggi, P. H., & Saputra, E. (2020). Algoritma kriptografi Triple DES dan steganografi LSB sebagai metode gabungan dalam keamanan data. Jurnal Teknologi Informasi dan Ilmu Komputer, 7(4), 661-666. https://doi.org/10.25126/jtiik.2020741838

[8] Mido, A. R., & Ujianto, E. I. H. (2022). Analisis pengaruh citra terhadap kombinasi kriptografi RSA dan steganografi LSB. Jurnal Teknologi Informasi dan Ilmu Komputer, 9(2), 279-286. https://doi.org/10.25126/jtiik.2022914852
