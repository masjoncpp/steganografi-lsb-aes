"""Uji penurunan kunci SHA-256 untuk U-12.

Sumber ketetapan: PRD v1.3 subbab 1.2 dan 7.3. Kunci AES-128 diturunkan
dari password dengan SHA-256 melalui hashlib, yaitu
hashlib.sha256(password.encode("utf-8")).digest()[:16].
Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai.

U-12, dari PRD v1.3 Bab 9: turunkan kunci dari password yang sama dua
kali dan dari password yang berbeda. Kunci selalu 16 byte, password
yang sama menghasilkan kunci yang sama, password yang berbeda
menghasilkan kunci yang berbeda. FR terkait: FR-04 dan FR-08.

Keterbatasan yang dicatat dengan jujur pada PRD Bab 10: SHA-256 satu
kali tanpa salt dan tanpa pengulangan bukan fungsi penurunan kunci
khusus password seperti PBKDF2, sehingga password yang lemah tetap
dapat ditebak dengan percobaan berulang. Keterbatasan ini diterima
untuk kebutuhan pembelajaran tugas akhir ini.

Aturan berkas ini:
- Berkas ini HANYA berisi kerangka assert untuk U-12, bukan
  implementasi penurunan kunci. Jangan tulis implementasi di sini.
- Uji ditandai skip sampai derive_key pada aes.py selesai diisi pada
  fase 1, agar tidak gagal membingungkan selama kerangka masih kosong.
  Hapus tanda skip setelah implementasi selesai, lalu jalankan uji ini
  untuk membuktikan U-12 lolos.

Cara menjalankan:
- python3 -m pytest tests/test_key_derivation.py -v
- python3 -m unittest tests.test_key_derivation -v
"""

import unittest

from aes import derive_key

ALASAN_SKIP = (
    "Kerangka masih kosong, derive_key pada aes.py belum ditulis. "
    "Hapus tanda skip setelah fase 1 selesai, lalu jalankan uji ini "
    "untuk membuktikan U-12 lolos."
)


class TestPenurunanKunciSha256(unittest.TestCase):
    """U-12, uji penurunan kunci SHA-256 dari password."""

    @unittest.skip(ALASAN_SKIP)
    def test_kunci_selalu_16_byte(self):
        """U-12, kunci hasil derive_key selalu sepanjang 16 byte."""
        for password in ["rahasia123", "kriptografi", "a", "pesan yang panjang sekali"]:
            self.assertEqual(len(derive_key(password)), 16)

    @unittest.skip(ALASAN_SKIP)
    def test_password_sama_kunci_sama(self):
        """U-12, password yang sama dua kali menghasilkan kunci yang sama."""
        self.assertEqual(derive_key("rahasia123"), derive_key("rahasia123"))

    @unittest.skip(ALASAN_SKIP)
    def test_password_beda_kunci_beda(self):
        """U-12, password yang berbeda menghasilkan kunci yang berbeda."""
        self.assertNotEqual(derive_key("rahasia123"), derive_key("rahasia124"))
        self.assertNotEqual(derive_key("rahasia123"), derive_key("Rahasia123"))


if __name__ == "__main__":
    unittest.main()
