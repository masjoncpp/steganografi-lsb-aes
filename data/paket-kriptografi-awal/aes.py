"""Modul AES-128 manual, tanpa library kriptografi.

Tanggung jawab modul ini, sesuai PRD v1.3 subbab 7.2 dan 7.3:
- AES-128 manual, yaitu key expansion, SubBytes, ShiftRows, MixColumns,
  dan AddRoundKey, beserta tahapan inversnya untuk dekripsi.
- Mode CBC dengan IV acak 16 byte untuk setiap penyisipan.
- Padding PKCS#7 agar panjang pesan selalu kelipatan 16 byte.
- Penurunan kunci dari password menjadi kunci 16 byte.

Aturan yang mengikat, sesuai catatan dosen pada PRD v1.3 subbab 1.1:
- Jangan pakai library kripto apa pun, yaitu Crypto dan cryptography.
- Jangan pakai RSA dan jangan mengimplementasikan RSA.
- Enkripsi dan dekripsi plaintext harus manual, tanpa library.

Keputusan yang sudah dikunci (PRD v1.3 subbab 1.2, 20 Desember 2026,
tidak ada lagi yang menunggu kesepakatan kelompok):
- AES-128, kunci 16 byte dengan 10 putaran.
- Mode CBC dengan IV acak 16 byte, dibuat dengan os.urandom(16).
- Penurunan kunci dari password dengan SHA-256 lewat hashlib, yaitu
  hashlib.sha256(password.encode("utf-8")).digest()[:16] sebagai kunci
  16 byte. Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai.

Modul yang boleh dipakai di sini: os untuk byte acak IV, dan hashlib
hanya di fungsi derive_key, hanya untuk fungsi hash.
"""

import hashlib
import os

# Ukuran blok AES dalam byte. Satu blok selalu 16 byte.
BLOCK_SIZE = 16

# Ukuran kunci AES-128 dalam byte, sesuai rancangan PRD sekarang.
KEY_SIZE = 16

# Jumlah putaran AES-128, sesuai rancangan PRD sekarang.
NUM_ROUNDS = 10


def key_expansion(key):
    """Kembangkan kunci 16 byte menjadi kunci tiap putaran.

    Masukan key adalah bytes sepanjang 16 byte. Keluaran adalah daftar
    kunci putaran yang dipakai encrypt_block dan decrypt_block.
    """
    # TODO: tulis key expansion manual dengan S-Box dan Rcon.
    raise NotImplementedError("key_expansion belum diimplementasikan")


def sub_bytes(state):
    """SubBytes dengan S-Box, ganti setiap byte state sesuai tabel S-Box."""
    # TODO: tulis SubBytes manual dengan tabel S-Box.
    raise NotImplementedError("sub_bytes belum diimplementasikan")


def inv_sub_bytes(state):
    """Invers SubBytes dengan tabel S-Box invers."""
    # TODO: tulis InvSubBytes manual dengan tabel S-Box invers.
    raise NotImplementedError("inv_sub_bytes belum diimplementasikan")


def shift_rows(state):
    """ShiftRows, geser baris state ke kiri sesuai aturan AES."""
    # TODO: tulis ShiftRows manual.
    raise NotImplementedError("shift_rows belum diimplementasikan")


def inv_shift_rows(state):
    """Invers ShiftRows, geser baris state ke kanan sesuai aturan AES."""
    # TODO: tulis InvShiftRows manual.
    raise NotImplementedError("inv_shift_rows belum diimplementasikan")


def mix_columns(state):
    """MixColumns dengan perkalian Galois Field GF(2^8)."""
    # TODO: tulis MixColumns manual.
    raise NotImplementedError("mix_columns belum diimplementasikan")


def inv_mix_columns(state):
    """Invers MixColumns dengan perkalian Galois Field GF(2^8)."""
    # TODO: tulis InvMixColumns manual.
    raise NotImplementedError("inv_mix_columns belum diimplementasikan")


