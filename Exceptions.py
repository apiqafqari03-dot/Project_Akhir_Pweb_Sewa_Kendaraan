"""Pengecualian khusus untuk Sistem Rental Kendaraan."""


class RentalError(Exception):
    """Kelas dasar untuk semua kesalahan yang berasal dari sistem rental."""


class DataTidakValidError(RentalError):
    """Dilempar ketika data masukan tidak sesuai aturan validasi."""


class KendaraanTidakTersediaError(RentalError):
    """Dilempar ketika kendaraan yang sedang disewa dicoba disewa kembali."""


class DataTidakDitemukanError(RentalError):
    """Dilempar ketika pelanggan, kendaraan, atau penyewaan aktif tidak ditemukan."""