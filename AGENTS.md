# AGENTS.md: Aturan Kerja untuk AI dan Anggota Kelompok

Berkas ini adalah aturan kerja yang mengikat untuk agentic AI yang menulis kode project ini dan untuk anggota kelompok yang mereviewnya. Apabila ada konflik dengan kebiasaan lain, aturan di berkas ini yang dipakai, dan di atasnya lagi adalah catatan dosen pada PRD v1.3 subbab 1.1, dan keputusan kelompok yang sudah dikunci pada PRD v1.3 subbab 1.2.

## Kelompok (PRD v1.3 subbab 11.1)

| Anggota | Bagian dan modul | Branch | FR dan uji |
| --- | --- | --- | --- |
| M. Jottie Ramadhan Putu Sigit (NIM A11.2024.16048) | Kriptografi, `aes.py` | `feat/aes-128` | FR-04, FR-08, FR-09. Uji U-01, U-02, U-12, dan U-04 |
| Najwa Handaria Suparna | Steganografi dan BMP, `bmp.py` dan `stego.py` | `feat/bmp-lsb` | FR-01, FR-02, FR-05, FR-06, FR-07, FR-10. Uji U-03, U-05, U-06, dan U-07 |
| Yola Enova Sabilla | Antarmuka, pengukuran, dan pengujian akhir, `main.py` dan `metrics.py` | `feat/gui-metrics` | FR-03, FR-11, FR-12, serta integrasi seluruh FR. Uji U-03 sampai U-11 |

## 1. Bahasa dan versi Python

- Python 3.10 atau lebih baru.
- Berjalan di Windows dan Linux tanpa instalasi paket tambahan.
- Kode dan komentar memakai bahasa Indonesia yang sederhana, agar mudah dijelaskan pada laporan dan presentasi.
- Nama modul, fungsi, dan variabel memakai bahasa Inggris yang singkat dan jelas, mengikuti nama yang disepakati pada bagian 5 berkas ini.

## 2. Library yang boleh dan yang dilarang

### Boleh dipakai, hanya dari pustaka standar Python

| Modul | Kegunaan |
| --- | --- |
| struct | Membaca dan menulis byte header BMP |
| os | Berkas dan byte acak untuk IV |
| math | Logaritma pada perhitungan PSNR |
| tkinter | Antarmuka grafis dua tab |
| hashlib | Hanya untuk fungsi hash, yaitu penurunan kunci SHA-256 pada `derive_key` (lihat bagian 4). Tidak boleh untuk enkripsi, dekripsi, BMP, atau LSB |

### Dilarang keras

- `Crypto` dan `cryptography`, yaitu library kriptografi apa pun.
- RSA, baik sebagai library maupun implementasi sendiri.
- `PIL`, `Pillow`, `OpenCV`, dan library gambar apa pun. BMP dibaca dan ditulis manual.
- Library lain di luar daftar boleh di atas, kecuali disetujui kelompok dan dicatat di sini.
- `hashlib` dilarang dipakai untuk enkripsi, dekripsi, pembacaan BMP, dan penyisipan LSB. Izin dosen hanya berlaku untuk fungsi hash.

Sebelum menyerahkan hasil kerja, jalankan pemeriksaan impor di seluruh kode dan pastikan tidak ada impor terlarang. Pemeriksaan ini adalah bagian dari kriteria selesai PRD Bab 9.

## 3. Aturan penulisan kode

- Setiap modul inti (`aes.py`, `bmp.py`, `stego.py`, `metrics.py`) harus bisa diuji tanpa membuka GUI. Logika tidak boleh dicampur ke dalam kode antarmuka.
- Setiap tahapan AES diberi komentar singkat yang menjelaskan apa yang dilakukan tahap itu, agar dapat dijelaskan pada laporan.
- Fungsi menerima masukan yang jelas dan mengembalikan hasil yang jelas. Masukan tidak valid ditolak dengan pesan kesalahan yang menyebut sebabnya, bukan dengan hasil yang rusak diam-diam.
- Jangan menulis angka ajaib tanpa penjelasan. Konstanta seperti ukuran header 25 byte, ukuran blok AES 16 byte, dan magic `STEG` ditulis sebagai konstanta bernama di awal modul yang memakainya.
- Jangan mengubah format yang sudah disepakati, yaitu header 25 byte, urutan BGR, penyisipan berurutan dari piksel pertama, dan bit paling signifikan setiap byte data diambil terlebih dahulu.

