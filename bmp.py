"""Modul pembacaan dan penulisan berkas BMP 24 bit tanpa kompresi.

Tanggung jawab modul ini, sesuai PRD v1.3 subbab 7.1 dan 7.5:
- Membaca berkas BMP 24 bit tanpa kompresi secara manual dari header-nya.
- Menolak berkas bukan BMP, BMP selain 24 bit, dan BMP terkompresi
  dengan pesan kesalahan yang menyebut alasannya (FR-02).
- Menangani padding baris kelipatan 4 byte tanpa memasukkannya ke data piksel.
- Menyimpan dan menulis piksel dalam urutan byte sesuai berkas, yaitu BGR.

Library yang dipakai di modul ini hanya struct dari pustaka standar Python.
Tidak memakai PIL, Pillow, OpenCV, atau library gambar lain.
"""

import struct

# Penanda awal berkas BMP yang sah ("BM").
BMP_SIGNATURE = b"BM"

# Ukuran header berkas BMP (BITMAPFILEHEADER) dalam byte.
FILE_HEADER_SIZE = 14

# Ukuran minimum header informasi gambar (BITMAPINFOHEADER) dalam byte.
DIB_HEADER_SIZE = 40

# Format struct little-endian untuk BITMAPFILEHEADER (14 byte):
# signature (2s), file_size (I), reserved1 (H), reserved2 (H), data_offset (I).
FILE_HEADER_FORMAT = "<2sIHHI"

# Format struct little-endian untuk BITMAPINFOHEADER (40 byte):
# dib_size (I), width (i), height (i), planes (H), bits_per_pixel (H),
# compression (I), image_size (I), x_ppm (i), y_ppm (i),
# colors_used (I), colors_important (I).
DIB_HEADER_FORMAT = "<IiiHHIIiiII"

# Nilai wajib untuk BMP 24 bit tanpa kompresi.
REQUIRED_PLANES = 1
REQUIRED_BITS_PER_PIXEL = 24
COMPRESSION_NONE = 0

# Setiap piksel memiliki 3 kanal warna (biru, hijau, merah / BGR).
BYTES_PER_PIXEL = 3

# Setiap baris piksel pada BMP wajib dilengkapi padding hingga kelipatan 4 byte.
ROW_ALIGNMENT = 4

# Penanda awal berkas JPEG untuk pesan kesalahan yang lebih jelas saat ditolak.
JPEG_SIGNATURE = b"\xff\xd8\xff"


def _row_padding_size(width):
    """Hitung jumlah byte padding di akhir setiap baris piksel BMP."""
    row_bytes = width * BYTES_PER_PIXEL
    return (ROW_ALIGNMENT - (row_bytes % ROW_ALIGNMENT)) % ROW_ALIGNMENT


def _validate_positive_int(value, name):
    """Pastikan nilai berupa bilangan bulat positif dan bukan boolean."""
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ValueError(f"{name} harus berupa bilangan bulat positif")


class BmpImage:
    """Representasi gambar BMP 24 bit di memori.

    Atribut utama sesuai kesepakatan kelompok:
    - width: lebar gambar dalam piksel.
    - height: tinggi gambar dalam piksel (selalu positif).
    - pixels: bytes data piksel berurutan BGR sesuai urutan baris di berkas,
      tanpa byte padding baris.

    Atribut tambahan opsional untuk menjaga keutuhan berkas saat ditulis ulang:
    - top_down: True jika header BMP asli memakai tinggi negatif (top-down).
    - row_padding: bytes padding baris asli dari berkas (panjang height * padding),
      atau None jika diisi byte nol standar.
    """

    def __init__(self, width, height, pixels, top_down=False, row_padding=None):
        _validate_positive_int(width, "Lebar gambar")
        _validate_positive_int(height, "Tinggi gambar")

        if not isinstance(pixels, (bytes, bytearray)):
            raise TypeError("Data piksel harus berupa bytes atau bytearray")

        expected_length = width * height * BYTES_PER_PIXEL
        if len(pixels) != expected_length:
            raise ValueError(
                f"Panjang data piksel harus {expected_length} byte "
                f"({width}x{height}x{BYTES_PER_PIXEL}), diterima {len(pixels)} byte"
            )

        padding_size = _row_padding_size(width)
        expected_padding_len = height * padding_size
        if row_padding is not None:
            if not isinstance(row_padding, (bytes, bytearray)):
                raise TypeError("Data padding baris harus berupa bytes atau bytearray")
            if len(row_padding) != expected_padding_len:
                raise ValueError(
                    f"Panjang padding baris harus {expected_padding_len} byte, "
                    f"diterima {len(row_padding)} byte"
                )
            row_padding = bytes(row_padding)

        self.width = width
        self.height = height
        self.pixels = bytes(pixels)
        self.top_down = bool(top_down)
        self.row_padding = row_padding

    def __eq__(self, other):
        if not isinstance(other, BmpImage):
            return NotImplemented
        return (
            self.width == other.width
            and self.height == other.height
            and self.pixels == other.pixels
            and self.top_down == other.top_down
        )


