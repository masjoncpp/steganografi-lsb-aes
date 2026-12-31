"""Vektor uji AES FIPS-197 untuk U-01 dan U-02.

Sumber vektor: NIST FIPS PUB 197, Advanced Encryption Standard (AES),
November 2001, Appendix B dan Appendix C. Vektor di bawah ini adalah
vektor resmi AES-128 dari standar tersebut, dan dipakai sebagai acuan
kebenaran implementasi AES manual pada aes.py.

Vektor 1, dari FIPS-197 Appendix B:
- Kunci: 000102030405060708090a0b0c0d0e0f
- Plaintext: 00112233445566778899aabbccddeeff
- Ciphertext: 69c4e0d86a7b0430d8cdb78070b4c55a

Vektor 2, dari FIPS-197 Appendix C, contoh AES-128:
- Kunci: 2b7e151628aed2a6abf7158809cf4f3c
- Plaintext: 3243f6a8885a308d313198a2e0370734
- Ciphertext: 3925841d02dc09fbdc118597196a0b32

Aturan berkas ini:
- Berkas ini HANYA berisi data vektor dan kerangka assert, bukan
  implementasi AES. Jangan tulis implementasi AES di berkas ini.
- Uji enkripsi dan dekripsi ditandai skip sampai aes.py selesai diisi
  pada fase 1, agar tidak gagal membingungkan selama kerangka masih
  kosong. Hapus tanda skip setelah implementasi selesai, lalu jalankan
  uji ini untuk membuktikan U-01 dan U-02 lolos.

Cara menjalankan:
- python3 -m pytest tests/test_aes_vectors.py -v
- python3 -m unittest tests.test_aes_vectors -v
"""

import unittest

from aes import decrypt_block, encrypt_block, key_expansion

# Vektor resmi FIPS-197, ditulis sebagai bytes dari heksadesimal.
# Vektor 1, FIPS-197 Appendix B.
VEKTOR_1_KUNCI = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
VEKTOR_1_PLAINTEXT = bytes.fromhex("00112233445566778899aabbccddeeff")
VEKTOR_1_CIPHERTEXT = bytes.fromhex("69c4e0d86a7b0430d8cdb78070b4c55a")

# Vektor 2, FIPS-197 Appendix C, contoh AES-128.
VEKTOR_2_KUNCI = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")
VEKTOR_2_PLAINTEXT = bytes.fromhex("3243f6a8885a308d313198a2e0370734")
VEKTOR_2_CIPHERTEXT = bytes.fromhex("3925841d02dc09fbdc118597196a0b32")

# Daftar semua vektor di atas, agar uji dapat mengulang semuanya.
SEMUA_VEKTOR = [
    (VEKTOR_1_KUNCI, VEKTOR_1_PLAINTEXT, VEKTOR_1_CIPHERTEXT),
    (VEKTOR_2_KUNCI, VEKTOR_2_PLAINTEXT, VEKTOR_2_CIPHERTEXT),
]

ALASAN_SKIP = (
    "Kerangka masih kosong, implementasi AES pada aes.py belum ditulis. "
    "Hapus tanda skip setelah fase 1 selesai, lalu jalankan uji ini "
    "untuk membuktikan U-01 dan U-02 lolos."
)


class TestVektorFips197(unittest.TestCase):
    """Uji enkripsi dan dekripsi AES-128 terhadap vektor resmi FIPS-197."""

    def test_vektor_berbentuk_benar(self):
        """Periksa setiap vektor berisi kunci, plaintext, dan ciphertext 16 byte."""
        for kunci, plaintext, ciphertext in SEMUA_VEKTOR:
            self.assertEqual(len(kunci), 16)
            self.assertEqual(len(plaintext), 16)
            self.assertEqual(len(ciphertext), 16)

    @unittest.skip(ALASAN_SKIP)
    def test_enkripsi_vektor_1(self):
        """U-01, enkripsi vektor 1 FIPS-197 Appendix B."""
        round_keys = key_expansion(VEKTOR_1_KUNCI)
        hasil = encrypt_block(VEKTOR_1_PLAINTEXT, round_keys)
        self.assertEqual(hasil, VEKTOR_1_CIPHERTEXT)

    @unittest.skip(ALASAN_SKIP)
    def test_enkripsi_vektor_2(self):
        """U-01, enkripsi vektor 2 FIPS-197 Appendix C."""
        round_keys = key_expansion(VEKTOR_2_KUNCI)
        hasil = encrypt_block(VEKTOR_2_PLAINTEXT, round_keys)
        self.assertEqual(hasil, VEKTOR_2_CIPHERTEXT)

    @unittest.skip(ALASAN_SKIP)
    def test_dekripsi_vektor_1(self):
        """U-02, dekripsi hasil U-01 vektor 1 kembali ke plaintext awal."""
        round_keys = key_expansion(VEKTOR_1_KUNCI)
        hasil = decrypt_block(VEKTOR_1_CIPHERTEXT, round_keys)
        self.assertEqual(hasil, VEKTOR_1_PLAINTEXT)

    @unittest.skip(ALASAN_SKIP)
    def test_dekripsi_vektor_2(self):
        """U-02, dekripsi hasil U-01 vektor 2 kembali ke plaintext awal."""
        round_keys = key_expansion(VEKTOR_2_KUNCI)
        hasil = decrypt_block(VEKTOR_2_CIPHERTEXT, round_keys)
        self.assertEqual(hasil, VEKTOR_2_PLAINTEXT)


if __name__ == "__main__":
    unittest.main()
