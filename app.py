from datetime import datetime

from flask import Flask, Response, jsonify, request

import Utama as data  # memakai daftar_kendaraan, daftar_pelanggan, riwayat, cari_*
from Exceptions import (
    DataTidakDitemukanError,
    DataTidakValidError,
    KendaraanTidakTersediaError,
    RentalError,
)
from Kendaraan import Mobil, Motor
from Pelanggan import Pelanggan

app = Flask(__name__)
data.data_awal()  # isi contoh data (4 kendaraan, 2 pelanggan)


# ------------------------------------------------------------ tampilan web
HALAMAN = r'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sistem Rental Kendaraan</title>
<style>
  :root { --bg:#f4f6fa; --kartu:#fff; --teks:#1c2430; --redup:#667085; --garis:#dde3ec;
          --utama:#1f4e8c; --ok:#17794a; --okbg:#e6f6ee; --err:#b42318; --errbg:#fdecea; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#12161c; --kartu:#1b212a; --teks:#e8ecf2; --redup:#98a2b3; --garis:#2b3441;
            --utama:#6ea8fe; --ok:#5fd39a; --okbg:#143324; --err:#ff8a80; --errbg:#3a1a18; }
  }
  * { box-sizing:border-box; }
  body { margin:0; font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
         background:var(--bg); color:var(--teks); }
  header { padding:18px 20px; background:var(--utama); color:#fff; }
  header h1 { margin:0; font-size:20px; }
  header p { margin:2px 0 0; font-size:13px; opacity:.85; }
  nav { display:flex; gap:6px; flex-wrap:wrap; padding:12px 20px 0; max-width:1000px; margin:auto; }
  nav button { border:1px solid var(--garis); background:var(--kartu); color:var(--teks);
               padding:8px 14px; border-radius:8px 8px 0 0; cursor:pointer; font:inherit; }
  nav button.aktif { background:var(--utama); color:#fff; border-color:var(--utama); }
  main { max-width:1000px; margin:auto; padding:0 20px 40px; }
  section { display:none; background:var(--kartu); border:1px solid var(--garis);
            border-radius:0 10px 10px 10px; padding:18px; }
  section.aktif { display:block; }
  h2 { margin:0 0 12px; font-size:17px; }
  h3 { margin:22px 0 10px; font-size:15px; }
  .tabel { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; font-size:14px; }
  th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--garis); white-space:nowrap; }
  th { color:var(--redup); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:.03em; }
  .kosong { color:var(--redup); padding:12px 0; }
  form { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; align-items:end; }
  label { display:flex; flex-direction:column; gap:4px; font-size:13px; color:var(--redup); }
  input, select { font:inherit; padding:8px 10px; border:1px solid var(--garis); border-radius:8px;
                  background:var(--bg); color:var(--teks); }
  input:focus, select:focus { outline:2px solid var(--utama); outline-offset:-1px; }
  .btn { font:inherit; padding:9px 16px; border:0; border-radius:8px; background:var(--utama);
         color:#fff; cursor:pointer; }
  .btn:hover { filter:brightness(1.1); }
  .lencana { padding:2px 9px; border-radius:99px; font-size:12px; }
  .tersedia, .selesai { background:var(--okbg); color:var(--ok); }
  .disewa, .aktif-l { background:var(--errbg); color:var(--err); }
  #pesan { margin:14px 0 0; padding:10px 14px; border-radius:8px; display:none; white-space:pre-line; }
  #pesan.ok { display:block; background:var(--okbg); color:var(--ok); }
  #pesan.err { display:block; background:var(--errbg); color:var(--err); }
  .bukti { margin-top:16px; border:1px dashed var(--garis); border-radius:10px; padding:12px 16px; display:none; }
  .bukti.tampil { display:block; }
  .bukti dl { display:grid; grid-template-columns:150px 1fr; gap:4px 10px; margin:0; }
  .bukti dt { color:var(--redup); } .bukti dd { margin:0; }
  .bukti .total { font-weight:700; }
</style>
</head>
<body>
<header>
  <h1>Sistem Rental Kendaraan</h1>
  <p>Kelompok 5 &middot; Pemrograman Berorientasi Objek (Python) &middot; antarmuka web Flask</p>
</header>

<nav id="tab">
  <button data-tab="kendaraan" class="aktif">Kendaraan</button>
  <button data-tab="pelanggan">Pelanggan</button>
  <button data-tab="sewa">Sewa</button>
  <button data-tab="kembali">Kembali</button>
  <button data-tab="riwayat">Riwayat</button>
</nav>

<main>
  <div id="pesan" role="status"></div>

  <section id="kendaraan" class="aktif">
    <h2>Daftar Kendaraan</h2>
    <div class="tabel"><div id="tbl-kendaraan"></div></div>
    <h3>Tambah Kendaraan</h3>
    <form id="f-kendaraan" data-path="/kendaraan">
      <label>Jenis
        <select name="jenis" id="jenis"><option value="mobil">Mobil</option><option value="motor">Motor</option></select>
      </label>
      <label>Plat nomor<input name="plat_nomor" placeholder="BH 1234 AB" required></label>
      <label>Merek / tipe<input name="merek" placeholder="Toyota Avanza" required></label>
      <label>Tarif per hari (Rp)<input name="tarif_per_hari" type="number" step="any" placeholder="350000" required></label>
      <label class="u-mobil">Jumlah kursi<input name="jumlah_kursi" type="number" placeholder="7"></label>
      <label class="u-mobil">Transmisi
        <select name="transmisi"><option value="manual">manual</option><option value="otomatis">otomatis</option></select>
      </label>
      <label class="u-motor" hidden>Kapasitas (cc)<input name="kapasitas_cc" type="number" placeholder="125"></label>
      <button class="btn" type="submit">Tambah</button>
    </form>
  </section>

  <section id="pelanggan">
    <h2>Daftar Pelanggan</h2>
    <div class="tabel"><div id="tbl-pelanggan"></div></div>
    <h3>Tambah Pelanggan</h3>
    <form id="f-pelanggan" data-path="/pelanggan">
      <label>Nama<input name="nama" required></label>
      <label>ID pelanggan<input name="id_pelanggan" placeholder="P003" required></label>
      <label>Nomor SIM (8-16 digit)<input name="no_sim" inputmode="numeric" required></label>
      <button class="btn" type="submit">Tambah</button>
    </form>
  </section>

  <section id="sewa">
    <h2>Proses Penyewaan</h2>
    <form id="f-sewa" data-path="/sewa">
      <label>Pelanggan<select name="id_pelanggan" id="sel-pelanggan" required></select></label>
      <label>Kendaraan tersedia<select name="plat_nomor" id="sel-tersedia" required></select></label>
      <label>Lama sewa (hari)<input name="lama_sewa" type="number" min="1" required></label>
      <label>Tanggal sewa (kosong = hari ini)<input name="tanggal_sewa" type="date"></label>
      <button class="btn" type="submit">Sewa</button>
    </form>
    <div class="bukti" id="bukti-sewa"></div>
  </section>

  <section id="kembali">
    <h2>Proses Pengembalian</h2>
    <form id="f-kembali" data-path="/kembali">
      <label>Kendaraan yang sedang disewa<select name="plat_nomor" id="sel-aktif" required></select></label>
      <label>Tanggal kembali (kosong = hari ini)<input name="tanggal_kembali" type="date"></label>
      <button class="btn" type="submit">Kembalikan</button>
    </form>
    <div class="bukti" id="bukti-kembali"></div>
  </section>

  <section id="riwayat">
    <h2>Riwayat Penyewaan</h2>
    <div class="tabel"><div id="tbl-riwayat"></div></div>
  </section>
</main>

<script>
const $ = (s) => document.querySelector(s);
const rp = (n) => "Rp " + Math.round(n).toLocaleString("id-ID");
const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

async function api(path, body) {
  const opsi = body === undefined ? {} : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  };
  const res = await fetch(path, opsi);
  const data = await res.json();
  if (!res.ok) throw new Error(data.pesan || "Terjadi kesalahan.");
  return data;
}

