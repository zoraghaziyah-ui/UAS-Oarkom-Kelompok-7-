import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"],
    "axes.unicode_minus": False,
    "hatch.linewidth": 1.2,
})

OUT = "figures"
DPI = 200


# ---------------------------------------------------------------- util
def baca(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            if k in ("workload", "design"):
                continue
            r[k] = float(v) if v != "" else None
    return rows


def kom(v, d=2):
    """Angka dengan koma desimal."""
    return f"{v:.{d}f}".replace(".", ",")


def simpan(fig, nama):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, nama)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("dibuat:", path)


# ------------------------------------------------- primitif diagram/flowchart
def kanvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def kotak(ax, cx, cy, w, h, teks, fs=13, dashed=False, bulat=0.25):
    ax.add_patch(FancyBboxPatch(
        (cx - w / 2, cy - h / 2), w, h,
        boxstyle=f"round,pad=0,rounding_size={bulat}",
        fc="white", ec="black", lw=2.2, ls="--" if dashed else "-"))
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, linespacing=1.3)


def terminator(ax, cx, cy, w, h, teks, fs=13):
    kotak(ax, cx, cy, w, h, teks, fs=fs, bulat=h / 2)


def subproses(ax, cx, cy, w, h, teks, fs=13):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc="white", ec="black", lw=2.2))
    for dx in (-w / 2 + 0.35, w / 2 - 0.35):
        ax.plot([cx + dx, cx + dx], [cy - h / 2, cy + h / 2], color="black", lw=2.2)
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, linespacing=1.3)


def proses(ax, cx, cy, w, h, teks, fs=13):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc="white", ec="black", lw=2.2))
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, linespacing=1.3)


def keputusan(ax, cx, cy, w, h, teks, fs=13):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, fc="white", ec="black", lw=2.2))
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, linespacing=1.3)


def panah(ax, pts, label=None, lpos=None, ha="left", va="center", dua=False,
          ls="-", fs=13):
    """Garis bersiku dengan kepala panah di ujung. dua=True: kepala di kedua ujung."""
    xs, ys = zip(*pts)
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color="black", lw=2, ls=ls, solid_capstyle="butt")
    style = "<->" if dua and len(pts) == 2 else "->"
    ax.annotate("", xy=pts[-1], xytext=pts[-2],
                arrowprops=dict(arrowstyle=style, lw=2, color="black", ls=ls,
                                shrinkA=0, shrinkB=0, mutation_scale=18))
    if label:
        ax.text(lpos[0], lpos[1], label, fontsize=fs, style="italic", ha=ha, va=va,
                linespacing=1.2)


# ------------------------------------------------------------ 1. diagram blok
def diagram_blok():
    fig, ax = kanvas(16, 10.6, (0, 20), (-0.3, 13.2))
    W, H = 4.2, 2.2
    c = [2.6, 7.5, 12.4, 17.3]
    y1, y2, y3, y4 = 11.8, 8.2, 4.6, 1.0

    # baris 1
    kotak(ax, c[0], y1, W, H, "Alamat CPU\n(bilangan bulat)")
    kotak(ax, c[1], y1, W, H, "Pemecah alamat\ntag | index | offset")
    kotak(ax, c[2], y1, W, H, "Dekoder set\n(dari index)")
    kotak(ax, c[3], y1, W, H, "Array tag per set\n(W way, urutan LRU)")
    for i in range(3):
        panah(ax, [(c[i] + W / 2, y1), (c[i + 1] - W / 2, y1)])

    # baris 2 (kanan ke kiri)
    kotak(ax, c[3], y2, W, H, "Komparator tag\n(W = 1 atau 2)")
    kotak(ax, c[2], y2, W, H, "Hit?\n(tag cocok)")
    kotak(ax, c[1], y2, W, H, "Data ke CPU\n(offset memilih kata)")
    panah(ax, [(c[3], y1 - H / 2), (c[3], y2 + H / 2)])
    panah(ax, [(c[3] - W / 2, y2), (c[2] + W / 2, y2)])
    panah(ax, [(c[2] - W / 2, y2), (c[1] + W / 2, y2)], "hit",
          (c[2] - W / 2 - 0.35, y2 + 0.45), ha="center")

    # baris 3
    cx_p, w_p = 10.0, 8.6
    kotak(ax, c[0], y3, W, H, "Memori utama\n(penalti miss)")
    kotak(ax, cx_p, y3, w_p, 2.6, "Penggantian blok saat miss\nDM: satu tempat tetap\n2-way: buang blok LRU")
    panah(ax, [(c[2], y2 - H / 2), (c[2], y3 + 1.3)], "miss", (c[2] + 0.3, (y2 + y3) / 2 + 0.1))
    panah(ax, [(c[0] + W / 2, y3), (cx_p - w_p / 2, y3)], dua=True)
    panah(ax, [(cx_p + w_p / 2, y3), (c[3], y3), (c[3], y2 - H / 2)],
          "perbarui tag,\nLRU", (c[3] + 0.3, y3 + 1.15))

    # baris 4: prefetcher (desain usulan)
    kotak(ax, cx_p, y4, w_p, 2.0,
          "Prefetcher confidence (desain usulan)\nblok terakhir + counter 0 sampai 3\ncounter ≥ threshold: prefetch blok b+1",
          fs=12, dashed=True)
    panah(ax, [(8.3, y3 - 1.3), (8.3, y4 + 1.0)],
          "latih(blok): saat miss\natau hit pertama blok prefetch", (8.1, (y3 + y4) / 2), ha="right", fs=12)
    panah(ax, [(11.7, y4 + 1.0), (11.7, y3 - 1.3)],
          "prefetch blok b+1\n(ditandai prefetched)", (11.9, (y3 + y4) / 2), ha="left", fs=12)
    simpan(fig, "diagram_blok.png")


