
from flask import Flask, jsonify, request
from mysql.connector import Error, IntegrityError
from db import get_connection

app = Flask(__name__)


# =====================================
# 1. HALAMAN UTAMA
# =====================================
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "pesan": "API Sistem Informasi Klinik Berhasil Berjalan"
    })


# =====================================
# 2. GET: MENAMPILKAN SEMUA PASIEN
# =====================================
@app.route("/api/pasien", methods=["GET"])
def list_pasien():

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor(dictionary=True)

        cur.execute("""
            SELECT *
            FROM pasien
            ORDER BY id_pasien
        """)

        data = cur.fetchall()

        return jsonify({
            "jumlah": len(data),
            "data": data
        }), 200

    except Error:
        app.logger.exception("Gagal mengambil data pasien")
        return jsonify({
            "pesan": "Gagal mengambil data pasien"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 3. POST: MENAMBAHKAN PASIEN
# =====================================
@app.route("/api/pasien", methods=["POST"])
def tambah_pasien():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"pesan": "Data JSON wajib dikirim"}), 400

    no_rm = data.get("no_rm")
    nama = data.get("nama_pasien")
    jk = data.get("jenis_kelamin")

    if not isinstance(no_rm, str) or not no_rm.strip():
        return jsonify({"pesan": "Nomor RM wajib diisi"}), 400

    if not isinstance(nama, str) or not nama.strip():
        return jsonify({"pesan": "Nama pasien wajib diisi"}), 400

    if jk not in (None, "L", "P"):
        return jsonify({"pesan": "Jenis kelamin harus L atau P"}), 400

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor()

        cur.execute("""
            INSERT INTO pasien
            (no_rm, nama_pasien, tanggal_lahir,
             jenis_kelamin, alamat, no_telepon)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            no_rm.strip(),
            nama.strip(),
            data.get("tanggal_lahir") or None,
            jk,
            data.get("alamat"),
            data.get("no_telepon")
        ))

        cn.commit()

        return jsonify({
            "pesan": "Pasien berhasil ditambahkan",
            "id_pasien": cur.lastrowid,
            "no_rm": no_rm,
            "nama_pasien": nama
        }), 201

    except IntegrityError:
        if cn is not None:
            cn.rollback()

        return jsonify({
            "pesan": "Nomor rekam medis sudah digunakan"
        }), 409

    except Error:
        if cn is not None:
            cn.rollback()

        app.logger.exception("Gagal menambahkan pasien")
        return jsonify({
            "pesan": "Gagal menambahkan pasien"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 4. GET: DETAIL PASIEN BERDASARKAN ID
# =====================================
@app.route("/api/pasien/<int:id_pasien>", methods=["GET"])
def detail_pasien(id_pasien):

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor(dictionary=True)

        cur.execute(
            "SELECT * FROM pasien WHERE id_pasien = %s",
            (id_pasien,)
        )

        data = cur.fetchone()

        if data is None:
            return jsonify({
                "pesan": "Pasien tidak ditemukan"
            }), 404

        return jsonify(data), 200

    except Error:
        app.logger.exception("Gagal mengambil detail pasien")
        return jsonify({
            "pesan": "Gagal mengambil detail pasien"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 5. PUT: MENGUBAH DATA PASIEN
# =====================================
@app.route("/api/pasien/<int:id_pasien>", methods=["PUT"])
def ubah_pasien(id_pasien):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"pesan": "Data JSON wajib dikirim"}), 400

    no_rm = data.get("no_rm")
    nama = data.get("nama_pasien")
    jk = data.get("jenis_kelamin")

    if not isinstance(no_rm, str) or not no_rm.strip():
        return jsonify({"pesan": "Nomor RM wajib diisi"}), 400

    if not isinstance(nama, str) or not nama.strip():
        return jsonify({"pesan": "Nama pasien wajib diisi"}), 400

    if jk not in (None, "L", "P"):
        return jsonify({"pesan": "Jenis kelamin harus L atau P"}), 400

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor()

        cur.execute(
            "SELECT id_pasien FROM pasien WHERE id_pasien = %s",
            (id_pasien,)
        )

        if cur.fetchone() is None:
            return jsonify({
                "pesan": "Pasien tidak ditemukan"
            }), 404

        cur.execute("""
            UPDATE pasien
            SET no_rm = %s,
                nama_pasien = %s,
                tanggal_lahir = %s,
                jenis_kelamin = %s,
                alamat = %s,
                no_telepon = %s
            WHERE id_pasien = %s
        """, (
            no_rm.strip(),
            nama.strip(),
            data.get("tanggal_lahir") or None,
            jk,
            data.get("alamat"),
            data.get("no_telepon"),
            id_pasien
        ))

        cn.commit()

        return jsonify({
            "pesan": "Data pasien berhasil diperbarui",
            "id_pasien": id_pasien
        }), 200

    except IntegrityError:
        if cn is not None:
            cn.rollback()

        return jsonify({
            "pesan": "Nomor RM sudah digunakan"
        }), 409

    except Error:
        if cn is not None:
            cn.rollback()

        app.logger.exception("Gagal mengubah pasien")
        return jsonify({
            "pesan": "Gagal mengubah data pasien"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 6. DELETE: MENGHAPUS PASIEN
# =====================================
@app.route("/api/pasien/<int:id_pasien>", methods=["DELETE"])
def hapus_pasien(id_pasien):

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor()

        cur.execute(
            "DELETE FROM pasien WHERE id_pasien = %s",
            (id_pasien,)
        )

        if cur.rowcount == 0:
            return jsonify({
                "pesan": "Pasien tidak ditemukan"
            }), 404

        cn.commit()

        return jsonify({
            "pesan": "Pasien berhasil dihapus",
            "id_pasien": id_pasien
        }), 200

    except IntegrityError:
        if cn is not None:
            cn.rollback()

        return jsonify({
            "pesan": "Pasien tidak dapat dihapus karena memiliki riwayat kunjungan"
        }), 409

    except Error:
        if cn is not None:
            cn.rollback()

        app.logger.exception("Gagal menghapus pasien")
        return jsonify({
            "pesan": "Gagal menghapus pasien"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 7. GET: MENAMPILKAN SEMUA DOKTER
# =====================================
@app.route("/api/dokter", methods=["GET"])
def list_dokter():

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor(dictionary=True)

        cur.execute("""
            SELECT *
            FROM dokter
            ORDER BY id_dokter
        """)

        data = cur.fetchall()

        return jsonify({
            "jumlah": len(data),
            "data": data
        }), 200

    except Error:
        app.logger.exception("Gagal mengambil data dokter")
        return jsonify({
            "pesan": "Gagal mengambil data dokter"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 8. POST: MENAMBAHKAN DOKTER
# =====================================
@app.route("/api/dokter", methods=["POST"])
def tambah_dokter():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "pesan": "Data JSON wajib dikirim"
        }), 400

    nama = data.get("nama_dokter")

    if not isinstance(nama, str) or not nama.strip():
        return jsonify({
            "pesan": "Nama dokter wajib diisi"
        }), 400

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor()

        cur.execute("""
            INSERT INTO dokter
            (nama_dokter, spesialisasi, no_telepon)
            VALUES (%s, %s, %s)
        """, (
            nama.strip(),
            data.get("spesialisasi"),
            data.get("no_telepon")
        ))

        cn.commit()

        return jsonify({
            "pesan": "Dokter berhasil ditambahkan",
            "id_dokter": cur.lastrowid,
            "nama_dokter": nama
        }), 201

    except Error:
        if cn is not None:
            cn.rollback()

        app.logger.exception("Gagal menambahkan dokter")
        return jsonify({
            "pesan": "Gagal menambahkan dokter"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()

# =====================================
# 9. GET: MENAMPILKAN SEMUA OBAT
# =====================================
@app.route("/api/obat", methods=["GET"])
def list_obat():

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor(dictionary=True)

        cur.execute("""
            SELECT *
            FROM obat
            ORDER BY id_obat
        """)

        data = cur.fetchall()

        return jsonify({
            "jumlah": len(data),
            "data": data
        }), 200

    except Error:
        app.logger.exception("Gagal mengambil data obat")
        return jsonify({
            "pesan": "Gagal mengambil data obat"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 10. POST: MENAMBAHKAN OBAT
# =====================================
@app.route("/api/obat", methods=["POST"])
def tambah_obat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "pesan": "Data JSON wajib dikirim"
        }), 400

    kode = data.get("kode_obat")
    nama = data.get("nama_obat")
    stok = data.get("stok")

    if not isinstance(kode, str) or not kode.strip():
        return jsonify({
            "pesan": "Kode obat wajib diisi"
        }), 400

    if not isinstance(nama, str) or not nama.strip():
        return jsonify({
            "pesan": "Nama obat wajib diisi"
        }), 400

    if type(stok) is not int or stok < 0:
        return jsonify({
            "pesan": "Stok harus berupa bilangan bulat nonnegatif"
        }), 400

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor()

        cur.execute("""
            INSERT INTO obat
            (kode_obat, nama_obat, satuan, stok)
            VALUES (%s, %s, %s, %s)
        """, (
            kode.strip(),
            nama.strip(),
            data.get("satuan"),
            stok
        ))

        cn.commit()

        return jsonify({
            "pesan": "Obat berhasil ditambahkan",
            "id_obat": cur.lastrowid,
            "nama_obat": nama,
            "stok": stok
        }), 201

    except IntegrityError:
        if cn is not None:
            cn.rollback()

        return jsonify({
            "pesan": "Kode obat sudah digunakan"
        }), 409

    except Error:
        if cn is not None:
            cn.rollback()

        app.logger.exception("Gagal menambahkan obat")
        return jsonify({
            "pesan": "Gagal menambahkan obat"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()

# =====================================
# 11. GET: MENAMPILKAN SEMUA KUNJUNGAN
# =====================================
@app.route("/api/kunjungan", methods=["GET"])
def list_kunjungan():

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor(dictionary=True)

        cur.execute("""
            SELECT
                k.id_kunjungan,
                k.id_pasien,
                p.nama_pasien,
                k.id_dokter,
                d.nama_dokter,
                k.tanggal_kunjungan,
                k.keluhan,
                k.diagnosis,
                k.status
            FROM kunjungan k
            JOIN pasien p
                ON k.id_pasien = p.id_pasien
            JOIN dokter d
                ON k.id_dokter = d.id_dokter
            ORDER BY k.id_kunjungan
        """)

        data = cur.fetchall()

        return jsonify({
            "jumlah": len(data),
            "data": data
        }), 200

    except Error:
        app.logger.exception("Gagal mengambil kunjungan")
        return jsonify({
            "pesan": "Gagal mengambil data kunjungan"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()

# =====================================
# 12. POST: MENDAFTARKAN KUNJUNGAN
# =====================================
@app.route("/api/kunjungan", methods=["POST"])
def tambah_kunjungan():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "pesan": "Data JSON wajib dikirim"
        }), 400

    id_pasien = data.get("id_pasien")
    id_dokter = data.get("id_dokter")
    keluhan = data.get("keluhan")
    status = data.get("status", "Terdaftar")

    if type(id_pasien) is not int or id_pasien <= 0:
        return jsonify({
            "pesan": "ID pasien tidak valid"
        }), 400

    if type(id_dokter) is not int or id_dokter <= 0:
        return jsonify({
            "pesan": "ID dokter tidak valid"
        }), 400

    if status not in ("Terdaftar", "Diperiksa", "Selesai"):
        return jsonify({
            "pesan": "Status kunjungan tidak valid"
        }), 400

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor(dictionary=True)

        # Memeriksa keberadaan pasien
        cur.execute(
            "SELECT id_pasien FROM pasien WHERE id_pasien = %s",
            (id_pasien,)
        )

        if cur.fetchone() is None:
            return jsonify({
                "pesan": "Pasien tidak ditemukan"
            }), 404

        # Memeriksa keberadaan dokter
        cur.execute(
            "SELECT id_dokter FROM dokter WHERE id_dokter = %s",
            (id_dokter,)
        )

        if cur.fetchone() is None:
            return jsonify({
                "pesan": "Dokter tidak ditemukan"
            }), 404

        # Menambahkan kunjungan
        cur.execute("""
            INSERT INTO kunjungan
            (id_pasien, id_dokter, keluhan, status)
            VALUES (%s, %s, %s, %s)
        """, (
            id_pasien,
            id_dokter,
            keluhan,
            status
        ))

        cn.commit()

        return jsonify({
            "pesan": "Kunjungan berhasil didaftarkan",
            "id_kunjungan": cur.lastrowid,
            "id_pasien": id_pasien,
            "id_dokter": id_dokter,
            "status": status
        }), 201

    except Error:
        if cn is not None:
            cn.rollback()

        app.logger.exception("Gagal mendaftarkan kunjungan")

        return jsonify({
            "pesan": "Gagal mendaftarkan kunjungan"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()

# =====================================
# 13. GET: RIWAYAT KUNJUNGAN PASIEN
# =====================================
@app.route("/api/pasien/<int:id_pasien>/riwayat", methods=["GET"])
def riwayat_pasien(id_pasien):

    cn = None
    cur = None

    try:
        cn = get_connection()
        cur = cn.cursor(dictionary=True)

        # Memeriksa pasien
        cur.execute(
            "SELECT nama_pasien FROM pasien WHERE id_pasien = %s",
            (id_pasien,)
        )

        pasien = cur.fetchone()

        if pasien is None:
            return jsonify({
                "pesan": "Pasien tidak ditemukan"
            }), 404

        # Mengambil riwayat kunjungan
        cur.execute("""
            SELECT
                k.id_kunjungan,
                k.tanggal_kunjungan,
                d.nama_dokter,
                d.spesialisasi,
                k.keluhan,
                k.diagnosis,
                k.status
            FROM kunjungan k
            JOIN dokter d
                ON k.id_dokter = d.id_dokter
            WHERE k.id_pasien = %s
            ORDER BY k.tanggal_kunjungan DESC
        """, (id_pasien,))

        data = cur.fetchall()

        return jsonify({
            "nama_pasien": pasien["nama_pasien"],
            "jumlah_kunjungan": len(data),
            "riwayat": data
        }), 200

    except Error:
        app.logger.exception("Gagal mengambil riwayat pasien")

        return jsonify({
            "pesan": "Gagal mengambil riwayat pasien"
        }), 500

    finally:
        if cur is not None:
            cur.close()
        if cn is not None:
            cn.close()


# =====================================
# 14. POST: TRANSAKSI PEMBUATAN RESEP
# =====================================
@app.route(
    "/api/kunjungan/<int:id_kunjungan>/resep",
    methods=["POST"]
)
def buat_resep(id_kunjungan):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "pesan": "Data JSON wajib dikirim"
        }), 400

    daftar_obat = data.get("obat")
    catatan = data.get("catatan")

    if not isinstance(daftar_obat, list) or not daftar_obat:
        return jsonify({
            "pesan": "Daftar obat wajib diisi"
        }), 400

    if catatan is not None and not isinstance(catatan, str):
        return jsonify({
            "pesan": "Catatan harus berupa teks"
        }), 400

    # Validasi setiap obat sebelum transaksi dimulai
    obat_valid = []
    obat_terpilih = set()

    for item in daftar_obat:

        if not isinstance(item, dict):
            return jsonify({
                "pesan": "Format detail obat tidak valid"
            }), 400

        id_obat = item.get("id_obat")
        jumlah = item.get("jumlah")
        aturan = item.get("aturan_pakai", "")

        if type(id_obat) is not int or id_obat <= 0:
            return jsonify({
                "pesan": "ID obat tidak valid"
            }), 400

        if type(jumlah) is not int or jumlah <= 0:
            return jsonify({
                "pesan": "Jumlah obat harus bilangan bulat positif"
            }), 400

        if id_obat in obat_terpilih:
            return jsonify({
                "pesan": "ID obat tidak boleh duplikat dalam satu resep"
            }), 400

        if not isinstance(aturan, str):
            return jsonify({
                "pesan": "Aturan pakai harus berupa teks"
            }), 400

        obat_terpilih.add(id_obat)

        obat_valid.append({
            "id_obat": id_obat,
            "jumlah": jumlah,
            "aturan_pakai": aturan
        })

    cn = None
    cur = None

    try:
        cn = get_connection()

        # Memulai transaksi database
        cn.start_transaction()

        cur = cn.cursor(dictionary=True)

        # 1. Memeriksa kunjungan
        cur.execute("""
            SELECT id_kunjungan
            FROM kunjungan
            WHERE id_kunjungan = %s
            FOR UPDATE
        """, (id_kunjungan,))

        kunjungan = cur.fetchone()

        if kunjungan is None:
            cn.rollback()

            return jsonify({
                "pesan": "Kunjungan tidak ditemukan"
            }), 404

        # 2. Memastikan kunjungan belum memiliki resep
        cur.execute("""
            SELECT id_resep
            FROM resep
            WHERE id_kunjungan = %s
        """, (id_kunjungan,))

        if cur.fetchone() is not None:
            cn.rollback()

            return jsonify({
                "pesan": "Kunjungan sudah memiliki resep"
            }), 409

        # 3. Membuat data resep
        cur.execute("""
            INSERT INTO resep
            (id_kunjungan, catatan)
            VALUES (%s, %s)
        """, (id_kunjungan, catatan))

        id_resep = cur.lastrowid

        # 4. Memproses setiap obat
        for item in obat_valid:

            cur.execute("""
                SELECT id_obat, nama_obat, stok
                FROM obat
                WHERE id_obat = %s
                FOR UPDATE
            """, (item["id_obat"],))

            obat = cur.fetchone()

            if obat is None:
                cn.rollback()

                return jsonify({
                    "pesan": "Obat dengan ID tersebut tidak ditemukan"
                }), 404

            # Memeriksa ketersediaan stok
            if obat["stok"] < item["jumlah"]:
                cn.rollback()

                return jsonify({
                    "pesan": "Stok obat tidak mencukupi",
                    "nama_obat": obat["nama_obat"],
                    "stok_tersedia": obat["stok"],
                    "jumlah_diminta": item["jumlah"],
                    "transaksi": "Dibatalkan dengan ROLLBACK"
                }), 409

            # 5. Mengurangi stok obat
            cur.execute("""
                UPDATE obat
                SET stok = stok - %s
                WHERE id_obat = %s
                  AND stok >= %s
            """, (
                item["jumlah"],
                item["id_obat"],
                item["jumlah"]
            ))

            if cur.rowcount != 1:
                cn.rollback()

                return jsonify({
                    "pesan": "Pengurangan stok gagal",
                    "transaksi": "Dibatalkan dengan ROLLBACK"
                }), 409

            # 6. Menambahkan detail resep
            cur.execute("""
                INSERT INTO detail_resep
                (id_resep, id_obat, jumlah, aturan_pakai)
                VALUES (%s, %s, %s, %s)
            """, (
                id_resep,
                item["id_obat"],
                item["jumlah"],
                item["aturan_pakai"]
            ))

        # 7. Menyimpan semua perubahan
        cn.commit()

        return jsonify({
            "pesan": "Transaksi resep berhasil",
            "id_resep": id_resep,
            "id_kunjungan": id_kunjungan,
            "jumlah_jenis_obat": len(obat_valid),
            "transaksi": "COMMIT"
        }), 201

    except IntegrityError:
        if cn is not None:
            cn.rollback()

        return jsonify({
            "pesan": "Data resep bertentangan dengan aturan database",
            "transaksi": "ROLLBACK"
        }), 409

    except Error:
        if cn is not None:
            cn.rollback()

        app.logger.exception("Transaksi resep gagal")

        return jsonify({
            "pesan": "Transaksi resep gagal",
            "transaksi": "ROLLBACK"
        }), 500

    finally:
        if cur is not None:
            cur.close()

        if cn is not None:
            cn.close()

if __name__ == "__main__":
    app.run(debug=True)
