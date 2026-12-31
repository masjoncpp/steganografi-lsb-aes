# Data Uji: Gambar BMP dan Pesan Uji

Paket gambar penampung dan pesan uji untuk tugas akhir Kriptografi, Steganografi Gambar LSB + AES manual.

## Isi folder

| Berkas | Ukuran | Kegunaan |
| --- | --- | --- |
| warna-256x256.bmp | 256 x 256 | Gambar berwarna kecil, kapasitas paling kecil |
| warna-512x512.bmp | 512 x 512 | Gambar berwarna standar untuk uji utama |
| warna-1024x1024.bmp | 1024 x 1024 | Gambar berwarna besar, kapasitas paling besar |
| gelap-512x512.bmp | 512 x 512 | Gambar gelap, untuk melihat apakah perubahan LSB terlihat di area gelap |
| terang-512x512.bmp | 512 x 512 | Gambar terang, untuk melihat apakah perubahan LSB terlihat di area terang |
| abu-512x512.bmp | 512 x 512 | Gambar grayscale, hanya satu kanal warna yang berubah |
| tekstur-512x512.bmp | 512 x 512 | Gambar bertekstur kasar, kasus paling sulit untuk disembunyikan |
| pesan-uji.txt | | Tiga pesan uji, yaitu pendek 23 karakter, sedang 186 karakter, dan panjang 751 karakter |

Semua gambar adalah BMP 24 bit tanpa kompresi. BMP tidak dikompresi, jadi bit LSB tidak rusak saat disimpan. Jangan pakai JPEG sebagai gambar penampung, karena kompresi JPEG merusak bit LSB.

## Kapasitas LSB (1 bit per kanal warna)

Tabel di bawah ini diambil dari PRD v1.3 subbab 7.6, bukan hasil hitung ulang. Kapasitas kotor dihitung dari jumlah piksel dikali 3 kanal warna, dibagi 8 untuk menjadi byte. Kapasitas bersih adalah kapasitas kotor dikurangi overhead header 25 byte.

| Ukuran gambar | Kapasitas kotor | Kapasitas bersih |
| --- | --- | --- |
| 256 x 256 | 24.576 byte (24 KB) | 24.551 byte |
| 512 x 512 | 98.304 byte (96 KB) | 98.279 byte |
| 1024 x 1024 | 393.216 byte (384 KB) | 393.191 byte |

Pesan terpanjang di `pesan-uji.txt` hanya 751 karakter, jadi muat di semua gambar di paket ini, termasuk yang 256 x 256.

## Cara pakai

1. Enkripsi salah satu pesan di `pesan-uji.txt` dengan AES manual.
2. Sisipkan hasil enkripsi ke bit LSB salah satu gambar BMP.
3. Hitung PSNR dan MSE antara gambar asli dan gambar stego.
4. Ekstrak kembali pesannya, lalu dekripsi dengan kunci yang benar dan kunci yang salah, dan catat hasilnya.

## Catatan

Gambar-gambar ini dibuat sintetis (gradien warna dan bentuk acak) khusus untuk pengujian, bukan foto asli. Untuk laporan, boleh ditambah foto sendiri yang diubah ke BMP 24 bit, asal ukurannya dicatat dan kapasitasnya dihitung ulang dengan rumus di atas.