function pesan(teks, jenis) {
  const el = $("#pesan");
  el.textContent = teks; el.className = jenis;
}

function tabel(kolom, baris) {
  if (!baris.length) return '<div class="kosong">(belum ada data)</div>';
  const kepala = kolom.map((k) => `<th>${k[0]}</th>`).join("");
  const isi = baris.map((b) => "<tr>" + kolom.map((k) => `<td>${k[1](b)}</td>`).join("") + "</tr>").join("");
  return `<table><thead><tr>${kepala}</tr></thead><tbody>${isi}</tbody></table>`;
}

const lencana = (kelas, teks) => `<span class="lencana ${kelas}">${esc(teks)}</span>`;

async function muatSemua() {
  const [kendaraan, pelanggan, riwayat] = await Promise.all([
    api("/kendaraan"), api("/pelanggan"), api("/riwayat"),
  ]);

  $("#tbl-kendaraan").innerHTML = tabel([
    ["Jenis", (k) => esc(k.jenis)], ["Plat", (k) => esc(k.plat_nomor)], ["Merek", (k) => esc(k.merek)],
    ["Detail", (k) => k.jenis === "Mobil" ? `${k.jumlah_kursi} kursi, ${esc(k.transmisi)}` : `${k.kapasitas_cc} cc`],
    ["Tarif/hari", (k) => rp(k.tarif_per_hari)],
    ["Status", (k) => lencana(k.status, k.status)],
  ], kendaraan);

  $("#tbl-pelanggan").innerHTML = tabel([
    ["ID", (p) => esc(p.id_pelanggan)], ["Nama", (p) => esc(p.nama)], ["No. SIM", (p) => esc(p.no_sim)],
  ], pelanggan);

  $("#tbl-riwayat").innerHTML = tabel([
    ["No", (r) => r.nomor], ["Pelanggan", (r) => esc(r.pelanggan)], ["Plat", (r) => esc(r.plat_nomor)],
    ["Tgl sewa", (r) => r.tanggal_sewa], ["Lama", (r) => r.lama_sewa + " hari"],
    ["Status", (r) => r.aktif ? lencana("aktif-l", "aktif") : lencana("selesai", "selesai")],
    ["Total", (r) => r.aktif ? "belum selesai" : rp(r.total)],
  ], riwayat);

  const opsi = (arr, nilai, label, kosong) =>
    arr.length ? arr.map((x) => `<option value="${esc(nilai(x))}">${esc(label(x))}</option>`).join("")
               : `<option value="">${kosong}</option>`;
  $("#sel-pelanggan").innerHTML = opsi(pelanggan, (p) => p.id_pelanggan,
    (p) => `${p.id_pelanggan} - ${p.nama}`, "(belum ada pelanggan)");
  $("#sel-tersedia").innerHTML = opsi(kendaraan.filter((k) => k.status === "tersedia"),
    (k) => k.plat_nomor, (k) => `${k.plat_nomor} - ${k.merek} (${rp(k.tarif_per_hari)}/hari)`,
    "(tidak ada kendaraan tersedia)");
  $("#sel-aktif").innerHTML = opsi(riwayat.filter((r) => r.aktif),
    (r) => r.plat_nomor, (r) => `${r.plat_nomor} - disewa ${r.pelanggan}`, "(tidak ada penyewaan aktif)");
}

