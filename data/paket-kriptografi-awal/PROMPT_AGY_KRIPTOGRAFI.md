# PROMPT_AGY_KRIPTOGRAFI.md: Perintah Kerja untuk Agentic AI

Berkas ini adalah perintah kerja untuk agentic AI yang membantu menulis kode project Steganografi Gambar LSB + AES Manual. Baca `README.md`, `PRD.md`, dan `AGENTS.md` terlebih dahulu sebelum menulis satu baris kode pun. Apabila ada konflik, urutan yang dipakai adalah catatan dosen pada PRD v1.3 subbab 1.1 dan keputusan kelompok yang sudah dikunci pada PRD v1.3 subbab 1.2, lalu `AGENTS.md`, lalu `PRD.md`, lalu berkas ini.

## Project secara singkat

Aplikasi desktop Python untuk menyembunyikan pesan teks di dalam gambar BMP 24 bit. Pesan dienkripsi dulu dengan AES yang ditulis manual, lalu hasil enkripsi disisipkan ke bit LSB piksel gambar. GUI Tkinter dua tab wajib ada, yaitu Sisipkan Pesan dan Ambil Pesan. Target PSNR di atas 40 dB pada kasus utama. Acuan lengkap ada di `PRD.md`.

## Kelompok (PRD v1.3 subbab 11.1)

| Anggota | Bagian dan modul | Branch | FR dan uji |
| --- | --- | --- | --- |
| M. Jottie Ramadhan Putu Sigit (NIM A11.2024.16048) | Kriptografi, `aes.py` | `feat/aes-128` | FR-04, FR-08, FR-09. Uji U-01, U-02, U-12, dan U-04 |
| Najwa Handaria Suparna | Steganografi dan BMP, `bmp.py` dan `stego.py` | `feat/bmp-lsb` | FR-01, FR-02, FR-05, FR-06, FR-07, FR-10. Uji U-03, U-05, U-06, dan U-07 |
| Yola Enova Sabilla | Antarmuka, pengukuran, dan pengujian akhir, `main.py` dan `metrics.py` | `feat/gui-metrics` | FR-03, FR-11, FR-12, serta integrasi seluruh FR. Uji U-03 sampai U-11 |

Kerjakan sesuai fase dan modul yang menjadi tanggung jawab fase itu, mengikuti pembagian di atas. Jangan menulis kode untuk modul anggota lain tanpa persetujuan kelompok.

## Aturan yang tidak boleh dilanggar

1. Jangan pakai library kripto apa pun (`Crypto`, `cryptography`, dan sejenisnya). Jangan pakai RSA dan jangan mengimplementasikan RSA.
2. Jangan pakai library gambar apa pun (`PIL`, `OpenCV`, dan sejenisnya). BMP dibaca dan ditulis manual.
3. `hashlib` hanya boleh dipakai untuk fungsi hash, yaitu penurunan kunci SHA-256 pada `derive_key`: `hashlib.sha256(password.encode("utf-8")).digest()[:16]`. Izin dosen tidak berlaku untuk enkripsi, dekripsi, pembacaan BMP, atau penyisipan LSB.
4. Enkripsi dan dekripsi plaintext harus AES manual, tanpa library.
5. Hanya modul pustaka standar yang diizinkan, yaitu struct, os, math, tkinter, dan hashlib khusus untuk hash.
6. Jangan mengubah format yang sudah disepakati, yaitu header 25 byte, urutan BGR, penyisipan berurutan dari piksel pertama, dan bit paling signifikan setiap byte data diambil terlebih dahulu.
7. Jangan kerja langsung di branch `main`. Jangan push ke repo apa pun. Serahkan hasil kerja sebagai berkas untuk dicek dulu.

## Keputusan yang sudah dikunci

TIDAK ADA LAGI KEPUTUSAN YANG MENUNGGU KESEPAKATAN KELOMPOK. Pada 20 Desember 2026 kelompok mengunci tiga keputusan berikut (PRD v1.3 subbab 1.2), dan ketiganya berlaku sebagai ketetapan, bukan lagi opsi. Tulis kode mengikuti ketetapan ini.

1. AES-128, kunci 16 byte dengan 10 putaran, ditulis manual dan dibuktikan dengan vektor uji FIPS-197.
2. Mode CBC dengan IV acak 16 byte pada setiap penyisipan, dibuat dengan `os.urandom(16)` dan disimpan pada header.
3. Penurunan kunci dari password dengan SHA-256 melalui `hashlib`, yaitu `hashlib.sha256(password.encode("utf-8")).digest()[:16]` sebagai kunci 16 byte. Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai.

