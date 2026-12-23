"""Modul steganografi LSB dan pengelolaan header 25 byte.

Tanggung jawab modul ini, sesuai PRD v1.3 subbab 7.1, 7.4, 7.5, dan 7.6:
- Menghitung kapasitas kotor dan kapasitas bersih gambar BMP 24 bit.
- Membentuk dan membaca header 25 byte (magic STEG, versi, IV, panjang ciphertext).
- Menyisipkan byte data ke bit paling tidak signifikan (LSB) tiap byte kanal warna BGR
  secara berurutan dari piksel pertama, dengan bit paling signifikan setiap byte data
  diambil terlebih dahulu.
- Mengekstrak byte data dari LSB piksel dengan urutan yang sama.

Library yang dipakai di modul ini hanya struct dari pustaka standar Python.
Tidak memakai hashlib, library kriptografi, atau library gambar.
"""

import struct

from bmp import BmpImage

# Konstanta format header 25 byte sesuai kesepakatan PRD subbab 7.4.
HEADER_MAGIC = b"STEG"
HEADER_VERSION = 1
IV_SIZE = 16
HEADER_SIZE = 25

# Format struct big-endian header: magic (4s), versi (B), IV (16s), panjang ciphertext (I).
HEADER_FORMAT = ">4sB16sI"

# Batas maksimum panjang ciphertext yang dapat disimpan pada 4 byte unsigned big-endian.
MAX_CIPHERTEXT_LENGTH = 0xFFFFFFFF

# Konstanta perhitungan kapasitas dan operasi bit LSB.
CHANNELS_PER_PIXEL = 3
BITS_PER_BYTE = 8

# Mask 11111110b untuk mengosongkan bit LSB sebelum diisi bit pesan baru.
LSB_CLEAR_MASK = 0xFE


def _validate_dimension(value, name):
    """Pastikan dimensi gambar berupa bilangan bulat positif dan bukan boolean."""
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ValueError(f"{name} harus berupa bilangan bulat positif")


def _validate_image(image):
    """Pastikan objek gambar valid dan memiliki atribut pixels yang sesuai."""
    if not isinstance(image, BmpImage):
        raise TypeError("Objek gambar harus berupa BmpImage")


def capacity_gross(width, height):
    """Hitung kapasitas kotor gambar dalam byte.

    Rumus: (lebar x tinggi x 3 kanal warna) // 8.
    """
    _validate_dimension(width, "Lebar gambar")
    _validate_dimension(height, "Tinggi gambar")
    return (width * height * CHANNELS_PER_PIXEL) // BITS_PER_BYTE


def capacity_net(width, height):
    """Hitung kapasitas bersih gambar dalam byte setelah dikurangi header 25 byte."""
    gross = capacity_gross(width, height)
    net = gross - HEADER_SIZE
    return net if net > 0 else 0


def build_header(iv, ciphertext_length):
    """Bentuk header 25 byte berisi magic STEG, versi 1, IV, dan panjang ciphertext.

    Panjang ciphertext disimpan dalam urutan byte big-endian (4 byte).
    """
    if not isinstance(iv, (bytes, bytearray)):
        raise TypeError("IV harus berupa bytes atau bytearray")
    if len(iv) != IV_SIZE:
        raise ValueError(f"Panjang IV harus {IV_SIZE} byte, diterima {len(iv)} byte")
    if (
        not isinstance(ciphertext_length, int)
        or isinstance(ciphertext_length, bool)
        or ciphertext_length < 0
    ):
        raise ValueError("Panjang ciphertext harus berupa bilangan bulat tidak negatif")
    if ciphertext_length > MAX_CIPHERTEXT_LENGTH:
        raise ValueError(
            f"Panjang ciphertext melebihi batas header 4 byte ({MAX_CIPHERTEXT_LENGTH} byte)"
        )

    return struct.pack(
        HEADER_FORMAT,
        HEADER_MAGIC,
        HEADER_VERSION,
        bytes(iv),
        ciphertext_length,
    )


def parse_header(data):
    """Baca header 25 byte menjadi tuple (magic, version, iv, ciphertext_length).

    Menolak data yang terlalu pendek, magic bukan STEG, atau versi tidak sesuai.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("Data header harus berupa bytes atau bytearray")
    if len(data) < HEADER_SIZE:
        raise ValueError(
            f"Panjang data header kurang dari {HEADER_SIZE} byte: diterima {len(data)} byte"
        )

    magic, version, iv, ciphertext_length = struct.unpack(
        HEADER_FORMAT, bytes(data[:HEADER_SIZE])
    )
    if magic != HEADER_MAGIC:
        raise ValueError(
            "Tidak ditemukan pesan tersembunyi pada gambar ini (penanda STEG tidak cocok)"
        )
    if version != HEADER_VERSION:
        raise ValueError(
            f"Versi header tidak didukung: {version} (diharapkan versi {HEADER_VERSION})"
        )

    return magic, version, iv, ciphertext_length


def embed_data(image, data):
    """Sisipkan byte data ke LSB piksel gambar secara berurutan dari piksel pertama.

    Bit paling signifikan (MSB) dari setiap byte data disisipkan terlebih dahulu.
    Mengembalikan objek BmpImage baru sehingga gambar asli tidak berubah.
    """
    _validate_image(image)
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("Data yang disisipkan harus berupa bytes atau bytearray")

    max_bytes = len(image.pixels) // BITS_PER_BYTE
    if len(data) > max_bytes:
        raise ValueError(
            f"Data terlalu besar untuk gambar ini: butuh {len(data)} byte, "
            f"kapasitas maksimum {max_bytes} byte"
        )

    # Salin byte piksel agar gambar asli tetap utuh untuk perbandingan MSE/PSNR.
    stego_pixels = bytearray(image.pixels)
    bit_index = 0

    for byte_val in data:
        # Ambil tiap bit dari bit ke-7 (MSB) sampai bit ke-0 (LSB).
        for shift in range(BITS_PER_BYTE - 1, -1, -1):
            bit = (byte_val >> shift) & 1
            stego_pixels[bit_index] = (stego_pixels[bit_index] & LSB_CLEAR_MASK) | bit
            bit_index += 1

    return BmpImage(
        width=image.width,
        height=image.height,
        pixels=bytes(stego_pixels),
        top_down=image.top_down,
        row_padding=image.row_padding,
    )


def extract_data(image, length):
    """Ekstrak sejumlah byte data dari LSB piksel gambar mulai dari piksel pertama.

    Bit dibaca dalam urutan yang sama dengan penyisipan (MSB terlebih dahulu).
    """
    _validate_image(image)
    if not isinstance(length, int) or isinstance(length, bool) or length < 0:
        raise ValueError("Panjang data yang diekstrak harus berupa bilangan bulat tidak negatif")

    max_bytes = len(image.pixels) // BITS_PER_BYTE
    if length > max_bytes:
        raise ValueError(
            f"Panjang data yang diminta ({length} byte) melebihi kapasitas gambar ({max_bytes} byte)"
        )

    pixels = image.pixels
    result = bytearray(length)
    bit_index = 0

    for byte_pos in range(length):
        value = 0
        # Susun kembali 8 bit berturut-turut mulai dari MSB ke LSB.
        for _ in range(BITS_PER_BYTE):
            value = (value << 1) | (pixels[bit_index] & 1)
            bit_index += 1
        result[byte_pos] = value

    return bytes(result)
