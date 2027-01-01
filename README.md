# Steganografi Gambar LSB + AES-128 Manual

Tugas akhir mata kuliah Kriptografi,
Pesan dikunci dulu dengan AES-128 manual, lalu disembunyikan ke bit LSB
(*Least Significant Bit*) gambar BMP 24-bit.

Analogi sederhananya: surat dimasukkan ke brankas (AES), lalu brankas itu
disembunyikan di balik lukisan (steganografi). Orang yang melihat lukisan
tidak tahu ada brankas di baliknya, dan kalaupun menemukannya, ia tetap
tidak bisa membukanya tanpa kunci.

## Anggota kelompok

| Anggota | Bagian | Modul |
| --- | --- | --- |
| M. Jottie Ramadhan Putu Sigit (A11.2024.16048) | AES manual | `aes.py` |
| Najwa Handaria Suparna\n\n(A11.2024.16039) | BMP dan LSB | `bmp.py`, `stego.py` |
| Yola Enova Sabilla\n\n(A11.2024.16049) | GUI, pengukuran, dan pengujian akhir | `main.py`, `metrics.py` |

## Cara kerja

### Menyisipkan pesan

```
Pesan teks
  -> UTF-8 -> AES-128 (CBC, IV acak 16 byte) -> ciphertext
  -> header 25 byte (STEG + versi + IV + panjang ciphertext) + ciphertext
  -> disisipkan 1 bit ke LSB tiap byte kanal warna (B, G, R)
  -> gambar stego (BMP)
```

### Mengambil pesan

```
Gambar stego
  -> baca LSB -> header 25 byte -> IV dan panjang ciphertext
  -> ambil ciphertext -> AES-128 dekripsi (CBC) -> pesan teks
```

Satu bit data menempati LSB satu byte kanal warna, dan nilai byte kanal
berubah paling banyak 1, sehingga gambar stego hampir tidak berbeda dari
gambar aslinya. Kunci tidak pernah disimpan di gambar; kunci diturunkan
dari password setiap kali dipakai.

## Aturan library

Aturan dari dosen, dicatat sebagai keputusan yang mengikat:

- AES, pembacaan BMP, LSB, dan MSE/PSNR ditulis **manual** tanpa library.
- Satu-satunya library yang boleh dipakai adalah `hashlib`, hanya untuk
  fungsi hash SHA-256.
- Dilarang: `Crypto`, `cryptography`, `PIL`, `OpenCV`, dan RSA.
- GUI memakai `tkinter` (pustaka standar Python).

## Keputusan desain

| Keputusan | Isi |
| --- | --- |
| Algoritma | AES-128 manual, 10 putaran, mengikuti FIPS-197 |
| Mode operasi | CBC dengan IV acak 16 byte, baru setiap penyisipan |
| Kunci dari password | SHA-256 via `hashlib`, 16 byte pertama hash sebagai kunci |
| Format header | 25 byte: magic `STEG` (4), versi (1), IV (16), panjang ciphertext (4, big-endian) |
| Gambar cover | BMP 24-bit tanpa kompresi saja (JPEG merusak bit LSB) |
| Penyisipan | 1 bit per byte kanal warna, berurutan dari piksel pertama, MSB data dulu |
| Padding | PKCS#7 |

## Struktur repo

```
steganografi-lsb-aes/
├── aes.py              # AES-128 manual, CBC, PKCS#7, derive_key (Jottie)
├── bmp.py              # Baca/tulis BMP 24-bit manual (Najwa)
├── stego.py            # Header, kapasitas, embed/extract LSB (Najwa)
├── metrics.py          # MSE dan PSNR manual (Yola)
├── main.py             # GUI Tkinter dua tab (Yola)
├── data/               # 7 gambar uji BMP dan pesan-uji.txt
│   ├── warna-256x256.bmp
│   ├── warna-512x512.bmp
│   ├── warna-1024x1024.bmp
│   ├── abu-512x512.bmp
│   ├── gelap-512x512.bmp
│   ├── terang-512x512.bmp
│   ├── tekstur-512x512.bmp
│   └── pesan-uji.txt   # 3 pesan uji: pendek, sedang, panjang
├── tests/              # Uji otomatis (vektor FIPS-197, penurunan kunci)
└── README.md

```

## Cara menjalankan

Kebutuhan: Python 3.10 atau lebih baru. Tidak ada library luar yang
perlu diinstal.

```bash
git clone https://github.com/masjoncpp/steganografi-lsb-aes.git
cd steganografi-lsb-aes
```

### Menjalankan pengujian

```bash
python -m unittest tests.test_key_derivation tests.test_aes_vectors -v
```

Di Linux pakai `python3`, di Windows pakai `python` atau `py`.

### Menjalankan GUI

```bash
python main.py
```

GUI dua tab: **Sisipkan Pesan** dan **Ambil Pesan**. Kalau muncul error
`libtk` tidak ditemukan, instal dulu pustaka Tk:

- Arch Linux: `sudo pacman -S tk tcl`
- Ubuntu/Debian: `sudo apt install python3-tk`
- Windows: sudah termasuk di installer Python (pastikan opsi tcl/tk dicentang)
