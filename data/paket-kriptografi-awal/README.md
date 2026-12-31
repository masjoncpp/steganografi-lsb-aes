# Steganografi Gambar LSB + AES Manual

Tugas akhir mata kuliah Kriptografi, kelompok 3 orang, Python 3.10 atau lebih baru.

## Kelompok (PRD v1.3 subbab 11.1)

| Anggota | Bagian dan modul | Branch | FR dan uji |
| --- | --- | --- | --- |
| M. Jottie Ramadhan Putu Sigit (NIM A11.2024.16048) | Kriptografi, `aes.py` | `feat/aes-128` | FR-04, FR-08, FR-09. Uji U-01, U-02, U-12, dan U-04 |
| Najwa Handaria Suparna | Steganografi dan BMP, `bmp.py` dan `stego.py` | `feat/bmp-lsb` | FR-01, FR-02, FR-05, FR-06, FR-07, FR-10. Uji U-03, U-05, U-06, dan U-07 |
| Yola Enova Sabilla | Antarmuka, pengukuran, dan pengujian akhir, `main.py` dan `metrics.py` | `feat/gui-metrics` | FR-03, FR-11, FR-12, serta integrasi seluruh FR. Uji U-03 sampai U-11 |

## Apa project ini

Aplikasi desktop untuk menyembunyikan pesan teks di dalam gambar. Pesan dienkripsi dulu dengan AES yang ditulis manual, lalu hasil enkripsi disisipkan ke bit paling tidak signifikan (LSB) dari piksel gambar BMP 24 bit. Penerima yang punya gambar stego dan password yang benar bisa mengambil kembali pesan aslinya.

Keamanan bertumpu pada dua lapis, yaitu ketidakterlihatan (orang lain tidak sadar ada pesan di dalam gambar) dan kerahasiaan (kalaupun ketahuan ada pesan, isinya tetap tidak terbaca tanpa password karena masih terenkripsi AES).

Acuan lengkap ada di `PRD.md`, yaitu salinan setia PRD v1.3. Aturan kerja untuk AI ada di `AGENTS.md`. Perintah kerja bertahap ada di `PROMPT_AGY_KRIPTOGRAFI.md`.

## Cara kerja singkat

1. Pengguna memilih gambar BMP 24 bit, menulis pesan, dan memasukkan password.
2. Password diubah menjadi kunci AES 16 byte dengan SHA-256 melalui `hashlib`, yaitu `hashlib.sha256(password.encode("utf-8")).digest()[:16]`. Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai.
3. Pesan dikodekan ke UTF-8, diberi padding PKCS#7, lalu dienkripsi AES-128 mode CBC dengan IV acak 16 byte.
4. Header 25 byte diletakkan di depan ciphertext, yaitu magic `STEG` (4 byte), versi 1 (1 byte), IV (16 byte), dan panjang ciphertext big-endian (4 byte).
5. Header dan ciphertext disisipkan bit demi bit ke LSB setiap byte kanal warna, berurutan dari piksel pertama, urutan warna BGR.
6. Gambar stego disimpan sebagai BMP baru. MSE dan PSNR dihitung untuk mengukur perubahan gambar, dengan target PSNR di atas 40 dB pada kasus utama.
7. Untuk mengambil pesan, aplikasi membaca header dari LSB, mendekripsi ciphertext dengan password yang sama, lalu menampilkan pesan asli. Password salah ditolak dengan pesan kesalahan, bukan teks acak.

## Struktur folder

| Berkas atau folder | Isi |
| --- | --- |
| README.md | Berkas ini, gambaran project dan cara jalan |
| PRD.md | Salinan setia PRD v1.3 dalam bentuk teks |
| AGENTS.md | Aturan kerja yang wajib diikuti AI dan anggota kelompok |
| PROMPT_AGY_KRIPTOGRAFI.md | Perintah kerja bertahap untuk agentic AI |
| aes.py | Kerangka modul AES-128 manual, mode CBC, padding PKCS#7 |
| bmp.py | Kerangka modul baca dan tulis BMP 24 bit manual |
| stego.py | Kerangka modul penyisipan dan ekstraksi LSB, header, kapasitas |
| metrics.py | Kerangka modul hitung MSE dan PSNR manual |
| main.py | Kerangka GUI Tkinter dua tab, Sisipkan Pesan dan Ambil Pesan |
| data/ | 7 gambar BMP uji, 3 pesan uji, dan tabel kapasitas |
| tests/test_aes_vectors.py | Vektor uji AES FIPS-197 untuk U-01 dan U-02 |
| tests/DAFTAR_UJI.md | Daftar uji U-01 sampai U-12 dari PRD |
| .gitignore | Mengabaikan gambar stego hasil uji, cache Python, dan .env |

## Cara menjalankan

Python 3.10 atau lebih baru, tanpa instalasi paket tambahan. Semua modul hanya memakai pustaka standar Python.

```text
python3 main.py
```

