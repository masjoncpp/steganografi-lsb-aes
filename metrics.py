"""Modul perhitungan kualitas gambar (MSE dan PSNR) secara manual.

Tanggung jawab modul ini, sesuai PRD v1.3 subbab 7.1 dan 7.7:
- Menghitung Mean Squared Error (MSE) sebagai rata-rata kuadrat selisih
  nilai byte kanal warna antara gambar asli dan gambar stego.
- Menghitung Peak Signal-to-Noise Ratio (PSNR) dalam satuan desibel (dB)
  dengan rumus 10 x log10(255^2 / MSE).
- Menolak masukan yang tidak valid dengan pesan kesalahan yang jelas.

Library yang dipakai di modul ini hanya math dari pustaka standar Python.
Tidak memakai library gambar, library kriptografi, atau hashlib.
"""

import math

from bmp import BmpImage

# Nilai maksimum satu byte kanal warna pada gambar BMP 24 bit (8 bit per kanal).
MAX_PIXEL_VALUE = 255

# Kuadrat nilai maksimum piksel (255^2 = 65025) sebagai pembilang rumus PSNR.
MAX_PIXEL_SQUARED = MAX_PIXEL_VALUE * MAX_PIXEL_VALUE

# Faktor pengali desibel pada rumus PSNR = 10 * log10(255^2 / MSE).
PSNR_LOG_FACTOR = 10.0


def _validate_bmp_image(image, name):
    """Pastikan objek masukan berupa instance BmpImage yang valid."""
    if not isinstance(image, BmpImage):
        raise TypeError(f"{name} harus berupa objek BmpImage")


def compute_mse(image_a, image_b):
    """Hitung Mean Squared Error (MSE) antara dua gambar BMP 24 bit.

    MSE adalah rata-rata kuadrat selisih nilai byte setiap kanal warna
    (biru, hijau, merah) pada seluruh piksel kedua gambar.
    """
    _validate_bmp_image(image_a, "Gambar pertama")
    _validate_bmp_image(image_b, "Gambar kedua")

    if image_a.width != image_b.width or image_a.height != image_b.height:
        raise ValueError(
            "Dimensi kedua gambar harus sama untuk menghitung MSE: "
            f"gambar pertama {image_a.width}x{image_a.height}, "
            f"gambar kedua {image_b.width}x{image_b.height}"
        )

    pixels_a = image_a.pixels
    pixels_b = image_b.pixels
    total_channels = len(pixels_a)

    if total_channels != len(pixels_b) or total_channels == 0:
        raise ValueError(
            "Data piksel kedua gambar harus sama panjang dan tidak boleh kosong"
        )

    # Jika seluruh byte kanal warna identik, selisih kuadrat pasti 0.
    if pixels_a == pixels_b:
        return 0.0

    # Jumlahkan kuadrat selisih pada setiap byte kanal warna (B, G, R).
    squared_error_sum = 0
    for val_a, val_b in zip(pixels_a, pixels_b):
        diff = val_a - val_b
        squared_error_sum += diff * diff

    return squared_error_sum / total_channels


def compute_psnr(mse):
    """Hitung Peak Signal-to-Noise Ratio (PSNR) dalam satuan desibel (dB).

    Rumus sesuai PRD subbab 7.7:
        PSNR = 10 * log10(255^2 / MSE)

    Jika MSE bernilai 0 (kedua gambar identik tanpa selisih piksel),
    mengembalikan math.inf untuk menunjukkan kemiripan sempurna.
    """
    if not isinstance(mse, (int, float)) or isinstance(mse, bool):
        raise TypeError("Nilai MSE harus berupa angka (int atau float)")
    if math.isnan(mse) or math.isinf(mse):
        raise ValueError("Nilai MSE harus berupa angka berhingga yang valid")
    if mse < 0:
        raise ValueError(f"Nilai MSE tidak boleh negatif, diterima {mse}")

    if mse == 0:
        return math.inf

    return PSNR_LOG_FACTOR * math.log10(MAX_PIXEL_SQUARED / mse)
