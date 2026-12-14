from rekening import buat_rekening, login_rekening, lihat_akun, menu_transaksi
from utils import banner

# Fungsi untuk menampilkan menu utama
def menu_utama():
    while True:
        banner()
        print("Menu Utama:")
        print("1. Buat Rekening Baru")
        print("2. Login Rekening")
        print("3. Lihat Semua Akun")
        print("4. Keluar")

        pilihan = int(input("Pilih: "))

        if pilihan == 1:
            buat_rekening()

        elif pilihan == 2:
            akun = login_rekening()
            if akun:
                menu_transaksi(akun)

        elif pilihan == 3:
            lihat_akun()

        elif pilihan == 4:
            print("Terima kasih telah menggunakan layanan kami.")
            break

        else:
            print("Pilihan tidak valid.")

# Menjalankan aplikasi
if __name__ == "__main__":
    menu_utama()