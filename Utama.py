from datetime import date, datetime

from Exceptions import (
    DataTidakDitemukanError,
    DataTidakValidError,
    KendaraanTidakTersediaError,
    RentalError,
)
from Kendaraan import Mobil, Motor, format_rupiah
from Pelanggan import Pelanggan

daftar_kendaraan = {}   # kunci: plat nomor
daftar_pelanggan = {}   # kunci: ID pelanggan
riwayat = []            # semua objek Penyewaan


# ------------------------------------------------------------------ input
def input_teks(label):
    return input(f"{label}: ").strip()


def input_bulat(label):
    nilai = input_teks(label)
    try:
        return int(nilai)
    except ValueError:
        raise DataTidakValidError(f"{label} harus berupa bilangan bulat.")


def input_tanggal(label, boleh_kosong=False):
    nilai = input_teks(label)
    if not nilai and boleh_kosong:
        return None
    try:
        return datetime.strptime(nilai, "%Y-%m-%d").date()
    except ValueError:
        raise DataTidakValidError("Format tanggal harus YYYY-MM-DD (contoh: 2026-10-27).")


# ----------------------------------------------------------------- pencarian
def cari_pelanggan(id_pelanggan):
    kunci = id_pelanggan.strip().upper()
    if kunci not in daftar_pelanggan:
        raise DataTidakDitemukanError(f"Pelanggan dengan ID '{id_pelanggan}' belum terdaftar.")
    return daftar_pelanggan[kunci]


def cari_kendaraan(plat):
    kunci = plat.strip().upper()
    if kunci not in daftar_kendaraan:
        raise DataTidakDitemukanError(f"Kendaraan dengan plat '{plat}' tidak ditemukan.")
    return daftar_kendaraan[kunci]


def cari_penyewaan_aktif(plat):
    kunci = plat.strip().upper()
    for penyewaan in riwayat:
        if penyewaan.aktif and penyewaan.kendaraan.plat_nomor == kunci:
            return penyewaan
    raise DataTidakDitemukanError(f"Tidak ada penyewaan aktif untuk plat '{plat}'.")


# --------------------------------------------------------------------- menu
def tambah_kendaraan():
    print("\n== Tambah Kendaraan ==")
    print("Jenis: 1. Mobil   2. Motor")
    jenis = input_teks("Pilih jenis (1/2)")
    if jenis not in ("1", "2"):
        raise DataTidakValidError("Jenis kendaraan harus 1 (Mobil) atau 2 (Motor).")
    plat = input_teks("Plat nomor (contoh: BH 1234 AB)")
    merek = input_teks("Merek / tipe")
    tarif = input_teks("Tarif per hari (angka, contoh 350000)")
    if jenis == "1":
        kursi = input_bulat("Jumlah kursi")
        transmisi = input_teks("Transmisi (manual/otomatis)")
        kendaraan = Mobil(plat, merek, tarif, kursi, transmisi)
    else:
        cc = input_bulat("Kapasitas mesin (cc)")
        kendaraan = Motor(plat, merek, tarif, cc)
    if kendaraan.plat_nomor in daftar_kendaraan:
        raise DataTidakValidError(f"Plat nomor {kendaraan.plat_nomor} sudah terdaftar.")
    daftar_kendaraan[kendaraan.plat_nomor] = kendaraan
    print(f"\n[OK] {kendaraan.jenis} {kendaraan.plat_nomor} berhasil ditambahkan.")


def tambah_pelanggan():
    print("\n== Tambah Pelanggan ==")
    nama = input_teks("Nama")
    id_pelanggan = input_teks("ID pelanggan (contoh: P003)")
    no_sim = input_teks("Nomor SIM (8-16 digit)")
    pelanggan = Pelanggan(nama, id_pelanggan, no_sim)
    if pelanggan.id_pelanggan in daftar_pelanggan:
        raise DataTidakValidError(f"ID pelanggan {pelanggan.id_pelanggan} sudah terdaftar.")
    daftar_pelanggan[pelanggan.id_pelanggan] = pelanggan
    print(f"\n[OK] Pelanggan {pelanggan.nama} berhasil didaftarkan.")


def tampilkan_kendaraan(hanya_tersedia=False):
    judul = "Kendaraan Tersedia" if hanya_tersedia else "Daftar Kendaraan"
    print(f"\n== {judul} ==")
    data = [k for k in daftar_kendaraan.values() if k.tersedia() or not hanya_tersedia]
    if not data:
        print("(tidak ada data)")
    for nomor, kendaraan in enumerate(data, start=1):
        print(f"{nomor:>2}. {kendaraan}")


