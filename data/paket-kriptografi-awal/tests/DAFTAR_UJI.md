# Daftar Uji U-01 sampai U-12

Daftar uji ini diambil dari PRD v1.3 Bab 9, tanpa perubahan. Produk dianggap selesai apabila seluruh kasus uji U-01 sampai U-12 lolos, hasil MSE dan PSNR tercatat dalam tabel pengujian, dan penelusuran seluruh pernyataan impor membuktikan bahwa tidak ada RSA, modul kriptografi selain hashlib untuk fungsi hash, atau modul gambar yang terimpor di seluruh kode.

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

## Pemetaan uji ke fase pengerjaan

Pemetaan ini mengikuti PRD Bab 11.

| Fase | Uji yang dibuktikan |
| --- | --- |
| 1 | U-01, U-02, U-12 |
| 2 | U-03 pada satu gambar |
| 3 | U-04 sampai U-08 |
| 4 | Alur Bab 5 PRD dapat dijalankan penuh |
| 5 | U-09 sampai U-11 |

## Catatan

- Vektor uji FIPS-197 untuk U-01 dan U-02 sudah tersedia di `test_aes_vectors.py`. Uji enkripsi dan dekripsi di berkas itu ditandai skip sampai `aes.py` selesai diisi pada fase 1.
- Uji U-12 sudah ditulis sebagai kode di `test_key_derivation.py`, ditandai skip sampai `derive_key` pada `aes.py` selesai diisi pada fase 1, seperti pola pada `test_aes_vectors.py`. Uji U-03 sampai U-11 belum ditulis sebagai kode. Tulis uji tersebut pada fase yang sesuai, memakai gambar dan pesan uji pada folder `data/`.
- Pesan uji ada tiga, yaitu pendek 23 karakter, sedang 186 karakter, dan panjang 751 karakter. Gambar uji ada tujuh, yaitu warna 256 x 256, warna 512 x 512, warna 1024 x 1024, gelap 512 x 512, terang 512 x 512, abu 512 x 512, dan tekstur 512 x 512.