function buktiHtml(p) {
  const baris = [
    ["Pelanggan", `${esc(p.pelanggan)} (${esc(p.id_pelanggan)})`],
    ["Kendaraan", esc(p.plat_nomor)],
    ["Tanggal sewa", p.tanggal_sewa],
    ["Batas kembali", p.batas_kembali],
    ["Lama sewa", p.lama_sewa + " hari"],
    ["Biaya sewa", rp(p.biaya_sewa)],
  ];
  if (!p.aktif) baris.push(
    ["Dikembalikan", p.tanggal_kembali],
    ["Hari terlambat", p.hari_terlambat],
    ["Denda", rp(p.denda)],
    ["TOTAL", `<span class="total">${rp(p.total)}</span>`],
  );
  return "<dl>" + baris.map((b) => `<dt>${b[0]}</dt><dd>${b[1]}</dd>`).join("") + "</dl>";
}

// Tab
$("#tab").addEventListener("click", (e) => {
  const tombol = e.target.closest("button"); if (!tombol) return;
  document.querySelectorAll("nav button, main section").forEach((el) => el.classList.remove("aktif"));
  tombol.classList.add("aktif"); $("#" + tombol.dataset.tab).classList.add("aktif");
  $("#pesan").className = "";
});

// Form kendaraan: tampilkan field sesuai jenis
$("#jenis").addEventListener("change", (e) => {
  const mobil = e.target.value === "mobil";
  document.querySelectorAll(".u-mobil").forEach((el) => (el.hidden = !mobil));
  document.querySelectorAll(".u-motor").forEach((el) => (el.hidden = mobil));
});