# --------------------------------------------------------- 2. flowchart akses
def flowchart_akses():
    fig, ax = kanvas(11.8, 13.5, (-1.0, 17.0), (0, 20))
    xm, xl, xr = 8.4, 2.8, 14.2
    terminator(ax, xm, 19.0, 5.6, 1.3, "Mulai: access(alamat)")
    proses(ax, xm, 16.7, 8.2, 1.9, "blk = alamat // ukuran_blok\nindex = blk mod jumlah_set\ntag = blk div jumlah_set", fs=12)
    proses(ax, xm, 14.2, 6.4, 1.3, "Cari tag pada set[index]", fs=12)
    keputusan(ax, xm, 11.6, 4.2, 2.6, "Tag\nditemukan?", fs=12)
    panah(ax, [(xm, 18.35), (xm, 17.65)])
    panah(ax, [(xm, 15.75), (xm, 14.85)])
    panah(ax, [(xm, 13.55), (xm, 12.9)])

    # cabang HIT (kiri)
    proses(ax, xl, 11.6, 3.8, 1.9, "hit += 1\nJadikan blok\nMRU", fs=12)
    x1, x2 = xl + 1.9, xm - 2.1
    panah(ax, [(x2, 11.6), (x1, 11.6)], "Ya", ((x1 + x2) / 2, 11.95), ha="center")
    keputusan(ax, xl, 8.3, 5.0, 3.0, "Blok hasil prefetch\ndan baru pertama\ndipakai?", fs=11)
    panah(ax, [(xl, 10.65), (xl, 9.8)])
    subproses(ax, xl, 4.9, 5.0, 2.0, "prefetch_terpakai += 1\nLatih prefetcher\n(flowchart prefetcher)", fs=10.5)
    panah(ax, [(xl, 6.8), (xl, 5.9)], "Ya", (xl + 0.25, 6.4))
    terminator(ax, xl, 1.9, 5.0, 1.3, "Selesai: HIT", fs=12)
    panah(ax, [(xl, 3.9), (xl, 2.55)])
    panah(ax, [(xl - 2.5, 8.3), (-0.4, 8.3), (-0.4, 1.9), (xl - 2.5, 1.9)],
          "Tidak", (-0.25, 8.7), ha="left")

    # cabang MISS (kanan)
    proses(ax, xr, 11.6, 4.4, 2.4, "miss += 1\nMasukkan blok ke set\n(buang LRU bila set\npenuh)", fs=11)
    x1, x2 = xm + 2.1, xr - 2.2
    panah(ax, [(x1, 11.6), (x2, 11.6)], "Tidak", ((x1 + x2) / 2, 11.95), ha="center")
    subproses(ax, xr, 7.7, 4.4, 2.4, "Latih prefetcher dan\nprefetch bila perlu\n(flowchart prefetcher)", fs=10.5)
    panah(ax, [(xr, 10.4), (xr, 8.9)])
    terminator(ax, xr, 4.3, 4.4, 1.3, "Selesai: MISS", fs=12)
    panah(ax, [(xr, 6.5), (xr, 4.95)])
    ax.text(xr, 2.9, "Langkah prefetcher hanya\nberlaku pada desain usulan.", ha="center",
            va="center", fontsize=10.5, style="italic")
    simpan(fig, "flowchart_akses.png")


