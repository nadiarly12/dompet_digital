import mysql.connector
from decimal import Decimal

from database import connect_db
from utils import format_rp, banner

# Fungsi untuk membuat rekening baru
def buat_rekening():
    conn = connect_db()
    cursor = conn.cursor()

    try:
        banner()
        nomor_rekening = int(input("Masukkan nomor rekening baru: "))
        pin_baru = int(input("Buat PIN baru: "))
        saldo_awal = Decimal(input("Masukkan saldo awal: "))

        cursor.execute(
            "INSERT INTO dompet (nomor_rekening, pin, saldo) VALUES (%s, %s, %s)",
            (nomor_rekening, pin_baru, saldo_awal)
        )
        conn.commit()
        print(f"Akun dengan nomor rekening {nomor_rekening} berhasil dibuat.")
    except mysql.connector.IntegrityError:
        print("Nomor rekening sudah digunakan. Coba lagi dengan nomor lain.")
    except ValueError:
        print("Input tidak valid. Pastikan Anda memasukkan angka.")
    finally:
        cursor.close()
        conn.close()

# Fungsi untuk melihat semua akun
def lihat_akun():
    conn = connect_db()
    cursor = conn.cursor(dictionary=True)

    banner()
    cursor.execute("SELECT * FROM dompet")
    hasil = cursor.fetchall()

    print("\nDaftar Akun:")
    for akun in hasil:
        print(f"ID: {akun['id']}, Rekening: {akun['nomor_rekening']}, Saldo: {format_rp(akun['saldo'])}")

    cursor.close()
    conn.close()

# Fungsi untuk login rekening
def login_rekening():
    conn = connect_db()
    cursor = conn.cursor(dictionary=True)

    banner()
    rekening = int(input("Masukkan nomor rekening: "))
    cursor.execute("SELECT * FROM dompet WHERE nomor_rekening = %s", (rekening,))
    akun = cursor.fetchone()

    if akun:
        for _ in range(3):
            input_pin = int(input("Masukkan PIN: "))
            if input_pin == akun['pin']:
                print("\nLogin berhasil!")
                return akun
            else:
                print("PIN Salah!")
        print("Terlalu banyak percobaan PIN salah.")
    else:
        print("Nomor rekening tidak ditemukan.")

    cursor.close()
    conn.close()
    return None

# Fungsi untuk melihat saldo
def lihat_saldo(akun):
    banner()
    print(f"\nSaldo Anda saat ini: {format_rp(akun['saldo'])}")

# Fungsi untuk mengubah PIN
def ubah_pin(akun):
    conn = connect_db()
    cursor = conn.cursor()

    banner()
    pin_lama = int(input("Masukkan PIN lama: "))

    if pin_lama == akun['pin']:
        pin_baru = int(input("Masukkan PIN baru: "))
        konfirmasi_pin = int(input("Konfirmasi PIN baru: "))

        if pin_baru == konfirmasi_pin:
            akun['pin'] = pin_baru
            cursor.execute(
                "UPDATE dompet SET pin = %s WHERE id = %s",
                (pin_baru, akun['id'])
            )
            conn.commit()
            print("PIN berhasil diubah.")
        else:
            print("PIN baru tidak cocok dengan konfirmasi.")
    else:
        print("PIN lama yang Anda masukkan salah.")

    cursor.close()
    conn.close()

# Fungsi untuk melakukan transaksi
def menu_transaksi(akun):
    conn = connect_db()
    cursor = conn.cursor()

    while True:
        banner()
        print(f"Menu Transaksi:\nNomor Rekening: {akun['nomor_rekening']}")
        print("1. Tarik Tunai\n2. Setor Tunai\n3. Transfer\n4. Lihat Saldo\n5. Ubah PIN\n6. Logout")
        pilihan = int(input("Pilih: "))

        if pilihan == 1:  # Tarik Tunai
            jumlah = Decimal(input("Masukkan jumlah yang ingin ditarik: "))
            if jumlah <= akun['saldo']:
                akun['saldo'] -= jumlah
                cursor.execute(
                    "UPDATE dompet SET saldo = %s WHERE id = %s",
                    (akun['saldo'], akun['id'])
                )
                conn.commit()
                print(f"Berhasil menarik uang. Saldo Anda sekarang: {format_rp(akun['saldo'])}")
            else:
                print("Saldo tidak cukup.")

        elif pilihan == 2:  # Setor Tunai
            jumlah = Decimal(input("Masukkan jumlah yang ingin disetor: "))
            akun['saldo'] += jumlah
            cursor.execute(
                "UPDATE dompet SET saldo = %s WHERE id = %s",
                (akun['saldo'], akun['id'])
            )
            conn.commit()
            print(f"Berhasil menyetor uang. Saldo Anda sekarang: {format_rp(akun['saldo'])}")

        elif pilihan == 3:  # Transfer
            transfer(akun)

        elif pilihan == 4:  # Lihat Saldo
            lihat_saldo(akun)

        elif pilihan == 5:  # Ubah PIN
            ubah_pin(akun)

        elif pilihan == 6:  # Logout
            print("Logout berhasil.")
            break

        else:
            print("Pilihan tidak valid.")

        # Menanyakan apakah ingin melanjutkan transaksi
        print("\nApakah Anda ingin melanjutkan transaksi?")
        print("1. ya")
        print("2. tidak")

        lanjut = input("Pilih (1/2): ").lower()
        if lanjut != '1':
            break

    cursor.close()
    conn.close()

# Fungsi untuk transfer antar rekening
def transfer(akun):
    conn = connect_db()
    cursor = conn.cursor(dictionary=True)

    banner()
    rekening_tujuan = int(input("Masukkan nomor rekening tujuan: "))
    cursor.execute(
        "SELECT * FROM dompet WHERE nomor_rekening = %s",
        (rekening_tujuan,)
    )
    akun_tujuan = cursor.fetchone()

    if akun_tujuan:
        jumlah = Decimal(input("Masukkan jumlah yang ingin ditransfer: "))
        if jumlah <= akun['saldo']:
            akun['saldo'] -= jumlah
            akun_tujuan['saldo'] += jumlah

            cursor.execute(
                "UPDATE dompet SET saldo = %s WHERE id = %s",
                (akun['saldo'], akun['id'])
            )
            cursor.execute(
                "UPDATE dompet SET saldo = %s WHERE id = %s",
                (akun_tujuan['saldo'], akun_tujuan['id'])
            )
            conn.commit()

            print(
                f"Berhasil mentransfer {format_rp(jumlah)} ke rekening {rekening_tujuan}.\n"
                f"Saldo Anda sekarang: {format_rp(akun['saldo'])}"
            )
        else:
            print("Saldo tidak cukup.")
    else:
        print("Nomor rekening tujuan tidak ditemukan.")

    cursor.close()
    conn.close()