Keterbatasan yang harus dicatat dengan jujur: SHA-256 satu kali tanpa salt dan tanpa pengulangan bukan fungsi penurunan kunci khusus password seperti PBKDF2, sehingga password yang lemah tetap dapat ditebak dengan percobaan berulang. Keterbatasan ini dicatat apa adanya pada PRD Bab 10 dan diterima untuk kebutuhan pembelajaran tugas akhir ini. Jangan menambahkan salt, pengulangan, atau PBKDF2 sendiri tanpa persetujuan kelompok.

## Cara kerja bertahap

Kerjakan SATU FASE PRD Bab 11 sampai tuntas, lalu BERHENTI untuk dicek kelompok sebelum lanjut ke fase berikutnya. Jangan lompat fase dan jangan mengerjakan dua fase sekaligus.

| Fase | Pekerjaan | Bukti selesai |
| --- | --- | --- |
| 1 | Modul AES manual beserta uji vektor FIPS-197 dan penurunan kunci SHA-256 | U-01, U-02, dan U-12 lolos |
| 2 | Modul BMP dan penyisipan LSB | U-03 lolos pada satu gambar |
| 3 | Header, kapasitas, dan penanganan kesalahan | U-04 sampai U-08 lolos |
| 4 | Antarmuka Tkinter dua tab dan penelusuran alur GUI ke modul inti | Alur Bab 5 PRD dapat dijalankan penuh dan proses di balik setiap tombol dapat dijelaskan kelompok |
| 5 | Pengujian lengkap dan pencatatan MSE serta PSNR | U-09 sampai U-11 lolos, tabel hasil terisi |
| 6 | Penulisan laporan berdasarkan hasil pengujian | Laporan selesai dengan data pengujian nyata |

Pada setiap fase, ikuti langkah berikut.

1. Baca ulang bagian PRD dan `AGENTS.md` yang terkait dengan fase itu.
2. Tulis atau lengkapi hanya modul yang menjadi tanggung jawab fase itu, mengikuti nama fungsi yang disepakati pada `AGENTS.md` bagian 5.
3. Jalankan uji yang terkait dengan fase itu. Uji yang gagal harus diperbaiki sampai lolos sebelum fase dinyatakan selesai.
4. Jalankan pemeriksaan impor di seluruh kode dan pastikan tidak ada impor terlarang.
5. BERHENTI. Serahkan daftar uji yang lolos, daftar uji yang belum lolos beserta sebabnya, dan daftar berkas yang diubah. Tunggu kelompok mengecek sebelum lanjut ke fase berikutnya.

## Syarat sebelum menyerahkan hasil

Sebelum menyerahkan hasil satu fase, semua syarat di bawah ini harus terpenuhi.

1. Semua uji yang sudah ditulis untuk fase itu lolos, yaitu U-01 dan U-02 pada fase 1, dan seterusnya sesuai tabel fase di atas.
2. Tidak ada impor terlarang di seluruh kode, yaitu tidak ada `Crypto`, `cryptography`, `PIL`, `OpenCV`, dan tidak ada RSA.
3. Modul inti dapat diuji tanpa membuka GUI.
4. Setiap tahapan AES diberi komentar singkat yang menjelaskan apa yang dilakukan tahap itu.
5. Tidak ada fitur di luar PRD yang ditambahkan tanpa persetujuan kelompok.
6. Tidak ada keputusan yang dipilih secara diam-diam di luar ketetapan yang sudah dikunci pada PRD v1.3 subbab 1.2. Apabila ada keraguan, sebutkan secara terbuka pada laporan penyerahan.

## Penyerahan hasil

Serahkan hasil dalam bentuk daftar berikut, bukan hanya kode.

1. Daftar berkas yang dibuat atau diubah pada fase ini.
2. Daftar uji yang lolos beserta perintah yang dipakai untuk menjalankannya.
3. Daftar uji yang belum lolos beserta sebabnya, apabila ada.
4. Daftar keputusan yang dipakai, yaitu tiga ketetapan pada PRD v1.3 subbab 1.2, apabila relevan dengan fase ini.
5. Hal yang perlu dicek kelompok secara khusus pada fase ini.

Jangan push ke repo, jangan membuat Pull Request, dan jangan mengubah branch. Kelompok yang memutuskan kapan hasil kerja masuk ke repo.