# ------------------------------------------------------ 3. flowchart prefetcher
def flowchart_prefetcher():
    fig, ax = kanvas(11.8, 14.5, (0, 17.8), (0, 21.5))
    xm, xl, xr = 9.0, 2.6, 15.2
    terminator(ax, xm, 20.4, 5.2, 1.3, "Mulai: train(blk)")
    keputusan(ax, xm, 17.5, 5.6, 3.0, "last ada dan\nblk = last + 1?", fs=12)
    panah(ax, [(xm, 19.75), (xm, 19.0)])

    # Ya: kiri
    proses(ax, xl, 17.5, 4.2, 2.0, "conf = min(conf + 1,\nmax_conf)\nlast = blk", fs=11)
    x1, x2 = xl + 2.1, xm - 2.8
    panah(ax, [(x2, 17.5), (x1, 17.5)], "Ya", ((x1 + x2) / 2, 17.85), ha="center")

    # Tidak: bawah
    keputusan(ax, xm, 13.6, 5.6, 3.0, "policy = tolerant\ndan conf > 0?", fs=12)
    panah(ax, [(xm, 16.0), (xm, 15.1)], "Tidak", (xm + 0.25, 15.55))

    # Ya (tolerant): kanan
    proses(ax, xr, 13.6, 4.0, 2.0, "conf = conf - 1\n(abaikan gangguan,\nlast tetap)", fs=11)
    x1, x2 = xm + 2.8, xr - 2.0
    panah(ax, [(x1, 13.6), (x2, 13.6)], "Ya", ((x1 + x2) / 2, 13.95), ha="center")
    terminator(ax, xr, 10.3, 4.0, 1.5, "Selesai: tidak ada\nprefetch (return [])", fs=11)
    panah(ax, [(xr, 12.6), (xr, 11.05)])

    # Tidak: bawah lagi
    proses(ax, xm, 10.3, 4.4, 1.6, "conf = 0\nlast = blk", fs=12)
    panah(ax, [(xm, 12.1), (xm, 11.1)], "Tidak", (xm + 0.25, 11.6))

    # gabung ke keputusan threshold
    keputusan(ax, xm, 6.9, 5.4, 2.8, "conf ≥ threshold?", fs=12)
    panah(ax, [(xm, 9.5), (xm, 8.3)])
    panah(ax, [(xl, 16.5), (xl, 6.9), (xm - 2.7, 6.9)])

    # hasil
    subproses(ax, xm, 3.2, 7.4, 2.3, "Kembalikan blk + 1 sebagai kandidat\nprefetch (dimasukkan ke cache\nbila belum ada)", fs=11)
    panah(ax, [(xm, 5.5), (xm, 4.35)], "Ya", (xm + 0.25, 4.95))
    proses(ax, xr, 6.9, 4.0, 1.5, "return [] (tidak ada\nprefetch)", fs=11)
    x1, x2 = xm + 2.7, xr - 2.0
    panah(ax, [(x1, 6.9), (x2, 6.9)], "Tidak", ((x1 + x2) / 2, 7.25), ha="center")
    terminator(ax, xm, 0.7, 4.4, 1.2, "Selesai", fs=12)
    panah(ax, [(xm, 2.05), (xm, 1.3)])
    panah(ax, [(xr, 6.15), (xr, 0.7), (xm + 2.2, 0.7)])
    simpan(fig, "flowchart_prefetcher.png")


# ----------------------------------------------------------- 4. hasil eksperimen
DESAIN = [
    ("baseline_DM", "Direct-mapped", dict(hatch="..", fc="white")),
    ("alt_2way_LRU", "2-way LRU", dict(hatch="//", fc="white")),
    ("pembanding_prefetch_buta", "2-way + prefetch buta", dict(hatch="xx", fc="white")),
    ("usulan_2way+pref", "2-way + prefetcher confidence (usulan)", dict(hatch=None, fc="#3a3a3a")),
]
WORKLOAD = [("sequential", "Sekuensial"), ("random", "Acak"), ("conflict", "Loop konflik")]


