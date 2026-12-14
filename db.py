import os
import mysql.connector
from dotenv import load_dotenv

# Membaca konfigurasi .env
load_dotenv()


def get_connection():

    # Memastikan konfigurasi tersedia
    required = [
        "DB_HOST",
        "DB_USER",
        "DB_PASSWORD",
        "DB_NAME"
    ]

    missing = [
        key for key in required
        if not os.getenv(key)
    ]

    if missing:
        raise RuntimeError(
            f"Konfigurasi belum lengkap: {missing}"
        )

    # Membuat koneksi MySQL
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        connection_timeout=5
    )

    return connection