## 4. Keputusan yang sudah dikunci

TIDAK ADA LAGI KEPUTUSAN YANG MENUNGGU KESEPAKATAN KELOMPOK. Pada 20 Desember 2026 kelompok mengunci tiga keputusan berikut (PRD v1.3 subbab 1.2), dan ketiganya berlaku sebagai ketetapan, bukan lagi opsi. Tulis kode mengikuti ketetapan ini, jangan memilih yang lain secara diam-diam.

1. Ukuran kunci AES: AES-128, kunci 16 byte dengan 10 putaran, ditulis manual dan dibuktikan dengan vektor uji FIPS-197 (PRD subbab 7.2). Jangan menulis kode untuk ukuran kunci lain.
2. Mode operasi AES: CBC dengan IV acak 16 byte pada setiap penyisipan, dibuat dengan `os.urandom(16)` dan disimpan pada header (PRD subbab 7.2 dan 7.4). Jangan menulis kode untuk mode lain.
3. Penurunan kunci dari password: SHA-256 melalui `hashlib`, yaitu `hashlib.sha256(password.encode("utf-8")).digest()[:16]` sebagai kunci 16 byte (PRD subbab 7.3). Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai. Fungsi `derive_key` pada `aes.py` memakai rumus ini, dan kebenarannya dibuktikan pada kasus uji U-12.

Keterbatasan yang harus dicatat dengan jujur: SHA-256 satu kali tanpa salt dan tanpa pengulangan bukan fungsi penurunan kunci khusus password seperti PBKDF2, sehingga password yang lemah tetap dapat ditebak dengan percobaan berulang. Keterbatasan ini dicatat apa adanya pada PRD Bab 10 dan diterima untuk kebutuhan pembelajaran tugas akhir ini.

## 5. Nama fungsi dan format yang disepakati

Nama fungsi di bawah ini sudah disepakati dan dipakai bersama antar modul. Jangan mengganti namanya tanpa persetujuan kelompok, karena modul Sigit, Najwa, dan Yola saling memanggil.

### aes.py

| Fungsi | Kegunaan |
| --- | --- |
| key_expansion(key) | Mengembangkan kunci 16 byte menjadi kunci tiap putaran |
| sub_bytes(state) | SubBytes dengan S-Box |
| inv_sub_bytes(state) | Invers SubBytes |
| shift_rows(state) | ShiftRows |
| inv_shift_rows(state) | Invers ShiftRows |
| mix_columns(state) | MixColumns dengan perkalian Galois Field GF(2^8) |
| inv_mix_columns(state) | Invers MixColumns |
| add_round_key(state, round_key) | AddRoundKey |
| encrypt_block(block, round_keys) | Enkripsi satu blok 16 byte |
| decrypt_block(block, round_keys) | Dekripsi satu blok 16 byte |
| encrypt_cbc(plaintext, key, iv) | Enkripsi CBC dengan padding PKCS#7 |
| decrypt_cbc(ciphertext, key, iv) | Dekripsi CBC dengan pemeriksaan padding PKCS#7 |
| pad_pkcs7(data) | Menambah padding PKCS#7 |
| unpad_pkcs7(data) | Menghapus dan memeriksa padding PKCS#7 |
| generate_iv() | Membuat IV acak 16 byte dengan os.urandom |
| derive_key(password) | Mengubah password menjadi kunci 16 byte dengan SHA-256 lewat `hashlib`, yaitu `hashlib.sha256(password.encode("utf-8")).digest()[:16]` (lihat bagian 4, sudah dikunci) |

### bmp.py

| Fungsi | Kegunaan |
| --- | --- |
| read_bmp(path) | Membaca BMP 24 bit tanpa kompresi menjadi objek BmpImage |
| write_bmp(path, image) | Menulis objek BmpImage menjadi berkas BMP 24 bit |

Objek `BmpImage` menyimpan lebar, tinggi, dan data piksel dalam urutan BGR sesuai berkas, tanpa byte padding baris.

### stego.py

