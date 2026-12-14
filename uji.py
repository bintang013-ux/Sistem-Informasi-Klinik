import time
import urllib.request
import statistics

url = "http://127.0.0.1:5000/api/pasien"

waktu_respon = []

print("Memulai pengujian performa API...")
print("--------------------------------")

try:
    for i in range(20):

        mulai = time.perf_counter()

        with urllib.request.urlopen(url) as response:
            status = response.status
            response.read()

        selesai = time.perf_counter()

        durasi = (selesai - mulai) * 1000

        waktu_respon.append(durasi)

        print(f"Pengujian {i+1}: {durasi:.2f} ms")

    rata_rata = statistics.mean(waktu_respon)
    tercepat = min(waktu_respon)
    terlambat = max(waktu_respon)

    print("\n====== HASIL PENGUJIAN ======")
    print("Status HTTP :", status)
    print("Jumlah tes  :", len(waktu_respon))
    print(f"Rata-rata   : {rata_rata:.2f} ms")
    print(f"Tercepat    : {tercepat:.2f} ms")
    print(f"Terlambat   : {terlambat:.2f} ms")

except Exception as e:
    print("Pengujian gagal:", e)