def add_round_key(state, round_key):
    """AddRoundKey, XOR state dengan kunci putaran."""
    # TODO: tulis AddRoundKey manual.
    raise NotImplementedError("add_round_key belum diimplementasikan")


def encrypt_block(block, round_keys):
    """Enkripsi satu blok 16 byte dengan kunci putaran dari key_expansion.

    Putaran terakhir tanpa MixColumns, sesuai PRD subbab 7.2.
    """
    # TODO: tulis enkripsi satu blok, 10 putaran AES-128.
    raise NotImplementedError("encrypt_block belum diimplementasikan")


def decrypt_block(block, round_keys):
    """Dekripsi satu blok 16 byte dengan kunci putaran dari key_expansion.

    Memakai tahapan invers, yaitu InvShiftRows, InvSubBytes, AddRoundKey,
    dan InvMixColumns, sesuai PRD subbab 7.2.
    """
    # TODO: tulis dekripsi satu blok, 10 putaran AES-128.
    raise NotImplementedError("decrypt_block belum diimplementasikan")


def pad_pkcs7(data):
    """Tambah padding PKCS#7 agar panjang data kelipatan 16 byte."""
    # TODO: tulis padding PKCS#7 manual.
    raise NotImplementedError("pad_pkcs7 belum diimplementasikan")


def unpad_pkcs7(data):
    """Hapus dan periksa padding PKCS#7.

    Padding yang tidak valid menjadi penanda password salah, sesuai
    PRD subbab 7.2. Fungsi ini harus menolak padding tidak valid dengan
    pesan kesalahan, bukan mengembalikan data yang rusak diam-diam.
    """
    # TODO: tulis pemeriksaan dan penghapusan padding PKCS#7 manual.
    raise NotImplementedError("unpad_pkcs7 belum diimplementasikan")


def generate_iv():
    """Buat IV acak 16 byte dengan os.urandom untuk mode CBC."""
    # TODO: kembalikan 16 byte acak dari os.urandom.
    raise NotImplementedError("generate_iv belum diimplementasikan")


def encrypt_cbc(plaintext, key, iv):
    """Enkripsi CBC dengan padding PKCS#7.

    Masukan plaintext adalah bytes yang sudah dikodekan UTF-8 oleh
    pemanggil. Keluaran adalah ciphertext sepanjang kelipatan 16 byte.
    """
    # TODO: tulis enkripsi CBC manual, blok demi blok dengan XOR IV
    # dan blok ciphertext sebelumnya.
    raise NotImplementedError("encrypt_cbc belum diimplementasikan")


def decrypt_cbc(ciphertext, key, iv):
    """Dekripsi CBC dengan pemeriksaan padding PKCS#7.

    Padding yang tidak valid menjadi penanda password salah dan harus
    ditolak dengan pesan kesalahan, sesuai PRD FR-09.
    """
    # TODO: tulis dekripsi CBC manual, blok demi blok, lalu periksa
    # padding PKCS#7 dengan unpad_pkcs7.
    raise NotImplementedError("decrypt_cbc belum diimplementasikan")


def derive_key(password):
    """Ubah password menjadi kunci AES 16 byte.

    Keputusan sudah dikunci (PRD v1.3 subbab 1.2 dan 7.3): kunci adalah
    16 byte pertama dari SHA-256 password, yaitu
    hashlib.sha256(password.encode("utf-8")).digest()[:16].
    Cara manual XOR dan rotasi pada rancangan awal TIDAK dipakai.
    Password yang sama selalu menghasilkan kunci yang sama, dan kunci
    tidak disimpan pada header maupun gambar stego. Kebenaran fungsi
    ini dibuktikan pada kasus uji U-12.
    """
    # TODO: kembalikan hashlib.sha256(password.encode("utf-8")).digest()[:16].
    raise NotImplementedError("derive_key belum diimplementasikan")
