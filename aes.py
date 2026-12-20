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

# Ukuran blok AES dalam byte. Satu blok selalu 16 byte (128 bit).
BLOCK_SIZE = 16

# Ukuran kunci AES-128 dalam byte (128 bit).
KEY_SIZE = 16

# Ukuran Initialization Vector (IV) mode CBC dalam byte.
IV_SIZE = 16

# Jumlah putaran AES-128 sesuai standar FIPS-197.
NUM_ROUNDS = 10

# Dimensi matriks state AES (4 baris x 4 kolom = 16 byte).
STATE_DIM = 4

# Ukuran satu word kunci dalam byte (32 bit = 4 byte).
WORD_SIZE = 4

# Jumlah bit dalam satu byte dan nilai batas byte.
BYTE_BITS = 8
MAX_BYTE_VALUE = 255
BYTE_MASK = 0xFF
HIGH_BIT_MASK = 0x80

# Sisa reduksi polinomial tak tereduksi AES x^8 + x^4 + x^3 + x + 1 (0x11B)
# pada operasi perkalian Galois Field GF(2^8).
AES_POLYNOMIAL = 0x1B

# Tabel S-Box resmi AES (FIPS-197 Figure 7) untuk tahap SubBytes dan Key Expansion.
S_BOX = (
    0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
    0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
    0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
    0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
    0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
    0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
    0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
    0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
    0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
    0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
    0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
    0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
    0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
    0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
    0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
    0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
)

# Tabel S-Box invers resmi AES (FIPS-197 Figure 14) untuk tahap InvSubBytes.
INV_S_BOX = (
    0x52, 0x09, 0x6A, 0xD5, 0x30, 0x36, 0xA5, 0x38, 0xBF, 0x40, 0xA3, 0x9E, 0x81, 0xF3, 0xD7, 0xFB,
    0x7C, 0xE3, 0x39, 0x82, 0x9B, 0x2F, 0xFF, 0x87, 0x34, 0x8E, 0x43, 0x44, 0xC4, 0xDE, 0xE9, 0xCB,
    0x54, 0x7B, 0x94, 0x32, 0xA6, 0xC2, 0x23, 0x3D, 0xEE, 0x4C, 0x95, 0x0B, 0x42, 0xFA, 0xC3, 0x4E,
    0x08, 0x2E, 0xA1, 0x66, 0x28, 0xD9, 0x24, 0xB2, 0x76, 0x5B, 0xA2, 0x49, 0x6D, 0x8B, 0xD1, 0x25,
    0x72, 0xF8, 0xF6, 0x64, 0x86, 0x68, 0x98, 0x16, 0xD4, 0xA4, 0x5C, 0xCC, 0x5D, 0x65, 0xB6, 0x92,
    0x6C, 0x70, 0x48, 0x50, 0xFD, 0xED, 0xB9, 0xDA, 0x5E, 0x15, 0x46, 0x57, 0xA7, 0x8D, 0x9D, 0x84,
    0x90, 0xD8, 0xAB, 0x00, 0x8C, 0xBC, 0xD3, 0x0A, 0xF7, 0xE4, 0x58, 0x05, 0xB8, 0xB3, 0x45, 0x06,
    0xD0, 0x2C, 0x1E, 0x8F, 0xCA, 0x3F, 0x0F, 0x02, 0xC1, 0xAF, 0xBD, 0x03, 0x01, 0x13, 0x8A, 0x6B,
    0x3A, 0x91, 0x11, 0x41, 0x4F, 0x67, 0xDC, 0xEA, 0x97, 0xF2, 0xCF, 0xCE, 0xF0, 0xB4, 0xE6, 0x73,
    0x96, 0xAC, 0x74, 0x22, 0xE7, 0xAD, 0x35, 0x85, 0xE2, 0xF9, 0x37, 0xE8, 0x1C, 0x75, 0xDF, 0x6E,
    0x47, 0xF1, 0x1A, 0x71, 0x1D, 0x29, 0xC5, 0x89, 0x6F, 0xB7, 0x62, 0x0E, 0xAA, 0x18, 0xBE, 0x1B,
    0xFC, 0x56, 0x3E, 0x4B, 0xC6, 0xD2, 0x79, 0x20, 0x9A, 0xDB, 0xC0, 0xFE, 0x78, 0xCD, 0x5A, 0xF4,
    0x1F, 0xDD, 0xA8, 0x33, 0x88, 0x07, 0xC7, 0x31, 0xB1, 0x12, 0x10, 0x59, 0x27, 0x80, 0xEC, 0x5F,
    0x60, 0x51, 0x7F, 0xA9, 0x19, 0xB5, 0x4A, 0x0D, 0x2D, 0xE5, 0x7A, 0x9F, 0x93, 0xC9, 0x9C, 0xEF,
    0xA0, 0xE0, 0x3B, 0x4D, 0xAE, 0x2A, 0xF5, 0xB0, 0xC8, 0xEB, 0xBB, 0x3C, 0x83, 0x53, 0x99, 0x61,
    0x17, 0x2B, 0x04, 0x7E, 0xBA, 0x77, 0xD6, 0x26, 0xE1, 0x69, 0x14, 0x63, 0x55, 0x21, 0x0C, 0x7D,
)

