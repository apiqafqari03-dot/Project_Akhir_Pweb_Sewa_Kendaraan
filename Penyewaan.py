from datetime import date, timedelta
from Exceptions import DataTidakValidError
from Kendaraan import format_rupiah


class Penyewaan:
    
    PERSEN_DENDA = 0.5  # denda per hari terlambat = 50% dari tarif per hari

    def __init__(self, pelanggan, kendaraan, lama_sewa, tanggal_sewa=None):
        if isinstance(lama_sewa, bool) or not isinstance(lama_sewa, int) or lama_sewa <= 0:
            raise DataTidakValidError("Lama sewa harus bilangan bulat lebih dari 0.")
        if tanggal_sewa is None:
            tanggal_sewa = date.today()
        if not isinstance(tanggal_sewa, date):
            raise DataTidakValidError("Tanggal sewa harus bertipe tanggal.")
        self.__pelanggan = pelanggan
        self.__kendaraan = kendaraan
        self.__lama_sewa = lama_sewa
        self.__tanggal_sewa = tanggal_sewa
        self.__tanggal_kembali = None
        self.__aktif = False

    # property
    @property
    def pelanggan(self):
        return self.__pelanggan

    @property
    def kendaraan(self):
        return self.__kendaraan

    @property
    def lama_sewa(self):
        return self.__lama_sewa

    @property
    def tanggal_sewa(self):
        return self.__tanggal_sewa

    @property
    def tanggal_kembali(self):
        return self.__tanggal_kembali

    @property
    def batas_kembali(self):
        return self.__tanggal_sewa + timedelta(days=self.__lama_sewa)

    @property
    def aktif(self):
        return self.__aktif

    # Proses
    def proses_sewa(self):
        """Menandai kendaraan sebagai disewa. Gagal bila kendaraan tidak tersedia."""
        if self.__aktif or self.__tanggal_kembali is not None:
            raise DataTidakValidError("Penyewaan ini sudah pernah diproses.")
        self.__kendaraan.sewa()  # melempar Kendaraan Tidak Tersedia Error bila perlu
        self.__aktif = True

    def proses_pengembalian(self, tanggal_kembali=None):
        """Mencatat pengembalian dan mengembalikan status kendaraan menjadi tersedia."""
        if not self.__aktif:
            raise DataTidakValidError("Penyewaan ini tidak sedang aktif.")
        if tanggal_kembali is None:
            tanggal_kembali = date.today()
        if tanggal_kembali < self.__tanggal_sewa:
            raise DataTidakValidError(
                "Tanggal pengembalian tidak boleh sebelum tanggal sewa."
            )
        self.__kendaraan.kembalikan()
        self.__tanggal_kembali = tanggal_kembali
        self.__aktif = False

    # Perhitungan
    def hari_terlambat(self):
        acuan = self.__tanggal_kembali or date.today()
        return max(0, (acuan - self.batas_kembali).days)

    def hitung_biaya_sewa(self):
        """Memanggil hitung_biaya() milik kendaraan (polymorphism: Mobil/Motor)."""
        return self.__kendaraan.hitung_biaya(self.__lama_sewa)

    def hitung_denda(self):
        return self.hari_terlambat() * self.__kendaraan.tarif_per_hari * self.PERSEN_DENDA

    def hitung_total(self):
        return self.hitung_biaya_sewa() + self.hitung_denda()

    # Tampilan
    def ringkasan(self):
        k = self.__kendaraan
        p = self.__pelanggan
        baris = [
            "-" * 52,
            f"Pelanggan     : {p.nama} ({p.id_pelanggan})",
            f"Kendaraan     : {k.jenis} {k.plat_nomor} - {k.merek}",
            f"Tanggal sewa  : {self.__tanggal_sewa}",
            f"Batas kembali : {self.batas_kembali}",
        ]
        baris.append(f"Lama sewa     : {self.__lama_sewa} hari")
        baris.append(f"Biaya sewa    : {format_rupiah(self.hitung_biaya_sewa())}")
        if self.__tanggal_kembali is None:
            # Belum dikembalikan : denda baru bisa dihitung saat pengembalian.
            baris.append("Denda         : dihitung saat pengembalian")
            baris.append(f"ESTIMASI      : {format_rupiah(self.hitung_biaya_sewa())}")
        else:
            baris.insert(5, f"Dikembalikan  : {self.__tanggal_kembali}")
            baris.append(
                f"Denda         : {format_rupiah(self.hitung_denda())}"
                f" ({self.hari_terlambat()} hari terlambat)"
            )
            baris.append(f"TOTAL         : {format_rupiah(self.hitung_total())}")
        baris.append("-" * 52)
        return "\n".join(baris)