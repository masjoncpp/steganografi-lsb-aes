"""Modul penyisipan dan ekstraksi LSB, header, dan kapasitas.

Tanggung jawab modul ini, sesuai PRD v1.3 subbab 7.4, 7.5, dan 7.6:
- Menyisipkan dan mengekstrak bit LSB, berurutan dari byte piksel
  pertama tanpa lompatan, dengan bit paling signifikan setiap byte data
  diambil terlebih dahulu.
- Membentuk dan membaca header 25 byte, yaitu magic STEG, versi, IV,
  dan panjang ciphertext.
- Memeriksa kapasitas sebelum menyisipkan dan menolak pesan yang
  melebihi kapasitas, sesuai PRD FR-06.

Format header 25 byte yang disepakati:
- Magic, 4 byte, penanda tetap STEG.
- Versi, 1 byte, bernilai 1.
- IV, 16 byte, untuk dekripsi CBC.
- Panjang ciphertext, 4 byte, urutan big-endian.

Total overhead header adalah 25 byte. Kapasitas bersih gambar adalah
kapasitas kotor dikurangi 25 byte.
"""

# Panjang header dalam byte, sesuai PRD subbab 7.4.
HEADER_SIZE = 25

# Penanda tetap di awal header.
MAGIC = b"STEG"

# Versi format header yang dipakai sekarang.
HEADER_VERSION = 1

# Jumlah kanal warna tiap piksel BMP 24 bit.
CHANNELS_PER_PIXEL = 3


def capacity_gross(width, height):
    """Hitung kapasitas kotor dalam byte.

    Kapasitas kotor adalah jumlah piksel dikali 3 kanal warna, dibagi 8
    untuk menjadi byte, sesuai PRD subbab 7.6.
    """
    # TODO: kembalikan jumlah piksel dikali 3 kanal warna dibagi 8.
    raise NotImplementedError("capacity_gross belum diimplementasikan")


def capacity_net(width, height):
    """Hitung kapasitas bersih dalam byte.

    Kapasitas bersih adalah kapasitas kotor dikurangi overhead header
    25 byte, sesuai PRD subbab 7.6.
    """
    # TODO: kembalikan capacity_gross dikurangi HEADER_SIZE.
    raise NotImplementedError("capacity_net belum diimplementasikan")


def build_header(iv, ciphertext_length):
    """Bentuk header 25 byte dari IV dan panjang ciphertext.

    Masukan iv adalah bytes sepanjang 16 byte, dan ciphertext_length
    adalah panjang hasil enkripsi dalam byte.
    """
    # TODO: susun magic STEG, versi 1, IV 16 byte, dan panjang
    # ciphertext 4 byte big-endian menjadi 25 byte.
    raise NotImplementedError("build_header belum diimplementasikan")


def parse_header(data):
    """Baca header 25 byte menjadi magic, versi, IV, dan panjang ciphertext.

    Masukan data adalah bytes yang diambil dari awal data tersembunyi.
    Keluaran adalah magic, versi, IV, dan panjang ciphertext. Magic yang
    bukan STEG berarti gambar tidak berisi pesan, sesuai PRD FR-10.
    """
    # TODO: pecah 25 byte pertama menjadi magic, versi, IV, dan panjang
    # ciphertext big-endian, lalu periksa magic STEG.
    raise NotImplementedError("parse_header belum diimplementasikan")


def embed_data(image, data):
    """Sisipkan byte data ke LSB piksel gambar.

    Satu bit data disisipkan pada LSB setiap byte kanal warna, dimulai
    dari byte piksel pertama, berurutan tanpa lompatan. Nilai byte kanal
    berubah paling banyak sebesar 1, sesuai PRD subbab 7.5. Byte padding
    baris tidak dipakai dan tidak diubah.
    """
    # TODO: tulis setiap bit data ke LSB byte kanal warna secara
    # berurutan, dengan bit paling signifikan setiap byte diambil
    # terlebih dahulu.
    raise NotImplementedError("embed_data belum diimplementasikan")


def extract_data(image, length):
    """Ambil byte data dari LSB piksel gambar.

    Masukan length adalah jumlah byte yang diambil, sesuai panjang
    ciphertext yang tercatat pada header. Urutan pembacaan sama dengan
    urutan penyisipan agar hasilnya konsisten.
    """
    # TODO: baca LSB byte kanal warna secara berurutan, lalu susun
    # kembali menjadi byte data dengan bit paling signifikan terlebih
    # dahulu.
    raise NotImplementedError("extract_data belum diimplementasikan")