def tampilkan_tersedia():
    tampilkan_kendaraan(hanya_tersedia=True)


def tampilkan_pelanggan():
    print("\n== Daftar Pelanggan ==")
    if not daftar_pelanggan:
        print("(tidak ada data)")
    for nomor, pelanggan in enumerate(daftar_pelanggan.values(), start=1):
        print(f"{nomor:>2}. {pelanggan}")


def sewa_kendaraan():
    print("\n== Proses Penyewaan ==")
    pelanggan = cari_pelanggan(input_teks("ID pelanggan"))
    kendaraan = cari_kendaraan(input_teks("Plat nomor kendaraan"))
    if not kendaraan.tersedia():
        raise KendaraanTidakTersediaError(
            f"Kendaraan {kendaraan.plat_nomor} sedang disewa dan belum tersedia."
        )
    lama = input_bulat("Lama sewa (hari)")
    tanggal = input_tanggal("Tanggal sewa YYYY-MM-DD (kosongkan = hari ini)", boleh_kosong=True)
    penyewaan = pelanggan.sewa_kendaraan(kendaraan, lama, tanggal)
    riwayat.append(penyewaan)
    print("\n[OK] Penyewaan berhasil. Bukti sewa:")
    print(penyewaan.ringkasan())


def kembalikan_kendaraan():
    print("\n== Proses Pengembalian ==")
    penyewaan = cari_penyewaan_aktif(input_teks("Plat nomor kendaraan"))
    tanggal = input_tanggal("Tanggal kembali YYYY-MM-DD (kosongkan = hari ini)", boleh_kosong=True)
    penyewaan.pelanggan.kembalikan_kendaraan(penyewaan, tanggal)
    print("\n[OK] Pengembalian berhasil. Bukti pengembalian:")
    print(penyewaan.ringkasan())


def tampilkan_riwayat():
    print("\n== Riwayat Penyewaan ==")
    if not riwayat:
        print("(belum ada transaksi)")
    for nomor, p in enumerate(riwayat, start=1):
        if p.aktif:
            status, total = "aktif", "belum selesai"
        else:
            status, total = "selesai", format_rupiah(p.hitung_total())
        print(
            f"{nomor:>2}. {p.pelanggan.nama} | {p.kendaraan.plat_nomor} | "
            f"{p.tanggal_sewa} | {p.lama_sewa} hari | {status} | total: {total}"
        )


# --------------------------------------------------------------- data awal
def data_awal():
    """Mengisi contoh data agar program mudah dicoba."""
    for k in (
        Mobil("BH 1234 AB", "Toyota Avanza", 350000, 7, "manual"),
        Mobil("BH 2345 CD", "Honda Brio", 300000, 5, "otomatis"),
        Motor("BH 3456 EF", "Honda Beat", 100000, 110),
        Motor("BH 4567 GH", "Yamaha NMAX", 150000, 155),
    ):
        daftar_kendaraan[k.plat_nomor] = k
    for p in (
        Pelanggan("Andi Pratama", "P001", "123456789012"),
        Pelanggan("Siti Rahma", "P002", "987654321098"),
    ):
        daftar_pelanggan[p.id_pelanggan] = p


MENU = {
    "1": ("Tambah kendaraan", tambah_kendaraan),
    "2": ("Tambah pelanggan", tambah_pelanggan),
    "3": ("Lihat semua kendaraan", tampilkan_kendaraan),
    "4": ("Cek kendaraan tersedia", tampilkan_tersedia),
    "5": ("Lihat pelanggan", tampilkan_pelanggan),
    "6": ("Sewa kendaraan", sewa_kendaraan),
    "7": ("Kembalikan kendaraan", kembalikan_kendaraan),
    "8": ("Riwayat penyewaan", tampilkan_riwayat),
}


def tampilkan_menu():
    print("\n" + "=" * 40)
    print("   SISTEM RENTAL KENDARAAN")
    print("=" * 40)
    for kunci, (nama, _) in MENU.items():
        print(f" {kunci}. {nama}")
    print(" 0. Keluar")


def main():
    data_awal()
    while True:
        tampilkan_menu()
        try:
            pilihan = input("Pilih menu: ").strip()
            if pilihan == "0":
                print("Terima kasih. Program selesai.")
                break
            if pilihan not in MENU:
                raise DataTidakValidError("Menu tidak dikenal. Pilih angka 0 sampai 8.")
            MENU[pilihan][1]()
        except RentalError as kesalahan:
            print(f"\n[!] {kesalahan}")
        except (KeyboardInterrupt, EOFError):
            print("\nProgram dihentikan.")
            break


if __name__ == "__main__":
    main()