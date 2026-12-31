"""Modul hitung MSE dan PSNR manual, tanpa library.

Tanggung jawab modul ini, sesuai PRD v1.3 subbab 7.7:
- MSE adalah rata-rata kuadrat selisih nilai byte kanal warna antara
  gambar asli dan gambar stego.
- PSNR dihitung dari MSE dengan rumus PSNR = 10 x log10(255^2 / MSE)
  dalam satuan desibel (dB).
- Nilai PSNR di atas 40 dB lazim dianggap menunjukkan perubahan yang
  tidak terlihat, sejalan dengan hasil penelitian referensi pada PRD
  Bab 12.

Modul yang boleh dipakai di sini: math untuk logaritma pada PSNR.
"""

import math

# Nilai piksel maksimum untuk gambar 8 bit per kanal warna.
MAX_PIXEL_VALUE = 255

# Target PSNR pada kasus uji utama, sesuai PRD Bab 3 dan Bab 9.
TARGET_PSNR_DB = 40


def compute_mse(image_a, image_b):
    """Hitung MSE antara dua gambar dengan ukuran yang sama.

    MSE adalah rata-rata kuadrat selisih nilai byte kanal warna antara
    gambar asli dan gambar stego. Kedua gambar harus berukuran sama.
    """
    # TODO: hitung rata-rata kuadrat selisih byte kanal warna dari
    # kedua gambar.
    raise NotImplementedError("compute_mse belum diimplementasikan")


def compute_psnr(mse):
    """Hitung PSNR dalam dB dari nilai MSE.

    Rumus yang dipakai adalah PSNR = 10 x log10(255^2 / MSE).
    Apabila MSE bernilai 0, kedua gambar sama persis dan PSNR dianggap
    tak terhingga, jadi kembalikan nilai tak terhingga dari math.inf.
    """
    # TODO: hitung PSNR dengan rumus di atas memakai math.log10.
    raise NotImplementedError("compute_psnr belum diimplementasikan")