const ANGKA = ["jumlah_kursi", "kapasitas_cc", "lama_sewa"];
document.querySelectorAll("form[data-path]").forEach((form) => {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(form));
    // Hanya kirim field yang terlihat/terisi; ubah field bilangan bulat menjadi angka.
    for (const k of Object.keys(body)) {
      const input = form.elements[k];
      if (input && input.closest("label")?.hidden) delete body[k];
      else if (ANGKA.includes(k)) body[k] = body[k] === "" ? null : Number(body[k]);
    }
    try {
      const data = await api(form.dataset.path, body);
      pesan("Berhasil.", "ok");
      if (form.id === "f-sewa") { $("#bukti-sewa").innerHTML = buktiHtml(data.penyewaan); $("#bukti-sewa").classList.add("tampil"); }
      if (form.id === "f-kembali") { $("#bukti-kembali").innerHTML = buktiHtml(data.penyewaan); $("#bukti-kembali").classList.add("tampil"); }
      if (form.id === "f-kendaraan" || form.id === "f-pelanggan") form.reset();
      await muatSemua();
    } catch (err) {
      pesan(err.message, "err");
    }
  });
});

muatSemua().catch((err) => pesan("Gagal memuat data: " + err.message, "err"));
</script>
</body>
</html>
'''


# ------------------------------------------------------------------ helper
def _body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise DataTidakValidError("Body request harus berupa JSON object.")
    return body


def _wajib(body, *kunci):
    kurang = [k for k in kunci if k not in body]
    if kurang:
        raise DataTidakValidError("Field wajib belum diisi: " + ", ".join(kurang))


def _tanggal(teks):
    """'YYYY-MM-DD' -> date; kosong/None -> None (artinya hari ini)."""
    if not teks:
        return None
    try:
        return datetime.strptime(teks, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise DataTidakValidError("Format tanggal harus YYYY-MM-DD (contoh: 2026-11-01).")


def _kendaraan_json(k):
    d = {
        "jenis": k.jenis,
        "plat_nomor": k.plat_nomor,
        "merek": k.merek,
        "tarif_per_hari": k.tarif_per_hari,
        "status": k.status,
    }
    if isinstance(k, Mobil):
        d.update(jumlah_kursi=k.jumlah_kursi, transmisi=k.transmisi)
    elif isinstance(k, Motor):
        d.update(kapasitas_cc=k.kapasitas_cc)
    return d


def _pelanggan_json(p):
    return {"id_pelanggan": p.id_pelanggan, "nama": p.nama, "no_sim": p.no_sim}


def _penyewaan_json(p, nomor):
    d = {
        "nomor": nomor,
        "pelanggan": p.pelanggan.nama,
        "id_pelanggan": p.pelanggan.id_pelanggan,
        "plat_nomor": p.kendaraan.plat_nomor,
        "tanggal_sewa": str(p.tanggal_sewa),
        "lama_sewa": p.lama_sewa,
        "batas_kembali": str(p.batas_kembali),
        "tanggal_kembali": str(p.tanggal_kembali) if p.tanggal_kembali else None,
        "aktif": p.aktif,
        "biaya_sewa": p.hitung_biaya_sewa(),
    }
    if not p.aktif:  # denda & total baru pasti setelah dikembalikan
        d.update(
            hari_terlambat=p.hari_terlambat(),
            denda=p.hitung_denda(),
            total=p.hitung_total(),
        )
    return d


# ----------------------------------------------------------- error handler
@app.errorhandler(DataTidakDitemukanError)
def _404(err):
    return jsonify(status="gagal", pesan=str(err)), 404


@app.errorhandler(KendaraanTidakTersediaError)
def _409(err):
    return jsonify(status="gagal", pesan=str(err)), 409


@app.errorhandler(RentalError)
def _400(err):
    return jsonify(status="gagal", pesan=str(err)), 400


# ------------------------------------------------------------------ routes
@app.get("/")
def beranda():
    return Response(HALAMAN, mimetype="text/html")


@app.get("/api")
def index():
    return jsonify(
        aplikasi="Sistem Rental Kendaraan",
        endpoint=[
            "GET  /kendaraan[?tersedia=1]", "POST /kendaraan",
            "GET  /pelanggan", "POST /pelanggan",
            "POST /sewa", "POST /kembali", "GET  /riwayat",
        ],
    )


@app.get("/kendaraan")
def lihat_kendaraan():
    hanya_tersedia = request.args.get("tersedia") == "1"
    return jsonify(
        [_kendaraan_json(k) for k in data.daftar_kendaraan.values()
         if k.tersedia() or not hanya_tersedia]
    )


@app.post("/kendaraan")
def tambah_kendaraan():
    b = _body()
    _wajib(b, "jenis", "plat_nomor", "merek", "tarif_per_hari")
    jenis = str(b["jenis"]).lower()
    if jenis == "mobil":
        _wajib(b, "jumlah_kursi", "transmisi")
        k = Mobil(b["plat_nomor"], b["merek"], b["tarif_per_hari"],
                  b["jumlah_kursi"], b["transmisi"])
    elif jenis == "motor":
        _wajib(b, "kapasitas_cc")
        k = Motor(b["plat_nomor"], b["merek"], b["tarif_per_hari"], b["kapasitas_cc"])
    else:
        raise DataTidakValidError("jenis harus 'mobil' atau 'motor'.")
    if k.plat_nomor in data.daftar_kendaraan:
        raise DataTidakValidError(f"Plat nomor {k.plat_nomor} sudah terdaftar.")
    data.daftar_kendaraan[k.plat_nomor] = k
    return jsonify(status="berhasil", kendaraan=_kendaraan_json(k)), 201


@app.get("/pelanggan")
def lihat_pelanggan():
    return jsonify([_pelanggan_json(p) for p in data.daftar_pelanggan.values()])


@app.post("/pelanggan")
def tambah_pelanggan():
    b = _body()
    _wajib(b, "nama", "id_pelanggan", "no_sim")
    p = Pelanggan(b["nama"], b["id_pelanggan"], b["no_sim"])
    if p.id_pelanggan in data.daftar_pelanggan:
        raise DataTidakValidError(f"ID pelanggan {p.id_pelanggan} sudah terdaftar.")
    data.daftar_pelanggan[p.id_pelanggan] = p
    return jsonify(status="berhasil", pelanggan=_pelanggan_json(p)), 201


@app.post("/sewa")
def sewa():
    b = _body()
    _wajib(b, "id_pelanggan", "plat_nomor", "lama_sewa")
    pelanggan = data.cari_pelanggan(str(b["id_pelanggan"]))
    kendaraan = data.cari_kendaraan(str(b["plat_nomor"]))
    penyewaan = pelanggan.sewa_kendaraan(
        kendaraan, b["lama_sewa"], _tanggal(b.get("tanggal_sewa"))
    )
    data.riwayat.append(penyewaan)
    return jsonify(
        status="berhasil",
        penyewaan=_penyewaan_json(penyewaan, len(data.riwayat)),
    ), 201


@app.post("/kembali")
def kembali():
    b = _body()
    _wajib(b, "plat_nomor")
    penyewaan = data.cari_penyewaan_aktif(str(b["plat_nomor"]))
    penyewaan.pelanggan.kembalikan_kendaraan(penyewaan, _tanggal(b.get("tanggal_kembali")))
    nomor = data.riwayat.index(penyewaan) + 1
    return jsonify(status="berhasil", penyewaan=_penyewaan_json(penyewaan, nomor))


@app.get("/riwayat")
def riwayat():
    return jsonify(
        [_penyewaan_json(p, i) for i, p in enumerate(data.riwayat, start=1)]
    )


if __name__ == "__main__":
    app.run(debug=True)