def hasil_eksperimen():
    rows = baca(os.path.join("results", "results.csv"))
    nilai = {(r["workload"], r["design"]): r for r in rows}
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4))
    lebar = 0.19

    for ax, kunci, judul, ylabel, fmt, ymax in (
        (axes[0], "hit_rate", "(a) Hit rate", "Hit rate (%)", lambda v: kom(v * 100, 2), 135),
        (axes[1], "mem_traffic", "(b) Trafik memori (jumlah blok diambil dari memori)",
         "Jumlah blok", lambda v: f"{int(v)}", 11500),
    ):
        for j, (dk, dn, gaya) in enumerate(DESAIN):
            xs, hs = [], []
            for i, (wk, _) in enumerate(WORKLOAD):
                v = nilai[(wk, dk)][kunci]
                tinggi = v * 100 if kunci == "hit_rate" else v
                x = i + (j - 1.5) * lebar
                ax.bar(x, tinggi, lebar * 0.92, ec="black", lw=1.4, label=dn if i == 0 else None,
                       hatch=gaya["hatch"], fc=gaya["fc"])
                ax.text(x, tinggi + ymax * 0.012, fmt(v), ha="center", va="bottom",
                        rotation=90, fontsize=11)
        ax.set_xticks(range(len(WORKLOAD)))
        ax.set_xticklabels([n for _, n in WORKLOAD], fontsize=14)
        ax.set_ylim(0, ymax)
        ax.set_ylabel(ylabel, fontsize=14)
        ax.set_title(judul, fontsize=15)
        ax.tick_params(axis="y", labelsize=12)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_yticks(range(0, 101, 20))

    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, fontsize=12, frameon=False,
               bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    simpan(fig, "hasil_eksperimen.png")


# ---------------------------------------------------------------- 5. hasil revisi
REV = [
    ("2way_tanpa_prefetch", "2-way tanpa prefetch", dict(marker="s", ls=":", color="#777777", lw=2)),
    ("usulan_v1_reset", "Usulan v1 (reset)", dict(marker="o", ls="--", color="black", lw=2)),
    ("usulan_v2_tolerant", "Usulan v2 (tolerant, revisi)", dict(marker="^", ls="-", color="black", lw=3)),
    ("prefetch_buta", "Prefetch buta", dict(marker="x", ls="-.", color="#555555", lw=2, ms=9)),
]


def hasil_revisi():
    rows = baca(os.path.join("results", "revisi_campuran.csv"))
    noises = sorted({r["noise"] for r in rows})
    pos = list(range(len(noises)))
    label_x = [f"{int(round(n * 100))}" for n in noises]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.4))

    paneldef = (
        ("hit_rate", "(a) Hit rate", "Hit rate (%)", 100),
        ("prefetch_accuracy", "(b) Akurasi prefetch", "Akurasi prefetch (%)", 100),
        ("mem_traffic", "(c) Trafik memori", "Jumlah blok", 1),
    )
    for ax, (kunci, judul, ylabel, skala) in zip(axes, paneldef):
        for dk, dn, gaya in REV:
            ys = []
            xs = []
            for p, n in zip(pos, noises):
                r = next(r for r in rows if r["noise"] == n and r["design"] == dk)
                if r[kunci] is None:
                    continue
                xs.append(p)
                ys.append(r[kunci] * skala)
            if ys:
                ax.plot(xs, ys, label=dn, ms=gaya.pop("ms", 8), **gaya)
        ax.set_xticks(pos)
        ax.set_xticklabels(label_x, fontsize=13)
        ax.set_xlabel("Proporsi akses acak / noise (%)", fontsize=13)
        ax.set_ylabel(ylabel, fontsize=13)
        ax.set_title(judul, fontsize=15)
        ax.tick_params(axis="y", labelsize=12)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", ls=":", color="#bbbbbb")
    axes[0].set_ylim(0, 105)
    axes[1].set_ylim(0, 105)
    axes[2].set_ylim(0, 4200)

    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, fontsize=12, frameon=False,
               bbox_to_anchor=(0.5, -0.05))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    simpan(fig, "hasil_revisi.png")


if __name__ == "__main__":
    diagram_blok()
    flowchart_akses()
    flowchart_prefetcher()
    hasil_eksperimen()
    hasil_revisi()
