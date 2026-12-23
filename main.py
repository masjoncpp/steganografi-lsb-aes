"""Antarmuka grafis Tkinter dua tab untuk aplikasi Steganografi LSB + AES-128.

Tanggung jawab modul ini, sesuai PRD v1.3 Bab 5, Bab 6, dan subbab 7.1:
- Menyediakan GUI Tkinter dua tab melalui kelas AplikasiStego, yaitu
  tab "Sisipkan Pesan" (buat_tab_sisipkan) dan tab "Ambil Pesan" (buat_tab_ambil).
- Menghubungkan setiap tombol secara langsung dan transparan ke fungsi pada
  modul inti (aes.py, bmp.py, stego.py, metrics.py) tanpa mencampur logika
  kriptografi, pembacaan BMP, penyisipan LSB, maupun perhitungan MSE/PSNR.
- Menampilkan pratinjau gambar asli dan gambar stego berdampingan untuk
  perbandingan visual (FR-12) tanpa library gambar eksternal.

Library yang dipakai di modul ini hanya dari pustaka standar Python:
tkinter, os, dan math. Tidak memakai PIL, Pillow, OpenCV, Crypto, atau hashlib.
"""

import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from aes import BLOCK_SIZE, decrypt_cbc, derive_key, encrypt_cbc, generate_iv
from bmp import BYTES_PER_PIXEL, read_bmp, write_bmp
from metrics import compute_mse, compute_psnr
from stego import (
    HEADER_SIZE,
    build_header,
    capacity_gross,
    capacity_net,
    embed_data,
    extract_data,
    parse_header,
)

# Judul dan ukuran dasar jendela aplikasi agar nyaman di layar laptop biasa.
WINDOW_TITLE = "Steganografi Gambar LSB + AES-128 Manual"
WINDOW_WIDTH = 920
WINDOW_HEIGHT = 680
WINDOW_MIN_WIDTH = 780
WINDOW_MIN_HEIGHT = 660

# Ukuran maksimum kotak pratinjau visual (piksel) untuk perbandingan berdampingan.
PREVIEW_MAX_WIDTH = 200
PREVIEW_MAX_HEIGHT = 200

# Ambang PSNR yang menunjukkan perubahan gambar tidak terlihat oleh mata (PRD 7.7).
PSNR_GOOD_THRESHOLD_DB = 40.0

# Jumlah baris kotak teks pesan dan hasil ekstraksi.
MESSAGE_INPUT_ROWS = 4
MESSAGE_OUTPUT_ROWS = 10
TEXT_DEFAULT_WIDTH = 48

# Daftar filter berkas pada dialog buka/simpan. Pilihan "Semua Berkas" tetap
# disediakan agar pengujian penolakan format bukan BMP (U-07) dapat diuji dari GUI.
OPEN_FILE_TYPES = [
    ("Gambar BMP 24-bit", "*.bmp"),
    ("Semua Berkas", "*.*"),
]
SAVE_FILE_TYPES = [
    ("Gambar BMP 24-bit", "*.bmp"),
]

# Nilai maksimum warna pada format PPM P6 untuk pratinjau Tkinter tanpa PIL.
PPM_MAX_COLOR = 255


def format_integer_id(value):
    """Format bilangan bulat dengan pemisah ribuan titik ala bahasa Indonesia."""
    return f"{value:,}".replace(",", ".")


def calculate_padded_length(plaintext_length):
    """Hitung panjang ciphertext (byte) setelah padding PKCS#7 blok 16 byte."""
    if plaintext_length < 0:
        raise ValueError("Panjang plaintext tidak boleh negatif")
    pad_len = BLOCK_SIZE - (plaintext_length % BLOCK_SIZE)
    return plaintext_length + pad_len