# Konstanta putaran (Rcon) untuk 10 putaran Key Expansion AES-128.
# Indeks 0 adalah pengisi agar indeks 1..10 sesuai dengan nomor putaran 1..10.
RCON = (
    0x00,
    0x01,
    0x02,
    0x04,
    0x08,
    0x10,
    0x20,
    0x40,
    0x80,
    0x1B,
    0x36,
)


def _require_bytes(data, name, expected_length=None):
    """Periksa masukan bertipe bytes/bytearray dan panjangnya bila ditentukan."""
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(f"{name} harus berupa bytes")
    if expected_length is not None and len(data) != expected_length:
        raise ValueError(
            f"Panjang {name} harus {expected_length} byte, diterima {len(data)} byte"
        )


def _validate_state(state):
    """Periksa state berbentuk matriks 4x4 berisi bilangan bulat byte 0..255."""
    if not isinstance(state, list) or len(state) != STATE_DIM:
        raise ValueError("State AES harus berupa matriks list berukuran 4x4")
    for row in state:
        if not isinstance(row, list) or len(row) != STATE_DIM:
            raise ValueError("Setiap baris state AES harus berupa list sepanjang 4 byte")
        for value in row:
            if (
                not isinstance(value, int)
                or isinstance(value, bool)
                or value < 0
                or value > MAX_BYTE_VALUE
            ):
                raise ValueError(
                    "Setiap elemen state AES harus berupa bilangan bulat 0 sampai 255"
                )


def _validate_round_keys(round_keys):
    """Periksa daftar kunci putaran berisi 11 kunci masing-masing 16 byte."""
    expected_count = NUM_ROUNDS + 1
    if not isinstance(round_keys, (list, tuple)) or len(round_keys) != expected_count:
        raise ValueError(
            f"Daftar kunci putaran AES-128 harus berisi {expected_count} kunci"
        )
    for index, round_key in enumerate(round_keys):
        _require_bytes(round_key, f"Kunci putaran ke-{index}", BLOCK_SIZE)


def _bytes_to_state(block):
    """Ubah blok 16 byte menjadi matriks state 4x4 urutan per kolom (FIPS-197)."""
    _require_bytes(block, "Blok data", BLOCK_SIZE)
    state = [[0] * STATE_DIM for _ in range(STATE_DIM)]
    for col in range(STATE_DIM):
        for row in range(STATE_DIM):
            state[row][col] = block[row + STATE_DIM * col]
    return state


def _state_to_bytes(state):
    """Ubah matriks state 4x4 urutan per kolom kembali menjadi blok 16 byte."""
    _validate_state(state)
    output = bytearray(BLOCK_SIZE)
    for col in range(STATE_DIM):
        for row in range(STATE_DIM):
            output[row + STATE_DIM * col] = state[row][col]
    return bytes(output)


def _gf_mul(a, b):
    """Kalikan dua byte pada Galois Field GF(2^8) modulo polinomial AES 0x11B."""
    result = 0
    for _ in range(BYTE_BITS):
        # Jika bit terendah pengali b bernilai 1, tambahkan (XOR) nilai a ke hasil.
        if b & 1:
            result ^= a
        # Geser a satu bit ke kiri; jika bit tertinggi meluap, reduksi dengan 0x1B.
        high_bit = a & HIGH_BIT_MASK
        a = (a << 1) & BYTE_MASK
        if high_bit:
            a ^= AES_POLYNOMIAL
        b >>= 1
    return result


