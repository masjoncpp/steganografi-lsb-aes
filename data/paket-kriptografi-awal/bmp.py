"""Modul baca dan tulis BMP 24 bit manual, tanpa library gambar.

Tanggung jawab modul ini, sesuai PRD v1.3 subbab 7.5:
- Membaca berkas BMP secara manual dari header-nya, yaitu tanda BM,
  offset data piksel, lebar, tinggi, jumlah bit per piksel, dan jenis
  kompresi.
- Hanya menerima BMP 24 bit tanpa kompresi. Format lain ditolak dengan
  pesan kesalahan yang menyebut alasannya, sesuai PRD FR-02.
- Menangani padding baris piksel hingga kelipatan 4 byte. Byte padding
  tidak dipakai untuk menyisipkan data dan tidak diubah.
- Urutan byte piksel mengikuti urutan pada berkas, yaitu biru, hijau,
  lalu merah (BGR).

Aturan yang mengikat, sesuai catatan dosen pada PRD v1.3 subbab 1.1:
- Jangan pakai library gambar apa pun, yaitu PIL dan OpenCV.
- Pembacaan BMP harus manual, tanpa library.

Modul yang boleh dipakai di sini: struct untuk membaca dan menulis
byte header BMP, dan os untuk berkas.
"""

import struct

# Tanda awal berkas BMP yang benar.
BMP_SIGNATURE = b"BM"

# Jumlah bit per piksel yang diterima, hanya BMP 24 bit.
BITS_PER_PIXEL = 24

# Jenis kompresi yang diterima, hanya tanpa kompresi.
COMPRESSION_NONE = 0


class BmpImage:
    """Gambar BMP 24 bit di memori.

    Atribut width adalah lebar gambar dalam piksel, height adalah tinggi
    gambar dalam piksel, dan pixels adalah data piksel dalam urutan BGR
    sesuai berkas, tanpa byte padding baris.
    """

    def __init__(self, width, height, pixels):
        """Buat objek gambar dari lebar, tinggi, dan data piksel BGR."""
        # TODO: simpan width, height, dan pixels sebagai atribut.
        raise NotImplementedError("BmpImage belum diimplementasikan")


def read_bmp(path):
    """Baca berkas BMP 24 bit tanpa kompresi menjadi objek BmpImage.

    Tolak berkas yang bukan BMP, bukan 24 bit, atau memakai kompresi,
    dengan pesan kesalahan yang menyebut alasannya, sesuai PRD FR-02.
    """
    # TODO: baca header BMP dengan struct, periksa tanda BM, bit per
    # piksel, dan kompresi, lalu baca data piksel dengan penanganan
    # padding baris dan urutan BGR.
    raise NotImplementedError("read_bmp belum diimplementasikan")


def write_bmp(path, image):
    """Tulis objek BmpImage menjadi berkas BMP 24 bit tanpa kompresi.

    Header BMP ditulis lengkap, dan setiap baris piksel dilengkapi
    padding hingga kelipatan 4 byte, sesuai PRD subbab 7.5.
    """
    # TODO: tulis header BMP dengan struct, lalu tulis data piksel
    # dengan padding baris dan urutan BGR.
    raise NotImplementedError("write_bmp belum diimplementasikan")