def max_plaintext_capacity(net_capacity):
    """Hitung panjang maksimum pesan UTF-8 (byte) yang muat setelah padding PKCS#7.

    Karena padding PKCS#7 selalu menambah minimal 1 byte dan menghasilkan kelipatan
    16 byte, panjang maksimum plaintext adalah (jumlah blok utuh x 16) - 1.
    """
    if net_capacity < BLOCK_SIZE:
        return 0
    max_ciphertext_bytes = (net_capacity // BLOCK_SIZE) * BLOCK_SIZE
    return max_ciphertext_bytes - 1


def bmp_to_ppm_bytes(image, max_width=PREVIEW_MAX_WIDTH, max_height=PREVIEW_MAX_HEIGHT):
    """Ubah objek BmpImage menjadi data byte PPM P6 (RGB) untuk pratinjau Tkinter.

    Fungsi ini hanya untuk menampilkan pratinjau visual pada PhotoImage bawaan
    Tkinter tanpa library gambar seperti PIL/Pillow, dan tidak mengubah data piksel
    asli pada objek BmpImage.
    """
    src_width = image.width
    src_height = image.height

    # Perkecil dimensi pratinjau secara proporsional hanya jika melebihi batas kotak.
    if src_width > max_width or src_height > max_height:
        scale = min(max_width / src_width, max_height / src_height)
        target_width = max(1, int(round(src_width * scale)))
        target_height = max(1, int(round(src_height * scale)))
    else:
        target_width = src_width
        target_height = src_height

    pixels = image.pixels
    row_stride = src_width * BYTES_PER_PIXEL
    x_offsets = [
        ((tx * src_width) // target_width) * BYTES_PER_PIXEL
        for tx in range(target_width)
    ]

    rgb_buffer = bytearray(target_width * target_height * BYTES_PER_PIXEL)
    out_pos = 0

    for ty in range(target_height):
        src_y_top = (ty * src_height) // target_height
        # BMP standar disimpan dari baris bawah ke atas (bottom-up), kecuali top_down=True.
        src_row = src_y_top if image.top_down else (src_height - 1 - src_y_top)
        row_base = src_row * row_stride

        for x_off in x_offsets:
            src_pos = row_base + x_off
            # Konversi urutan kanal BMP (BGR) ke urutan kanal PPM P6 (RGB).
            rgb_buffer[out_pos] = pixels[src_pos + 2]
            rgb_buffer[out_pos + 1] = pixels[src_pos + 1]
            rgb_buffer[out_pos + 2] = pixels[src_pos]
            out_pos += BYTES_PER_PIXEL

    header = f"P6 {target_width} {target_height} {PPM_MAX_COLOR}\n".encode("ascii")
    return header + bytes(rgb_buffer)


def validate_embed_inputs(cover_image, message, password):
    """Periksa kelengkapan masukan dan kapasitas gambar sebelum proses penyisipan.

    Mengembalikan tuple (plaintext_bytes, padded_length, net_capacity) jika valid,
    atau melempar ValueError dengan alasan yang jelas sesuai FR-03 dan FR-06.
    """
    if cover_image is None:
        raise ValueError("Pilih gambar penampung BMP 24 bit terlebih dahulu.")
    if not message:
        raise ValueError("Pesan teks tidak boleh kosong.")
    if not password:
        raise ValueError("Password tidak boleh kosong.")

    plaintext_bytes = message.encode("utf-8")
    padded_length = calculate_padded_length(len(plaintext_bytes))
    net_capacity = capacity_net(cover_image.width, cover_image.height)

    if padded_length > net_capacity:
        max_text_bytes = max_plaintext_capacity(net_capacity)
        raise ValueError(
            "Pesan melebihi kapasitas gambar penampung. "
            f"Ukuran pesan {format_integer_id(len(plaintext_bytes))} byte "
            f"(butuh {format_integer_id(padded_length)} byte setelah enkripsi AES-CBC), "
            f"sedangkan kapasitas bersih gambar hanya {format_integer_id(net_capacity)} byte "
            f"(maksimum teks UTF-8 {format_integer_id(max_text_bytes)} byte)."
        )

    return plaintext_bytes, padded_length, net_capacity


def embed_message_to_file(cover_image, message, password, output_path):
    """Jalankan alur lengkap penyisipan pesan dengan memanggil modul inti secara berurutan.

    Urutan pemanggilan modul inti sesuai PRD Bab 5.1 dan AGENTS.md bagian 7:
    1. derive_key (aes.py)      : turunkan kunci 16 byte dari password via SHA-256.
    2. generate_iv (aes.py)     : buat IV acak 16 byte untuk mode CBC.
    3. encrypt_cbc (aes.py)     : enkripsi pesan UTF-8 dengan AES-128 CBC + PKCS#7.
    4. build_header (stego.py)  : bentuk header 25 byte (STEG, versi, IV, panjang).
    5. embed_data (stego.py)    : sisipkan header + ciphertext ke LSB piksel BGR.
    6. write_bmp (bmp.py)       : simpan gambar stego ke berkas BMP 24 bit baru.
    7. compute_mse (metrics.py) : hitung MSE antara gambar asli dan gambar stego.
    8. compute_psnr (metrics.py): hitung PSNR dalam dB dari nilai MSE.
    """
    plaintext_bytes, _padded_length, _net_capacity = validate_embed_inputs(
        cover_image, message, password
    )
    if not output_path:
        raise ValueError("Lokasi penyimpanan berkas gambar stego tidak boleh kosong.")

    # Langkah 1-3: penurunan kunci, pembuatan IV acak, dan enkripsi AES-128 CBC.
    key = derive_key(password)
    iv = generate_iv()
    ciphertext = encrypt_cbc(plaintext_bytes, key, iv)

    # Langkah 4-5: pembentukan header 25 byte dan penyisipan ke bit LSB piksel.
    header = build_header(iv, len(ciphertext))
    payload = header + ciphertext
    stego_image = embed_data(cover_image, payload)

    # Langkah 6: penulisan berkas BMP 24 bit baru.
    write_bmp(output_path, stego_image)

    # Langkah 7-8: perhitungan kualitas gambar hasil sisipan (MSE dan PSNR).
    mse = compute_mse(cover_image, stego_image)
    psnr = compute_psnr(mse)

    return {
        "stego_image": stego_image,
        "mse": mse,
        "psnr": psnr,
        "ciphertext_length": len(ciphertext),
        "payload_length": len(payload),
    }


def extract_message_from_image(stego_image, password):
    """Jalankan alur lengkap ekstraksi dan dekripsi pesan melalui modul inti.

    Urutan pemanggilan modul inti sesuai PRD Bab 5.2 dan AGENTS.md bagian 7:
    1. capacity_gross (stego.py): pastikan gambar cukup besar memuat header 25 byte.
    2. extract_data (stego.py)  : ambil 25 byte header dari LSB piksel awal.
    3. parse_header (stego.py)  : periksa penanda STEG, versi, IV, dan panjang ciphertext.
    4. extract_data (stego.py)  : ambil seluruh payload (header + ciphertext).
    5. derive_key (aes.py)      : turunkan kunci 16 byte dari password via SHA-256.
    6. decrypt_cbc (aes.py)     : dekripsi AES-128 CBC dan periksa padding PKCS#7.
    7. decode UTF-8             : ubah plaintext byte kembali menjadi teks asli.
    """
    if stego_image is None:
        raise ValueError("Pilih gambar stego BMP 24 bit terlebih dahulu.")
    if not password:
        raise ValueError("Password tidak boleh kosong.")

    gross_capacity = capacity_gross(stego_image.width, stego_image.height)
    if gross_capacity < HEADER_SIZE:
        raise ValueError(
            "Tidak ditemukan pesan tersembunyi: ukuran gambar terlalu kecil untuk memuat header 25 byte."
        )

    # Langkah 1-2: ekstrak 25 byte header dan validasi penanda STEG serta versinya.
    header_bytes = extract_data(stego_image, HEADER_SIZE)
    _magic, _version, iv, ciphertext_length = parse_header(header_bytes)

    # Periksa panjang ciphertext pada header sebelum mengambil sisa payload.
    if ciphertext_length == 0 or ciphertext_length % BLOCK_SIZE != 0:
        raise ValueError(
            "Data header tidak valid: panjang ciphertext harus kelipatan 16 byte dan tidak nol."
        )
    total_payload_length = HEADER_SIZE + ciphertext_length
    if total_payload_length > gross_capacity:
        raise ValueError(
            "Data header tidak valid: panjang ciphertext melebihi kapasitas gambar."
        )

    # Langkah 3: ambil seluruh payload lalu pisahkan bagian ciphertext-nya.
    full_payload = extract_data(stego_image, total_payload_length)
    ciphertext = full_payload[HEADER_SIZE:]

    # Langkah 4-5: turunkan kunci dari password dan dekripsi AES-128 CBC.
    key = derive_key(password)
    plaintext_bytes = decrypt_cbc(ciphertext, key, iv)

    # Langkah 6: dekode UTF-8; kegagalan dekode juga menandakan password salah/data rusak.
    try:
        return plaintext_bytes.decode("utf-8")
    except UnicodeDecodeError as err:
        raise ValueError(
            "Dekripsi gagal: password salah atau data pesan tidak dapat dibaca sebagai teks UTF-8."
        ) from err


class AplikasiStego:
    """GUI Tkinter dua tab untuk aplikasi Steganografi LSB + AES-128 Manual.

    Tab pertama (buat_tab_sisipkan) menangani alur menyisipkan pesan,
    sedangkan tab kedua (buat_tab_ambil) menangani alur mengambil pesan.
    """

    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        # State gambar di memori agar tidak perlu membaca ulang berkas saat memproses.
        self.cover_image = None
        self.cover_path = ""
        self.stego_result_image = None
        self.extract_image = None
        self.extract_path = ""

        # Simpan referensi objek PhotoImage agar tidak dihapus garbage collector Python.
        self.preview_cover_photo = None
        self.preview_stego_photo = None
        self.preview_extract_photo = None

        # Variabel tampilan antarmuka untuk kedua tab.
        self.embed_file_var = tk.StringVar(value="Belum ada gambar asli yang dipilih.")
        self.embed_info_var = tk.StringVar(
            value="Ukuran: - | Kapasitas kotor: - | Kapasitas bersih: - | Maks. teks: -"
        )
        self.embed_password_var = tk.StringVar()
        self.embed_show_pw_var = tk.BooleanVar(value=False)
        self.embed_msg_counter_var = tk.StringVar(value="Panjang pesan: 0 byte UTF-8")
        self.mse_var = tk.StringVar(value="MSE: -")
        self.psnr_var = tk.StringVar(value="PSNR: -")
        self.embed_status_var = tk.StringVar(
            value="Siap. Pilih gambar BMP 24 bit untuk memulai penyisipan pesan."
        )

        self.extract_file_var = tk.StringVar(
            value="Belum ada gambar stego yang dipilih."
        )
        self.extract_info_var = tk.StringVar(value="Ukuran gambar: -")
        self.extract_password_var = tk.StringVar()
        self.extract_show_pw_var = tk.BooleanVar(value=False)
        self.extract_status_var = tk.StringVar(
            value="Siap. Pilih gambar stego BMP 24 bit dan masukkan password."
        )

        # Bangun kerangka utama dan dua tab sesuai kesepakatan AGENTS.md bagian 5.
        self._build_layout()

    def _build_layout(self):
        """Susun judul ringkas dan wadah Notebook berisi dua tab utama."""
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill="both", expand=True)

        header_label = ttk.Label(
            main_frame,
            text="Aplikasi Steganografi Gambar BMP 24-bit (LSB) + Enkripsi AES-128 CBC Manual",
            font=("TkDefaultFont", 11, "bold"),
        )
        header_label.pack(anchor="w", pady=(0, 8))

        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True)

        self.tab_sisipkan = ttk.Frame(self.notebook, padding=10)
        self.tab_ambil = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.tab_sisipkan, text="Sisipkan Pesan")
        self.notebook.add(self.tab_ambil, text="Ambil Pesan")

        self.buat_tab_sisipkan()
        self.buat_tab_ambil()

    def buat_tab_sisipkan(self):
        """Bangun seluruh komponen antarmuka pada tab pertama: Sisipkan Pesan."""
        # Bagian 1: pemilihan gambar penampung BMP 24 bit dan info kapasitas (FR-01, FR-02).
        frame_file = ttk.LabelFrame(
            self.tab_sisipkan, text="1. Gambar Penampung (BMP 24-bit)", padding=8
        )
        frame_file.pack(fill="x", pady=(0, 8))

        file_row = ttk.Frame(frame_file)
        file_row.pack(fill="x")

        self.btn_pilih_asli = ttk.Button(
            file_row,
            text="Pilih Gambar Asli (BMP)",
            command=self.on_select_cover_image,
        )
        self.btn_pilih_asli.pack(side="left")

        ttk.Label(
            file_row, textvariable=self.embed_file_var, anchor="w"
        ).pack(side="left", fill="x", expand=True, padx=(10, 0))

        ttk.Label(
            frame_file, textvariable=self.embed_info_var, anchor="w"
        ).pack(fill="x", pady=(6, 0))

        # Bagian 2: input pesan teks, password, dan tombol penyisipan (FR-03..FR-06).
        frame_input = ttk.LabelFrame(
            self.tab_sisipkan, text="2. Pesan Rahasia dan Password", padding=8
        )
        frame_input.pack(fill="x", pady=(0, 8))

        msg_header_row = ttk.Frame(frame_input)
        msg_header_row.pack(fill="x")
        ttk.Label(msg_header_row, text="Pesan teks rahasia:").pack(side="left")
        ttk.Label(
            msg_header_row, textvariable=self.embed_msg_counter_var
        ).pack(side="right")

        text_container = ttk.Frame(frame_input)
        text_container.pack(fill="x", pady=(4, 8))

        self.txt_pesan_sisip = tk.Text(
            text_container,
            height=MESSAGE_INPUT_ROWS,
            width=TEXT_DEFAULT_WIDTH,
            wrap="word",
        )
        self.txt_pesan_sisip.pack(side="left", fill="both", expand=True)
        self.txt_pesan_sisip.bind("<KeyRelease>", self._update_message_counter)
        self.txt_pesan_sisip.bind("<<Paste>>", self._schedule_message_counter_update)
        self.txt_pesan_sisip.bind("<<Cut>>", self._schedule_message_counter_update)

        msg_scroll = ttk.Scrollbar(
            text_container, orient="vertical", command=self.txt_pesan_sisip.yview
        )
        msg_scroll.pack(side="right", fill="y")
        self.txt_pesan_sisip.configure(yscrollcommand=msg_scroll.set)

        pw_action_row = ttk.Frame(frame_input)
        pw_action_row.pack(fill="x")

        ttk.Label(pw_action_row, text="Password:").pack(side="left")
        self.entry_pw_sisip = ttk.Entry(
            pw_action_row,
            textvariable=self.embed_password_var,
            show="*",
            width=32,
        )
        self.entry_pw_sisip.pack(side="left", padx=(6, 8))

        ttk.Checkbutton(
            pw_action_row,
            text="Tampilkan password",
            variable=self.embed_show_pw_var,
            command=self._toggle_embed_password,
        ).pack(side="left")

        self.btn_sisipkan = ttk.Button(
            pw_action_row,
            text="Sisipkan Pesan dan Simpan BMP",
            command=self.on_embed_message,
        )
        self.btn_sisipkan.pack(side="right")

        # Bagian 3: nilai MSE/PSNR dan pratinjau visual berdampingan (FR-11, FR-12).
        frame_result = ttk.LabelFrame(
            self.tab_sisipkan,
            text="3. Hasil Pengukuran Kualitas (MSE & PSNR) dan Pratinjau Visual",
            padding=8,
        )
        frame_result.pack(fill="both", expand=True)

        metrics_row = ttk.Frame(frame_result)
        metrics_row.pack(fill="x", pady=(0, 8))

        ttk.Label(
            metrics_row,
            textvariable=self.mse_var,
            font=("TkDefaultFont", 10, "bold"),
        ).pack(side="left", padx=(0, 24))
        ttk.Label(
            metrics_row,
            textvariable=self.psnr_var,
            font=("TkDefaultFont", 10, "bold"),
        ).pack(side="left")

        preview_row = ttk.Frame(frame_result)
        preview_row.pack(fill="both", expand=True)
        preview_row.columnconfigure(0, weight=1, minsize=PREVIEW_MAX_WIDTH + 24)
        preview_row.columnconfigure(1, weight=1, minsize=PREVIEW_MAX_WIDTH + 24)
        preview_row.rowconfigure(0, weight=1, minsize=PREVIEW_MAX_HEIGHT + 24)

        box_asli = ttk.LabelFrame(preview_row, text="Gambar Asli", padding=6)
        box_asli.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.lbl_preview_asli = tk.Label(
            box_asli,
            text="Pratinjau gambar asli\nakan tampil di sini",
            relief="sunken",
            bg="#f0f0f0",
        )
        self.lbl_preview_asli.pack(fill="both", expand=True)

        box_stego = ttk.LabelFrame(
            preview_row, text="Gambar Stego (Hasil Sisipan)", padding=6
        )
        box_stego.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self.lbl_preview_stego = tk.Label(
            box_stego,
            text="Pratinjau gambar stego\nakan tampil setelah penyisipan",
            relief="sunken",
            bg="#f0f0f0",
        )
        self.lbl_preview_stego.pack(fill="both", expand=True)

        ttk.Label(
            self.tab_sisipkan, textvariable=self.embed_status_var, anchor="w"
        ).pack(fill="x", pady=(6, 0))

    def buat_tab_ambil(self):
        """Bangun seluruh komponen antarmuka pada tab kedua: Ambil Pesan."""
        # Bagian 1: pemilihan gambar stego BMP 24 bit (FR-01, FR-02).
        frame_file = ttk.LabelFrame(
            self.tab_ambil, text="1. Gambar Stego (BMP 24-bit)", padding=8
        )
        frame_file.pack(fill="x", pady=(0, 8))

        file_row = ttk.Frame(frame_file)
        file_row.pack(fill="x")

        self.btn_pilih_stego = ttk.Button(
            file_row,
            text="Pilih Gambar Stego (BMP)",
            command=self.on_select_stego_image,
        )
        self.btn_pilih_stego.pack(side="left")

        ttk.Label(
            file_row, textvariable=self.extract_file_var, anchor="w"
        ).pack(side="left", fill="x", expand=True, padx=(10, 0))

        ttk.Label(
            frame_file, textvariable=self.extract_info_var, anchor="w"
        ).pack(fill="x", pady=(6, 0))

        # Bagian 2: input password dan tombol ambil pesan (FR-03, FR-07..FR-10).
        frame_pw = ttk.LabelFrame(
            self.tab_ambil, text="2. Password Dekripsi", padding=8
        )
        frame_pw.pack(fill="x", pady=(0, 8))

        pw_row = ttk.Frame(frame_pw)
        pw_row.pack(fill="x")

        ttk.Label(pw_row, text="Password:").pack(side="left")
        self.entry_pw_ambil = ttk.Entry(
            pw_row,
            textvariable=self.extract_password_var,
            show="*",
            width=36,
        )
        self.entry_pw_ambil.pack(side="left", padx=(6, 8))

        ttk.Checkbutton(
            pw_row,
            text="Tampilkan password",
            variable=self.extract_show_pw_var,
            command=self._toggle_extract_password,
        ).pack(side="left")

        self.btn_ambil = ttk.Button(
            pw_row,
            text="Ambil Pesan",
            command=self.on_extract_message,
        )
        self.btn_ambil.pack(side="right")

        # Bagian 3: pratinjau gambar stego dan hasil pesan yang berhasil didekripsi.
        frame_output = ttk.LabelFrame(
            self.tab_ambil,
            text="3. Pratinjau Gambar Stego dan Pesan Hasil Ekstraksi",
            padding=8,
        )
        frame_output.pack(fill="both", expand=True)
        frame_output.columnconfigure(0, weight=0, minsize=PREVIEW_MAX_WIDTH + 30)
        frame_output.columnconfigure(1, weight=1)
        frame_output.rowconfigure(0, weight=1)

        box_preview = ttk.LabelFrame(frame_output, text="Gambar Stego", padding=6)
        box_preview.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.lbl_preview_ambil = tk.Label(
            box_preview,
            text="Pratinjau gambar stego\nakan tampil di sini",
            relief="sunken",
            bg="#f0f0f0",
        )
        self.lbl_preview_ambil.pack(fill="both", expand=True)

        box_pesan = ttk.LabelFrame(frame_output, text="Pesan Asli", padding=6)
        box_pesan.grid(row=0, column=1, sticky="nsew")

        self.txt_pesan_ambil = tk.Text(
            box_pesan,
            height=MESSAGE_OUTPUT_ROWS,
            width=TEXT_DEFAULT_WIDTH,
            wrap="word",
            state="disabled",
        )
        self.txt_pesan_ambil.pack(side="left", fill="both", expand=True)

        out_scroll = ttk.Scrollbar(
            box_pesan, orient="vertical", command=self.txt_pesan_ambil.yview
        )
        out_scroll.pack(side="right", fill="y")
        self.txt_pesan_ambil.configure(yscrollcommand=out_scroll.set)

        ttk.Label(
            self.tab_ambil, textvariable=self.extract_status_var, anchor="w"
        ).pack(fill="x", pady=(6, 0))

    def _toggle_embed_password(self):
        """Ubah visibilitas karakter password pada tab Sisipkan Pesan."""
        self.entry_pw_sisip.configure(show="" if self.embed_show_pw_var.get() else "*")

    def _toggle_extract_password(self):
        """Ubah visibilitas karakter password pada tab Ambil Pesan."""
        self.entry_pw_ambil.configure(
            show="" if self.extract_show_pw_var.get() else "*"
        )

    def _schedule_message_counter_update(self, _event=None):
        """Jadwalkan pembaruan panjang pesan setelah operasi tempel atau potong selesai."""
        self.root.after_idle(self._update_message_counter)

    def _update_message_counter(self, _event=None):
        """Perbarui tampilan panjang pesan UTF-8 terhadap kapasitas bersih gambar."""
        message = self.txt_pesan_sisip.get("1.0", "end-1c")
        byte_len = len(message.encode("utf-8"))
        if self.cover_image is None:
            self.embed_msg_counter_var.set(
                f"Panjang pesan: {format_integer_id(byte_len)} byte UTF-8"
            )
            return

        net_cap = capacity_net(self.cover_image.width, self.cover_image.height)
        max_text = max_plaintext_capacity(net_cap)
        self.embed_msg_counter_var.set(
            f"Panjang pesan: {format_integer_id(byte_len)} / "
            f"{format_integer_id(max_text)} byte UTF-8"
        )

    def _create_preview_photo(self, image):
        """Buat objek tk.PhotoImage dari BmpImage melalui konversi byte PPM P6."""
        ppm_data = bmp_to_ppm_bytes(image, PREVIEW_MAX_WIDTH, PREVIEW_MAX_HEIGHT)
        return tk.PhotoImage(data=ppm_data)

    def _set_extracted_text(self, text):
        """Isi kotak hasil ekstraksi secara aman lalu kunci agar bersifat baca-saja."""
        self.txt_pesan_ambil.configure(state="normal")
        self.txt_pesan_ambil.delete("1.0", "end")
        if text:
            self.txt_pesan_ambil.insert("1.0", text)
        self.txt_pesan_ambil.configure(state="disabled")

    def _reset_stego_preview_and_metrics(self):
        """Kosongkan pratinjau gambar stego dan nilai MSE/PSNR saat gambar asli diganti."""
        self.stego_result_image = None
        self.preview_stego_photo = None
        self.lbl_preview_stego.configure(
            image="",
            text="Pratinjau gambar stego\nakan tampil setelah penyisipan",
        )
        self.mse_var.set("MSE: -")
        self.psnr_var.set("PSNR: -")

    def load_cover_image(self, path):
        """Muat gambar penampung dari path via read_bmp dan perbarui info serta pratinjau."""
        # Panggil modul inti bmp.py untuk membaca dan memvalidasi BMP 24 bit.
        image = read_bmp(path)

        # Hitung kapasitas menggunakan modul inti stego.py.
        gross_cap = capacity_gross(image.width, image.height)
        net_cap = capacity_net(image.width, image.height)
        max_text = max_plaintext_capacity(net_cap)

        self.cover_image = image
        self.cover_path = path
        self.embed_file_var.set(f"{os.path.basename(path)}  ({path})")
        self.embed_info_var.set(
            f"Ukuran: {image.width} x {image.height} piksel | "
            f"Kapasitas kotor: {format_integer_id(gross_cap)} byte | "
            f"Kapasitas bersih: {format_integer_id(net_cap)} byte | "
            f"Maks. teks: {format_integer_id(max_text)} byte"
        )

        # Tampilkan pratinjau gambar asli dan bersihkan hasil stego sebelumnya.
        self.preview_cover_photo = self._create_preview_photo(image)
        self.lbl_preview_asli.configure(image=self.preview_cover_photo, text="")
        self._reset_stego_preview_and_metrics()
        self._update_message_counter()
        self.embed_status_var.set(
            "Gambar penampung berhasil dibaca. Tulis pesan dan masukkan password."
        )

    def load_stego_image(self, path):
        """Muat gambar stego dari path via read_bmp dan tampilkan pratinjaunya."""
        # Panggil modul inti bmp.py untuk membaca dan memvalidasi BMP 24 bit.
        image = read_bmp(path)

        self.extract_image = image
        self.extract_path = path
        self.extract_file_var.set(f"{os.path.basename(path)}  ({path})")
        self.extract_info_var.set(
            f"Ukuran gambar: {image.width} x {image.height} piksel"
        )

        self.preview_extract_photo = self._create_preview_photo(image)
        self.lbl_preview_ambil.configure(image=self.preview_extract_photo, text="")
        self._set_extracted_text("")
        self.extract_status_var.set(
            "Gambar stego berhasil dibaca. Masukkan password lalu tekan Ambil Pesan."
        )

    def on_select_cover_image(self):
        """Tangani tombol Pilih Gambar Asli pada tab Sisipkan Pesan."""
        path = filedialog.askopenfilename(
            title="Pilih Gambar Penampung BMP 24-bit",
            filetypes=OPEN_FILE_TYPES,
        )
        if not path:
            return

        try:
            self.load_cover_image(path)
        except (ValueError, TypeError, OSError) as err:
            self.embed_status_var.set(f"Gagal membaca gambar: {err}")
            messagebox.showerror("Gagal Membaca Gambar", str(err))

    def on_embed_message(self):
        """Tangani tombol Sisipkan Pesan dan Simpan BMP pada tab Sisipkan Pesan."""
        message = self.txt_pesan_sisip.get("1.0", "end-1c")
        password = self.embed_password_var.get()

        # Validasi masukan dan kapasitas sebelum menanyakan berkas tujuan (FR-03, FR-06).
        try:
            validate_embed_inputs(self.cover_image, message, password)
        except ValueError as err:
            self.embed_status_var.set(f"Penyisipan ditolak: {err}")
            messagebox.showerror("Validasi Penyisipan Gagal", str(err))
            return

        base_name = os.path.basename(self.cover_path) if self.cover_path else "output.bmp"
        default_name = f"stego_{base_name}"
        output_path = filedialog.asksaveasfilename(
            title="Simpan Gambar Stego sebagai BMP Baru",
            defaultextension=".bmp",
            initialfile=default_name,
            filetypes=SAVE_FILE_TYPES,
        )
        if not output_path:
            self.embed_status_var.set("Penyimpanan gambar stego dibatalkan pengguna.")
            return

        try:
            result = embed_message_to_file(
                self.cover_image, message, password, output_path
            )
        except (ValueError, TypeError, OSError) as err:
            self.embed_status_var.set(f"Penyisipan gagal: {err}")
            messagebox.showerror("Gagal Menyisipkan Pesan", str(err))
            return

        # Perbarui tampilan pratinjau gambar stego serta nilai MSE dan PSNR (FR-11, FR-12).
        self.stego_result_image = result["stego_image"]
        self.preview_stego_photo = self._create_preview_photo(self.stego_result_image)
        self.lbl_preview_stego.configure(image=self.preview_stego_photo, text="")

        mse = result["mse"]
        psnr = result["psnr"]
        self.mse_var.set(f"MSE: {mse:.8f}")
        if math.isinf(psnr):
            psnr_text = "Tak hingga dB (gambar identik)"
        else:
            quality_note = (
                " (di atas 40 dB, perubahan tidak terlihat)"
                if psnr > PSNR_GOOD_THRESHOLD_DB
                else ""
            )
            psnr_text = f"{psnr:.4f} dB{quality_note}"
        self.psnr_var.set(f"PSNR: {psnr_text}")

        self.embed_status_var.set(
            f"Berhasil menyisipkan {format_integer_id(result['ciphertext_length'])} byte "
            f"ciphertext ke {os.path.basename(output_path)}."
        )
        messagebox.showinfo(
            "Penyisipan Berhasil",
            "Pesan berhasil dienkripsi dan disisipkan ke gambar BMP.\n\n"
            f"Berkas tersimpan: {output_path}\n"
            f"MSE: {mse:.8f}\n"
            f"PSNR: {psnr_text}",
        )

    def on_select_stego_image(self):
        """Tangani tombol Pilih Gambar Stego pada tab Ambil Pesan."""
        path = filedialog.askopenfilename(
            title="Pilih Gambar Stego BMP 24-bit",
            filetypes=OPEN_FILE_TYPES,
        )
        if not path:
            return

        try:
            self.load_stego_image(path)
        except (ValueError, TypeError, OSError) as err:
            self.extract_status_var.set(f"Gagal membaca gambar: {err}")
            messagebox.showerror("Gagal Membaca Gambar", str(err))

    def on_extract_message(self):
        """Tangani tombol Ambil Pesan pada tab Ambil Pesan."""
        # Bersihkan teks hasil lama terlebih dahulu agar tidak tersisa jika gagal (FR-09).
        self._set_extracted_text("")
        password = self.extract_password_var.get()

        try:
            message = extract_message_from_image(self.extract_image, password)
        except (ValueError, TypeError) as err:
            self.extract_status_var.set(f"Ekstraksi gagal: {err}")
            messagebox.showerror("Gagal Mengambil Pesan", str(err))
            return

        self._set_extracted_text(message)
        self.extract_status_var.set(
            f"Pesan berhasil diambil ({format_integer_id(len(message))} karakter)."
        )


def main():
    """Jalankan aplikasi GUI Steganografi LSB + AES-128 Manual."""
    root = tk.Tk()
    AplikasiStego(root)
    root.mainloop()


if __name__ == "__main__":
    main()
