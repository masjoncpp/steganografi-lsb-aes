"""Antarmuka grafis Tkinter dua tab, Sisipkan Pesan dan Ambil Pesan.

Tanggung jawab modul ini, sesuai PRD v1.3 Bab 5 dan FR-03, FR-11,
serta FR-12:
- GUI Tkinter dua tab, yaitu Sisipkan Pesan dan Ambil Pesan, dengan
  label bahasa Indonesia dan pesan kesalahan yang jelas.
- Menampilkan pratinjau gambar asli dan gambar stego berdampingan.
- Menampilkan nilai MSE dan PSNR setelah penyisipan.

Aturan yang mengikat, sesuai catatan dosen pada PRD v1.3 subbab 1.1:
- GUI Tkinter dua tab wajib ada, bukan tambahan pilihan.
- GUI bukan untuk demo semata. Setiap anggota kelompok harus mampu
  menjelaskan proses di balik setiap tombol, yaitu penurunan kunci
  dari password, enkripsi atau dekripsi AES, penyisipan atau ekstraksi
  LSB, serta perhitungan MSE dan PSNR.

Karena itu, setiap tombol di modul ini hanya memanggil fungsi dari
modul inti, yaitu aes.py, bmp.py, stego.py, dan metrics.py. Modul ini
tidak berisi logika kriptografi atau steganografi sendiri.

Modul yang boleh dipakai di sini: tkinter untuk antarmuka.
"""

import tkinter as tk
from tkinter import ttk


class AplikasiStego:
    """Aplikasi desktop steganografi LSB dan AES manual.

    Jendela utama berisi dua tab, yaitu Sisipkan Pesan dan Ambil Pesan.
    Tab Sisipkan Pesan dipakai untuk memilih gambar penampung, menulis
    pesan, memasukkan password, lalu menyimpan gambar stego. Tab Ambil
    Pesan dipakai untuk memilih gambar stego, memasukkan password yang
    sama, lalu menampilkan pesan asli.
    """

    def __init__(self, root):
        """Buat jendela utama dan dua tab, lalu isi masing-masing tab."""
        # TODO: simpan root, buat Notebook ttk dengan dua tab, lalu
        # panggil buat_tab_sisipkan dan buat_tab_ambil.
        raise NotImplementedError("AplikasiStego belum diimplementasikan")

    def buat_tab_sisipkan(self, tab):
        """Bangun tab Sisipkan Pesan.

        Isi tab ini, mengikuti alur PRD subbab 5.1: pilih gambar BMP 24
        bit, tampilkan ukuran dan kapasitas, tulis pesan, masukkan
        password, simpan gambar stego, lalu tampilkan MSE dan PSNR.
        """
        # TODO: buat tombol pilih gambar, kolom pesan, kolom password,
        # tombol simpan gambar stego, label kapasitas, label MSE dan
        # PSNR, serta pratinjau gambar asli dan gambar stego.
        raise NotImplementedError("buat_tab_sisipkan belum diimplementasikan")

    def buat_tab_ambil(self, tab):
        """Bangun tab Ambil Pesan.

        Isi tab ini, mengikuti alur PRD subbab 5.2: pilih gambar stego
        BMP 24 bit, masukkan password yang sama, lalu tampilkan pesan
        asli. Password salah ditolak dengan pesan kesalahan dan teks
        acak tidak ditampilkan, sesuai PRD FR-09.
        """
        # TODO: buat tombol pilih gambar stego, kolom password, tombol
        # ambil pesan, dan area tampilan pesan asli.
        raise NotImplementedError("buat_tab_ambil belum diimplementasikan")


def main():
    """Jalankan aplikasi, buat jendela utama dan tampilkan GUI."""
    # TODO: buat Tk root, buat AplikasiStego, lalu jalankan mainloop.
    raise NotImplementedError("main belum diimplementasikan")


if __name__ == "__main__":
    main()