| Fungsi | Kegunaan |
| --- | --- |
| capacity_gross(width, height) | Kapasitas kotor dalam byte, yaitu jumlah piksel dikali 3 kanal warna dibagi 8 |
| capacity_net(width, height) | Kapasitas bersih dalam byte, yaitu kapasitas kotor dikurangi 25 byte header |
| build_header(iv, ciphertext_length) | Membentuk header 25 byte |
| parse_header(data) | Membaca header 25 byte menjadi magic, versi, IV, dan panjang ciphertext |
| embed_data(image, data) | Menyisipkan byte data ke LSB piksel, berurutan dari piksel pertama |
| extract_data(image, length) | Mengambil byte data dari LSB piksel |

### metrics.py

| Fungsi | Kegunaan |
| --- | --- |
| compute_mse(image_a, image_b) | Rata-rata kuadrat selisih byte kanal warna |
| compute_psnr(mse) | PSNR dalam dB, dihitung dari MSE dengan rumus 10 x log10(255^2 / MSE) |

### main.py

Kelas `AplikasiStego` adalah GUI Tkinter dengan dua tab, yaitu Sisipkan Pesan dan Ambil Pesan. Metode `buat_tab_sisipkan` membangun tab pertama, dan metode `buat_tab_ambil` membangun tab kedua. Setiap tombol hanya memanggil fungsi dari modul inti di atas, dan tidak berisi logika kriptografi atau steganografi sendiri.

### Format header 25 byte

| Bagian | Ukuran | Isi |
| --- | --- | --- |
| Magic | 4 byte | Penanda tetap STEG |
| Versi | 1 byte | Versi format, bernilai 1 |
| IV | 16 byte | Initialization Vector untuk dekripsi CBC |
| Panjang ciphertext | 4 byte | Panjang hasil enkripsi dalam byte, urutan big-endian |

Total overhead header adalah 25 byte. Kapasitas bersih gambar adalah kapasitas kotor dikurangi 25 byte.

## 6. Alur kerja Git

- Jangan kerja langsung di branch `main`.
- Setiap anggota kerja di branch fiturnya masing-masing, yaitu `feat/aes-128` untuk Sigit, `feat/bmp-lsb` untuk Najwa Handaria Suparna, dan `feat/gui-metrics` untuk Yola Enova Sabilla.
- Sebelum Pull Request, tarik dulu `main` terbaru supaya tidak konflik.
- Buat Pull Request ke `main`. Anggota lain review dulu, cek uji yang terkait, dan cek tidak ada impor terlarang.
- Kalau lolos, merge, lalu hapus branch-nya.
- Urutan merge yang paling aman adalah AES dulu, lalu BMP dan LSB, terakhir GUI.
- Jangan push hasil kerja ke repo sebelum kelompok meminta. Serahkan hasil kerja sebagai berkas untuk dicek dulu.

Perintah awal, satu baris satu perintah:

```text
git clone https://github.com/masjoncpp/steganografi-lsb-aes.git
cd steganografi-lsb-aes
git checkout feat/aes-128
```

Ganti `feat/aes-128` dengan branch masing-masing.

## 7. Syarat pemahaman GUI

GUI Tkinter dua tab wajib ada sesuai catatan dosen, dan GUI bukan untuk demo semata. Setiap anggota kelompok harus mampu menjelaskan proses di balik setiap tombol, yaitu penurunan kunci dari password, enkripsi atau dekripsi AES, penyisipan atau ekstraksi LSB, serta perhitungan MSE dan PSNR.

Karena itu, setiap tombol di GUI harus bisa ditelusuri ke satu pemanggilan fungsi modul inti yang jelas, dan alur dari tombol ke modul inti harus dapat dijelaskan tanpa membuka kode GUI itu sendiri. Jangan menyembunyikan logika di dalam fungsi tombol, dan jangan membuat tombol yang prosesnya tidak dapat dijelaskan.

## 8. Cara kerja bertahap dan penyerahan

- Kerjakan satu fase PRD Bab 11 sampai tuntas, lalu BERHENTI untuk dicek kelompok sebelum lanjut ke fase berikutnya.
- Sebelum menyerahkan hasil satu fase, jalankan semua uji yang sudah ditulis untuk fase itu dan pastikan semuanya lolos.
- Serahkan daftar uji yang lolos, daftar uji yang belum lolos beserta sebabnya, dan daftar berkas yang diubah.
- Jangan menambahkan fitur di luar PRD tanpa persetujuan kelompok.
