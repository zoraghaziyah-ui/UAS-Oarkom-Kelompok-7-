"""Jalankan perbandingan desain, simpan CSV, dan tampilkan tabel yang rapi."""
import csv
import os
from cache import Cache
from prefetcher import ConfidencePrefetcher
from workloads import WORKLOADS, mixed

SIZE, BLOCK = 1024, 16   # kapasitas & ukuran blok sama untuk semua desain (adil)

DESIGNS = {
    "baseline_DM":        lambda: Cache(SIZE, BLOCK, 1),
    "alt_2way_LRU":       lambda: Cache(SIZE, BLOCK, 2),
    "pembanding_prefetch_buta": lambda: Cache(SIZE, BLOCK, 2, ConfidencePrefetcher(threshold=0, policy="reset")),
    "usulan_2way+pref":   lambda: Cache(SIZE, BLOCK, 2, ConfidencePrefetcher(threshold=2)),
}

REV_DESIGNS = {
    "2way_tanpa_prefetch": lambda: Cache(SIZE, BLOCK, 2),
    "usulan_v1_reset":     lambda: Cache(SIZE, BLOCK, 2, ConfidencePrefetcher(policy="reset")),
    "usulan_v2_tolerant":  lambda: Cache(SIZE, BLOCK, 2, ConfidencePrefetcher(policy="tolerant")),
    "prefetch_buta":       lambda: Cache(SIZE, BLOCK, 2, ConfidencePrefetcher(threshold=0, policy="reset")),
}


def fmt(v):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.3f}"
    return str(v)


def run(make_cache, trace):
    c = make_cache()
    for a in trace:
        c.access(a)
    return c.stats()


def cetak_tabel(judul, rows, kolom, kelompok=None):
    """Cetak tabel rapi. kolom = [(kunci, judul_kolom, rata)] dengan rata '<' atau '>'.
    kelompok = kunci untuk menyisipkan garis pemisah antar-kelompok."""
    teks = [[fmt(r[k]) for k, _, _ in kolom] for r in rows]
    lebar = [max(len(j), *(len(t[i]) for t in teks))
             for i, (_, j, _) in enumerate(kolom)]

    def baris(sel):
        return " | ".join(f"{s:{kolom[i][2]}{lebar[i]}}" for i, s in enumerate(sel))

    garis = "-+-".join("-" * w for w in lebar)
    print(f"\n== {judul} ==")
    print(baris([j for _, j, _ in kolom]))
    print(garis)
    for i, r in enumerate(rows):
        if kelompok and i > 0 and r[kelompok] != rows[i - 1][kelompok]:
            print(garis)
        print(baris(teks[i]))


def tulis_csv(path, rows, kolom):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kolom, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    os.makedirs("results", exist_ok=True)

    # 1) Perbandingan desain pada 3 workload
    rows = []
    for wname, wfn in WORKLOADS.items():
        trace = wfn()
        for dname, make in DESIGNS.items():
            rows.append({"workload": wname, "design": dname, **run(make, trace)})
    kolom1 = [("workload", "workload", "<"), ("design", "design", "<"),
              ("accesses", "accesses", ">"), ("hit_rate", "hit_rate", ">"),
              ("amat", "amat", ">"), ("prefetch_issued", "prefetch_issued", ">"),
              ("prefetch_accuracy", "prefetch_accuracy", ">"),
              ("mem_traffic", "mem_traffic", ">")]
    cetak_tabel("Perbandingan desain", rows, kolom1, kelompok="workload")
    tulis_csv("results/results.csv", rows, [k for k, _, _ in kolom1])

    # 2) Bukti revisi: v1 (reset) vs v2 (tolerant) pada workload campuran
    rev_rows = []
    for noise in (0.0, 0.05, 0.1, 0.2, 0.4):
        trace = mixed(noise=noise)
        for dname, make in REV_DESIGNS.items():
            rev_rows.append({"noise": noise, "design": dname, **run(make, trace)})
    kolom2 = [("noise", "noise", ">"), ("design", "design", "<"),
              ("hit_rate", "hit_rate", ">"), ("amat", "amat", ">"),
              ("prefetch_issued", "prefetch_issued", ">"),
              ("prefetch_accuracy", "prefetch_accuracy", ">"),
              ("mem_traffic", "mem_traffic", ">")]
    cetak_tabel("Revisi: v1 (reset) vs v2 (tolerant), workload campuran",
                rev_rows, kolom2, kelompok="noise")
    tulis_csv("results/revisi_campuran.csv", rev_rows, [k for k, _, _ in kolom2])

    # 3) Sapuan ambang confidence (th=0 = prefetch buta)
    sweep = []
    for wname in ("sequential", "random"):
        trace = WORKLOADS[wname]()
        for th in (0, 1, 2, 3):
            s = run(lambda: Cache(SIZE, BLOCK, 2,
                                  ConfidencePrefetcher(threshold=th, policy="reset")), trace)
            sweep.append({"workload": wname, "threshold": th, **s})
    kolom3 = [("workload", "workload", "<"), ("threshold", "threshold", ">"),
              ("hit_rate", "hit_rate", ">"), ("amat", "amat", ">"),
              ("prefetch_issued", "prefetch_issued", ">"),
              ("prefetch_accuracy", "prefetch_accuracy", ">"),
              ("mem_traffic", "mem_traffic", ">")]
    cetak_tabel("Sapuan threshold prefetcher (th=0 = prefetch buta)",
                sweep, kolom3, kelompok="workload")
    tulis_csv("results/threshold_sweep.csv", sweep, [k for k, _, _ in kolom3])

    print("\nHasil disimpan di folder results/ (results.csv, revisi_campuran.csv, threshold_sweep.csv)")


if __name__ == "__main__":
    main()