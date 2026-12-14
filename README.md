
# Sistem Informasi Klinik

Proyek Project Based Learning (PjBL) mata kuliah Basis Data Relasional.

## Deskripsi

Sistem Informasi Klinik merupakan aplikasi berbasis Python Flask yang terintegrasi dengan database MySQL untuk mengelola pasien, dokter, obat, kunjungan, dan resep.

## Teknologi

- Python
- Flask
- MySQL / MariaDB
- MySQL Connector
- Visual Studio Code
- Postman / PowerShell
- Git dan GitHub

## Fitur Aplikasi

1. Pengelolaan data pasien (CRUD).
2. Pengelolaan data dokter.
3. Pengelolaan data obat.
4. Pendaftaran kunjungan pasien.
5. Melihat riwayat kunjungan pasien.
6. Pembuatan resep.
7. Pengurangan stok obat otomatis.
8. Transaksi database menggunakan COMMIT dan ROLLBACK.

## Struktur Database

Database: klinik_db

Tabel:
- pasien
- dokter
- obat
- kunjungan
- resep
- detail_resep

## Instalasi

1. Pastikan Python dan MySQL sudah terpasang.
2. Clone repositori.
3. Buat virtual environment:

   python -m venv .venv

4. Aktifkan virtual environment pada PowerShell:

   .\.venv\Scripts\Activate.ps1

5. Instal pustaka:

   pip install -r requirements.txt

6. Buat file .env berdasarkan konfigurasi berikut:

   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=klinik_app
   DB_PASSWORD=password_database
   DB_NAME=klinik_db

7. Jalankan aplikasi:

   python app.py

## Menjalankan Aplikasi

Alamat lokal:

http://127.0.0.1:5000

## Pengujian

Pengujian meliputi:
- CRUD pasien.
- API dokter dan obat.
- Pendaftaran dan riwayat kunjungan.
- Transaksi resep COMMIT.
- Pengujian ROLLBACK.
- Keamanan input.
- Interoperabilitas API.
- Pengujian performa.

## Keamanan

File .env tidak boleh diunggah ke repositori karena berisi kredensial database.

Data yang digunakan dalam proyek ini merupakan data simulasi praktikum, bukan data pasien sebenarnya.