def key_expansion(key):
    """Kembangkan kunci 16 byte menjadi kunci tiap putaran.

    Masukan key adalah bytes sepanjang 16 byte. Keluaran adalah daftar
    11 kunci putaran (masing-masing bytes 16 byte) yang dipakai
    encrypt_block dan decrypt_block.
    """
    _require_bytes(key, "Kunci AES", KEY_SIZE)

    # Tahap awal: pecah kunci 16 byte menjadi 4 word berukuran 4 byte.
    words = [
        list(key[i * WORD_SIZE : (i + 1) * WORD_SIZE])
        for i in range(WORD_SIZE)
    ]

    # Total 44 word dibutuhkan untuk 11 kunci putaran (putaran 0 sampai putaran 10).
    total_words = STATE_DIM * (NUM_ROUNDS + 1)
    for i in range(WORD_SIZE, total_words):
        temp = list(words[i - 1])
        if i % WORD_SIZE == 0:
            # RotWord: geser 4 byte dalam word ke kiri sebanyak 1 posisi.
            temp = temp[1:] + temp[:1]
            # SubWord: substitusi tiap byte dengan tabel S-Box.
            temp = [S_BOX[byte_val] for byte_val in temp]
            # XOR byte pertama dengan konstanta putaran Rcon.
            temp[0] ^= RCON[i // WORD_SIZE]

        # Word baru adalah hasil XOR antara word 4 posisi sebelumnya dengan temp.
        prev_word = words[i - WORD_SIZE]
        words.append([prev_word[j] ^ temp[j] for j in range(WORD_SIZE)])

    # Gabungkan setiap 4 word menjadi satu kunci putaran sepanjang 16 byte.
    round_keys = []
    for round_num in range(NUM_ROUNDS + 1):
        base = round_num * STATE_DIM
        round_key_bytes = bytes(
            words[base] + words[base + 1] + words[base + 2] + words[base + 3]
        )
        round_keys.append(round_key_bytes)
    return round_keys


def sub_bytes(state):
    """SubBytes dengan S-Box, ganti setiap byte state sesuai tabel S-Box."""
    _validate_state(state)
    # Substitusi non-linear tiap byte state memakai tabel S-Box untuk memberi sifat confusion.
    return [
        [S_BOX[state[row][col]] for col in range(STATE_DIM)]
        for row in range(STATE_DIM)
    ]


def inv_sub_bytes(state):
    """Invers SubBytes dengan tabel S-Box invers."""
    _validate_state(state)
    # Mengembalikan setiap byte state ke nilai sebelum SubBytes memakai S-Box invers.
    return [
        [INV_S_BOX[state[row][col]] for col in range(STATE_DIM)]
        for row in range(STATE_DIM)
    ]


def shift_rows(state):
    """ShiftRows, geser baris state ke kiri sesuai aturan AES."""
    _validate_state(state)
    # Baris ke-r digeser melingkar ke kiri sejauh r posisi (baris 0 tetap, baris 1..3 digeser).
    return [
        [state[row][(col + row) % STATE_DIM] for col in range(STATE_DIM)]
        for row in range(STATE_DIM)
    ]


def inv_shift_rows(state):
    """Invers ShiftRows, geser baris state ke kanan sesuai aturan AES."""
    _validate_state(state)
    # Baris ke-r digeser melingkar ke kanan sejauh r posisi untuk membalik ShiftRows.
    return [
        [state[row][(col - row) % STATE_DIM] for col in range(STATE_DIM)]
        for row in range(STATE_DIM)
    ]


def mix_columns(state):
    """MixColumns dengan perkalian Galois Field GF(2^8)."""
    _validate_state(state)
    # Setiap kolom dikalikan dengan matriks tetap {02, 03, 01, 01} di GF(2^8)
    # untuk menyebarkan perubahan bit antar baris dalam satu kolom (diffusion).
    new_state = [[0] * STATE_DIM for _ in range(STATE_DIM)]
    for col in range(STATE_DIM):
        s0 = state[0][col]
        s1 = state[1][col]
        s2 = state[2][col]
        s3 = state[3][col]

        new_state[0][col] = _gf_mul(0x02, s0) ^ _gf_mul(0x03, s1) ^ s2 ^ s3
        new_state[1][col] = s0 ^ _gf_mul(0x02, s1) ^ _gf_mul(0x03, s2) ^ s3
        new_state[2][col] = s0 ^ s1 ^ _gf_mul(0x02, s2) ^ _gf_mul(0x03, s3)
        new_state[3][col] = _gf_mul(0x03, s0) ^ s1 ^ s2 ^ _gf_mul(0x02, s3)
    return new_state


def inv_mix_columns(state):
    """Invers MixColumns dengan perkalian Galois Field GF(2^8)."""
    _validate_state(state)
    # Setiap kolom dikalikan dengan matriks invers {0E, 0B, 0D, 09} di GF(2^8)
    # untuk membalik pencampuran kolom pada tahap MixColumns.
    new_state = [[0] * STATE_DIM for _ in range(STATE_DIM)]
    for col in range(STATE_DIM):
        s0 = state[0][col]
        s1 = state[1][col]
        s2 = state[2][col]
        s3 = state[3][col]

        new_state[0][col] = (
            _gf_mul(0x0E, s0) ^ _gf_mul(0x0B, s1) ^ _gf_mul(0x0D, s2) ^ _gf_mul(0x09, s3)
        )
        new_state[1][col] = (
            _gf_mul(0x09, s0) ^ _gf_mul(0x0E, s1) ^ _gf_mul(0x0B, s2) ^ _gf_mul(0x0D, s3)
        )
        new_state[2][col] = (
            _gf_mul(0x0D, s0) ^ _gf_mul(0x09, s1) ^ _gf_mul(0x0E, s2) ^ _gf_mul(0x0B, s3)
        )
        new_state[3][col] = (
            _gf_mul(0x0B, s0) ^ _gf_mul(0x0D, s1) ^ _gf_mul(0x09, s2) ^ _gf_mul(0x0E, s3)
        )
    return new_state


def add_round_key(state, round_key):
    """AddRoundKey, XOR state dengan kunci putaran."""
    _validate_state(state)
    _require_bytes(round_key, "Kunci putaran", BLOCK_SIZE)
    # Setiap byte state di-XOR dengan byte kunci putaran pada posisi kolom yang bersesuaian.
    return [
        [
            state[row][col] ^ round_key[row + STATE_DIM * col]
            for col in range(STATE_DIM)
        ]
        for row in range(STATE_DIM)
    ]


def encrypt_block(block, round_keys):
    """Enkripsi satu blok 16 byte dengan kunci putaran dari key_expansion.

    Putaran terakhir tanpa MixColumns, sesuai PRD subbab 7.2.
    """
    _require_bytes(block, "Blok plaintext", BLOCK_SIZE)
    _validate_round_keys(round_keys)

    state = _bytes_to_state(block)

    # Putaran awal (round 0): gabungkan blok dengan kunci awal melalui AddRoundKey.
    state = add_round_key(state, round_keys[0])

    # Putaran utama 1 sampai 9: SubBytes -> ShiftRows -> MixColumns -> AddRoundKey.
    for round_num in range(1, NUM_ROUNDS):
        state = sub_bytes(state)
        state = shift_rows(state)
        state = mix_columns(state)
        state = add_round_key(state, round_keys[round_num])

    # Putaran terakhir (round 10): tanpa MixColumns sesuai spesifikasi AES-128.
    state = sub_bytes(state)
    state = shift_rows(state)
    state = add_round_key(state, round_keys[NUM_ROUNDS])

    return _state_to_bytes(state)


def decrypt_block(block, round_keys):
    """Dekripsi satu blok 16 byte dengan kunci putaran dari key_expansion.

    Memakai tahapan invers, yaitu InvShiftRows, InvSubBytes, AddRoundKey,
    dan InvMixColumns, sesuai PRD subbab 7.2.
    """
    _require_bytes(block, "Blok ciphertext", BLOCK_SIZE)
    _validate_round_keys(round_keys)

    state = _bytes_to_state(block)

    # Putaran awal dekripsi: XOR blok ciphertext dengan kunci putaran terakhir (round 10).
    state = add_round_key(state, round_keys[NUM_ROUNDS])

    # Putaran mundur 9 sampai 1: InvShiftRows -> InvSubBytes -> AddRoundKey -> InvMixColumns.
    for round_num in range(NUM_ROUNDS - 1, 0, -1):
        state = inv_shift_rows(state)
        state = inv_sub_bytes(state)
        state = add_round_key(state, round_keys[round_num])
        state = inv_mix_columns(state)

    # Putaran akhir dekripsi (round 0): tanpa InvMixColumns, diakhiri kunci awal.
    state = inv_shift_rows(state)
    state = inv_sub_bytes(state)
    state = add_round_key(state, round_keys[0])

    return _state_to_bytes(state)


def pad_pkcs7(data):
    """Tambah padding PKCS#7 agar panjang data kelipatan 16 byte."""
    _require_bytes(data, "Data")
    # Hitung jumlah byte pengisi (1..16); bila panjang sudah kelipatan 16, tambah 1 blok penuh.
    pad_len = BLOCK_SIZE - (len(data) % BLOCK_SIZE)
    return bytes(data) + bytes([pad_len]) * pad_len


def unpad_pkcs7(data):
    """Hapus dan periksa padding PKCS#7.

    Padding yang tidak valid menjadi penanda password salah, sesuai
    PRD subbab 7.2. Fungsi ini harus menolak padding tidak valid dengan
    pesan kesalahan, bukan mengembalikan data yang rusak diam-diam.
    """
    _require_bytes(data, "Data ber-padding")
    if len(data) == 0 or len(data) % BLOCK_SIZE != 0:
        raise ValueError(
            "Panjang data ber-padding harus kelipatan 16 byte dan tidak boleh kosong"
        )

    pad_len = data[-1]
    if pad_len < 1 or pad_len > BLOCK_SIZE:
        raise ValueError(
            "Padding PKCS#7 tidak valid: password salah atau data rusak"
        )

    # Seluruh byte padding di akhir blok harus sama persis dengan nilai pad_len.
    if bytes(data[-pad_len:]) != bytes([pad_len]) * pad_len:
        raise ValueError(
            "Padding PKCS#7 tidak valid: password salah atau data rusak"
        )

    return bytes(data[:-pad_len])


def generate_iv():
    """Buat IV acak 16 byte dengan os.urandom untuk mode CBC."""
    return os.urandom(IV_SIZE)


def encrypt_cbc(plaintext, key, iv):
    """Enkripsi CBC dengan padding PKCS#7.

    Masukan plaintext adalah bytes yang sudah dikodekan UTF-8 oleh
    pemanggil. Keluaran adalah ciphertext sepanjang kelipatan 16 byte.
    """
    _require_bytes(plaintext, "Plaintext")
    _require_bytes(key, "Kunci AES", KEY_SIZE)
    _require_bytes(iv, "IV", IV_SIZE)

    # Tambahkan padding PKCS#7 agar panjang plaintext selalu kelipatan 16 byte.
    padded = pad_pkcs7(plaintext)
    round_keys = key_expansion(key)

    ciphertext_blocks = []
    previous_block = bytes(iv)

    # Mode CBC: setiap blok plaintext di-XOR dengan blok ciphertext sebelumnya (atau IV).
    for offset in range(0, len(padded), BLOCK_SIZE):
        plain_block = padded[offset : offset + BLOCK_SIZE]
        xored_block = bytes(a ^ b for a, b in zip(plain_block, previous_block))
        cipher_block = encrypt_block(xored_block, round_keys)
        ciphertext_blocks.append(cipher_block)
        previous_block = cipher_block

    return b"".join(ciphertext_blocks)


def decrypt_cbc(ciphertext, key, iv):
    """Dekripsi CBC dengan pemeriksaan padding PKCS#7.

    Padding yang tidak valid menjadi penanda password salah dan harus
    ditolak dengan pesan kesalahan, sesuai PRD FR-09.
    """
    _require_bytes(ciphertext, "Ciphertext")
    _require_bytes(key, "Kunci AES", KEY_SIZE)
    _require_bytes(iv, "IV", IV_SIZE)
    if len(ciphertext) == 0 or len(ciphertext) % BLOCK_SIZE != 0:
        raise ValueError(
            "Panjang ciphertext harus kelipatan 16 byte dan tidak boleh kosong"
        )

    round_keys = key_expansion(key)

    plaintext_blocks = []
    previous_block = bytes(iv)

    # Mode CBC: dekripsi tiap blok, lalu XOR dengan blok ciphertext sebelumnya (atau IV).
    for offset in range(0, len(ciphertext), BLOCK_SIZE):
        cipher_block = bytes(ciphertext[offset : offset + BLOCK_SIZE])
        decrypted_block = decrypt_block(cipher_block, round_keys)
        plain_block = bytes(a ^ b for a, b in zip(decrypted_block, previous_block))
        plaintext_blocks.append(plain_block)
        previous_block = cipher_block

    padded_plaintext = b"".join(plaintext_blocks)
    # Validasi dan hapus padding PKCS#7; padding tidak valid menandakan password salah.
    return unpad_pkcs7(padded_plaintext)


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
    if not isinstance(password, str):
        raise TypeError("Password harus berupa teks (str)")
    if len(password) == 0:
        raise ValueError("Password tidak boleh kosong")

    # Ambil 16 byte pertama dari hash SHA-256 password (UTF-8) sebagai kunci AES-128.
    return hashlib.sha256(password.encode("utf-8")).digest()[:KEY_SIZE]
