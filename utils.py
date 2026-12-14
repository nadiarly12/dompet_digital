# Fungsi untuk format Rupiah
def format_rp(value):
    return f"Rp {value:,.2f}".replace(",", ".")

# Fungsi untuk menampilkan banner
def banner():
    print("\n")
    print("==========================================")
    print("               DOMPET DIGITAL             ")
    print("==========================================")
    print("\n")