Untuk menjalankan uji AES setelah modul `aes.py` selesai diisi:

```text
python3 -m pytest tests/test_aes_vectors.py -v
```

Atau tanpa pytest, memakai pustaka standar saja:

```text
python3 -m unittest tests.test_aes_vectors -v
```

## Larangan terpenting

Larangan ini mengikat dan berasal dari catatan dosen pada PRD v1.3 subbab 1.1. Apabila ada bagian lain yang bertentangan, catatan dosen yang dipakai.

- Jangan pakai library kripto apa pun, yaitu `Crypto`, `cryptography`, dan sejenisnya.
- Jangan pakai RSA dan jangan mengimplementasikan RSA.
- Jangan pakai library gambar, yaitu `PIL`, `OpenCV`, dan sejenisnya. BMP dibaca dan ditulis manual.
- `hashlib` hanya boleh dipakai untuk fungsi hash, bukan untuk enkripsi, dekripsi, pembacaan BMP, atau penyisipan LSB.
- Enkripsi dan dekripsi plaintext harus AES manual, tanpa library.
- Jangan kerja langsung di branch `main`. Kerja di feature branch, lalu Pull Request ke `main`.

## Keputusan yang sudah dikunci

TIDAK ADA LAGI KEPUTUSAN YANG MENUNGGU KESEPAKATAN KELOMPOK. Pada 20 Desember 2026 kelompok mengunci tiga keputusan berikut (PRD v1.3 subbab 1.2), dan ketiganya berlaku sebagai ketetapan, bukan lagi opsi.

1. AES-128, kunci 16 byte dengan 10 putaran, ditulis manual dan dibuktikan dengan vektor uji FIPS-197.
2. Mode CBC dengan IV acak 16 byte pada setiap penyisipan, dibuat dengan `os.urandom(16)` dan disimpan pada header.
3. Penurunan kunci dari password dengan SHA-256 melalui `hashlib`, yaitu `hashlib.sha256(password.encode("utf-8")).digest()[:16]` sebagai kunci 16 byte. Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai.

Keterbatasan yang harus dicatat dengan jujur: SHA-256 satu kali tanpa salt dan tanpa pengulangan bukan fungsi penurunan kunci khusus password seperti PBKDF2, sehingga password yang lemah tetap dapat ditebak dengan percobaan berulang. Keterbatasan ini dicatat apa adanya pada PRD Bab 10 dan diterima untuk kebutuhan pembelajaran tugas akhir ini.

Keputusan GUI juga sudah dikunci, yaitu GUI Tkinter dua tab wajib ada sesuai catatan dosen. Setiap anggota kelompok harus mampu menjelaskan proses di balik setiap tombol, mulai dari password dan kunci, AES manual, header dan LSB, sampai MSE dan PSNR.

## Urutan kerja fase demi fase

Urutan ini mengikuti PRD Bab 11. Kerjakan satu fase sampai tuntas, lalu BERHENTI untuk dicek kelompok sebelum lanjut ke fase berikutnya. Jangan lompat fase dan jangan mengerjakan dua fase sekaligus.

| Fase | Pekerjaan | Bukti selesai |
| --- | --- | --- |
| 1 | Modul AES manual beserta uji vektor FIPS-197 dan penurunan kunci SHA-256 | U-01, U-02, dan U-12 lolos |
| 2 | Modul BMP dan penyisipan LSB | U-03 lolos pada satu gambar |
| 3 | Header, kapasitas, dan penanganan kesalahan | U-04 sampai U-08 lolos |
| 4 | Antarmuka Tkinter dua tab dan penelusuran alur GUI ke modul inti | Alur Bab 5 PRD dapat dijalankan penuh dan proses di balik setiap tombol dapat dijelaskan kelompok |
| 5 | Pengujian lengkap dan pencatatan MSE serta PSNR | U-09 sampai U-11 lolos, tabel hasil terisi |
| 6 | Penulisan laporan berdasarkan hasil pengujian | Laporan selesai dengan data pengujian nyata |

Pembagian anggota mengikuti PRD v1.3 subbab 11.1 dan Lembar Kerja Kelompok. Sigit memegang `aes.py` di branch `feat/aes-128` (FR-04, FR-08, FR-09). Najwa Handaria Suparna memegang `bmp.py` dan `stego.py` di branch `feat/bmp-lsb` (FR-01, FR-02, FR-05, FR-06, FR-07, FR-10). Yola Enova Sabilla memegang `main.py` dan `metrics.py` di branch `feat/gui-metrics` (FR-03, FR-11, FR-12, plus integrasi semua FR). Urutan merge yang paling aman adalah AES dulu, lalu BMP dan LSB, terakhir GUI.

## Repo

Repo GitHub `masjoncpp/steganografi-lsb-aes` (private, branch utama `main`). Tiga branch kerja sudah dibuat, yaitu `feat/aes-128`, `feat/bmp-lsb`, dan `feat/gui-metrics`. Alur kerja Git ada di `AGENTS.md`.
