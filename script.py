import os
import subprocess
import time
from datetime import datetime

import schedule

# Konfigurasi
STREAM_URL = "https://livepantau.semarangkota.go.id/668ce592-8386-454f-8eca-dabf66ed728d/video1_stream.m3u8"
SNAPSHOT_DIR = "cctv_snapshots"

# Buat folder untuk menyimpan snapshot jika belum ada
if not os.path.exists(SNAPSHOT_DIR):
    os.makedirs(SNAPSHOT_DIR)


def capture_snapshot():
    """Fungsi untuk mengambil snapshot dari stream CCTV menggunakan ffmpeg"""
    try:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Mengambil snapshot...")

        # Buat nama file dengan timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{SNAPSHOT_DIR}/snapshot_{timestamp}.jpg"

        # Perintah ffmpeg untuk mengambil 1 frame dari stream
        command = [
            "ffmpeg",
            "-i",
            STREAM_URL,
            "-frames:v",
            "1",
            "-q:v",
            "2",  # Kualitas gambar (1-31, semakin kecil semakin bagus)
            "-y",  # Overwrite file jika sudah ada
            filename,
        ]

        # Jalankan ffmpeg (suppress output)
        result = subprocess.run(
            command,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=30,  # Timeout 30 detik
        )

        if result.returncode == 0 and os.path.exists(filename):
            print(f"✓ Snapshot berhasil disimpan: {filename}")
        else:
            print("✗ Error: Tidak dapat menyimpan snapshot")

    except subprocess.TimeoutExpired:
        print("✗ Error: Timeout saat mengambil snapshot (>30 detik)")
    except FileNotFoundError:
        print("✗ Error: ffmpeg tidak ditemukan. Pastikan ffmpeg sudah terinstall")
        print("   Download di: https://ffmpeg.org/download.html")
    except Exception as e:
        print(f"✗ Error: {str(e)}")


def main():
    """Fungsi utama untuk menjalankan scheduler"""
    print("=" * 60)
    print("CCTV Snapshot Scheduler (ffmpeg version)")
    print("=" * 60)
    print(f"Stream URL: {STREAM_URL}")
    print(f"Interval: Setiap 2 jam")
    print(f"Folder penyimpanan: {SNAPSHOT_DIR}")
    print("-" * 60)

    # Cek apakah ffmpeg tersedia
    try:
        subprocess.run(
            ["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        print("✓ ffmpeg terdeteksi")
    except FileNotFoundError:
        print("✗ ffmpeg tidak ditemukan!")
        print("  Install ffmpeg terlebih dahulu:")
        print("  - Windows: Download dari https://ffmpeg.org/download.html")
        print("  - Linux: sudo apt install ffmpeg")
        print("  - Mac: brew install ffmpeg")
        return

    print("-" * 60)

    # Ambil snapshot pertama kali saat program dimulai
    capture_snapshot()

    # Jadwalkan capture setiap 2 jam
    # schedule.every(2).hours.do(capture_snapshot)
    schedule.every(1).minute.do(capture_snapshot)

    print("\nScheduler berjalan... (Tekan Ctrl+C untuk berhenti)")

    # Loop untuk menjalankan scheduler
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Cek setiap 1 menit
    except KeyboardInterrupt:
        print("\n\nProgram dihentikan oleh user.")


if __name__ == "__main__":
    main()