def read_bmp(path):
    """Baca berkas BMP 24 bit tanpa kompresi menjadi objek BmpImage.

    Menolak berkas yang bukan BMP, berukuran header tidak lengkap,
    bukan 24 bit per piksel, atau memakai kompresi.
    """
    with open(path, "rb") as bmp_file:
        raw = bmp_file.read()

    if len(raw) < FILE_HEADER_SIZE:
        raise ValueError(
            "Berkas bukan BMP yang valid: ukuran berkas lebih kecil dari header BMP (14 byte)"
        )

    # Periksa tanda awal berkas (magic number BMP adalah "BM").
    signature, _file_size, _res1, _res2, data_offset = struct.unpack(
        FILE_HEADER_FORMAT, raw[:FILE_HEADER_SIZE]
    )
    if signature != BMP_SIGNATURE:
        if raw.startswith(JPEG_SIGNATURE):
            raise ValueError(
                "Format berkas tidak didukung: berkas adalah JPEG, hanya BMP 24 bit tanpa kompresi yang diterima"
            )
        raise ValueError(
            "Format berkas bukan BMP: tanda header bukan 'BM'"
        )

    if len(raw) < FILE_HEADER_SIZE + DIB_HEADER_SIZE:
        raise ValueError(
            "Header informasi BMP (DIB header) tidak lengkap atau kurang dari 40 byte"
        )

    # Baca BITMAPINFOHEADER untuk mengambil dimensi, kedalaman warna, dan kompresi.
    (
        dib_size,
        width,
        raw_height,
        planes,
        bits_per_pixel,
        compression,
        _image_size,
        _x_ppm,
        _y_ppm,
        _colors_used,
        _colors_important,
    ) = struct.unpack(
        DIB_HEADER_FORMAT,
        raw[FILE_HEADER_SIZE : FILE_HEADER_SIZE + DIB_HEADER_SIZE],
    )

    if dib_size < DIB_HEADER_SIZE:
        raise ValueError(
            f"Header DIB BMP tidak didukung: ukuran {dib_size} byte (minimum {DIB_HEADER_SIZE} byte)"
        )
    if width <= 0:
        raise ValueError(f"Lebar gambar BMP tidak valid: {width}")
    if raw_height == 0:
        raise ValueError("Tinggi gambar BMP tidak valid: bernilai 0")
    if planes != REQUIRED_PLANES:
        raise ValueError(
            f"Jumlah color plane BMP tidak valid: {planes} (seharusnya {REQUIRED_PLANES})"
        )
    if bits_per_pixel != REQUIRED_BITS_PER_PIXEL:
        raise ValueError(
            f"Format BMP bukan 24 bit: berkas ini memiliki {bits_per_pixel} bit per piksel"
        )
    if compression != COMPRESSION_NONE:
        raise ValueError(
            f"Format BMP terkompresi tidak didukung: kode kompresi {compression} (hanya BI_RGB / 0)"
        )

    min_data_offset = FILE_HEADER_SIZE + dib_size
    if data_offset < min_data_offset or data_offset > len(raw):
        raise ValueError(
            f"Offset data piksel BMP tidak valid: {data_offset} byte"
        )

    top_down = raw_height < 0
    height = -raw_height if top_down else raw_height

    # Hitung ukuran setiap baris piksel beserta padding hingga kelipatan 4 byte.
    row_bytes = width * BYTES_PER_PIXEL
    padding_size = _row_padding_size(width)
    padded_row_bytes = row_bytes + padding_size
    expected_pixel_block = padded_row_bytes * height

    if len(raw) - data_offset < expected_pixel_block:
        raise ValueError(
            "Data piksel BMP terpotong atau tidak sesuai dengan dimensi gambar"
        )

    # Pisahkan data piksel BGR dan simpan byte padding baris secara terpisah
    # agar data piksel bersih dari padding, namun byte padding tetap terjaga.
    pixels = bytearray()
    row_padding = bytearray() if padding_size > 0 else None

    for row in range(height):
        row_start = data_offset + row * padded_row_bytes
        row_end = row_start + row_bytes
        pixels.extend(raw[row_start:row_end])
        if padding_size > 0:
            row_padding.extend(raw[row_end : row_end + padding_size])

    return BmpImage(
        width=width,
        height=height,
        pixels=bytes(pixels),
        top_down=top_down,
        row_padding=bytes(row_padding) if row_padding is not None else None,
    )


def write_bmp(path, image):
    """Tulis objek BmpImage menjadi berkas BMP 24 bit tanpa kompresi."""
    if not isinstance(image, BmpImage):
        raise TypeError("Objek gambar harus berupa BmpImage")

    width = image.width
    height = image.height
    row_bytes = width * BYTES_PER_PIXEL
    padding_size = _row_padding_size(width)
    padded_row_bytes = row_bytes + padding_size
    image_size = padded_row_bytes * height

    data_offset = FILE_HEADER_SIZE + DIB_HEADER_SIZE
    file_size = data_offset + image_size

    # Pertahankan tanda tinggi negatif jika gambar asal memakai format top-down.
    header_height = -height if image.top_down else height

    file_header = struct.pack(
        FILE_HEADER_FORMAT,
        BMP_SIGNATURE,
        file_size,
        0,
        0,
        data_offset,
    )
    dib_header = struct.pack(
        DIB_HEADER_FORMAT,
        DIB_HEADER_SIZE,
        width,
        header_height,
        REQUIRED_PLANES,
        REQUIRED_BITS_PER_PIXEL,
        COMPRESSION_NONE,
        image_size,
        0,
        0,
        0,
        0,
    )

    zero_padding = b"\x00" * padding_size
    with open(path, "wb") as bmp_file:
        bmp_file.write(file_header)
        bmp_file.write(dib_header)
        for row in range(height):
            row_start = row * row_bytes
            bmp_file.write(image.pixels[row_start : row_start + row_bytes])
            if padding_size > 0:
                if image.row_padding is not None:
                    pad_start = row * padding_size
                    bmp_file.write(image.row_padding[pad_start : pad_start + padding_size])
                else:
                    bmp_file.write(zero_padding)
