import random
import sys
from cache import Cache
from prefetcher import ConfidencePrefetcher

GARIS = "=" * 40
DEF_CACHE, DEF_BLOK, DEF_WAY_SA, DEF_AKSES, DEF_THRESHOLD = 16, 4, 2, 24, 2

DESAIN = {
    "1": "Direct Mapping",
    "2": "Set Associative Mapping",
    "3": "Set Associative + Prefetcher (Usulan)",
}
WORKLOAD = {
    "1": "Sequential Access",
    "2": "Random Access",
    "3": "Repeated Access",
    "4": "Input Manual (ketik alamat sendiri)",
}


class Kembali(Exception):
    """Dilempar saat pengguna mengetik 'b' untuk kembali satu langkah."""


# ---------- input helper ----------
def baca(prompt, boleh_kembali=True):
    """input() yang aman. 'b' = kembali satu langkah (jika boleh)."""
    try:
        teks = input(prompt).strip()
    except EOFError:
        print("\n[!] Tidak ada input yang bisa dibaca.")
        print("    Jalankan program lewat TERMINAL:  python simulasi.py")
        print("    (bukan lewat panel Output Code Runner).")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nDibatalkan.")
        sys.exit(0)
    if boleh_kembali and teks.lower() == "b":
        raise Kembali
    return teks


def tanya_pilihan(prompt, pilihan, boleh_kembali=True):
    while True:
        jawab = baca(prompt, boleh_kembali)
        if jawab in pilihan:
            return jawab
        print(f"Pilihan tidak valid. Masukkan salah satu dari: {', '.join(pilihan)}\n")


def tanya_int(prompt, minimum=1, default=None):
    while True:
        teks = baca(prompt)
        if teks == "" and default is not None:
            return default
        try:
            nilai = int(teks)
            if nilai >= minimum:
                return nilai
            print(f"Masukkan bilangan bulat >= {minimum}.\n")
        except ValueError:
            print("Input harus berupa bilangan bulat.\n")


def tanya_ya_tidak(prompt, boleh_kembali=True):
    return tanya_pilihan(prompt, ("y", "n", "Y", "N"), boleh_kembali).lower() == "y"


def tanya_alamat():
    """Baca daftar alamat dari pengguna (dipisah spasi atau koma)."""
    while True:
        teks = baca("Masukkan alamat (pisahkan dengan spasi atau koma, contoh: 1 2 3 1 2 4 5): ")
        bagian = teks.replace(",", " ").split()
        if not bagian:
            print("Minimal satu alamat harus dimasukkan.\n")
            continue
        try:
            alamat = [int(b) for b in bagian]
        except ValueError:
            print("Semua alamat harus bilangan bulat.\n")
            continue
        if any(a < 0 for a in alamat):
            print("Alamat tidak boleh negatif.\n")
            continue
        return alamat


# ---------- workload ----------
def workload_sequential(n, ukuran_cache):
    return list(range(n))


def workload_random(n, ukuran_cache):
    return [random.randrange(0, 2 * ukuran_cache) for _ in range(n)]


def workload_repeated(n, ukuran_cache):
    """0 dan ukuran_cache bergantian -> index sama pada direct mapping."""
    return [0 if i % 2 == 0 else ukuran_cache for i in range(n)]


GENERATOR = {"1": workload_sequential, "2": workload_random, "3": workload_repeated}


# ---------- konfigurasi ----------
def tanya_konfigurasi(kode_desain):
    """Return (ukuran_cache, ukuran_blok, ways, jumlah_akses, threshold)."""
    ways_default = 1 if kode_desain == "1" else DEF_WAY_SA
    if tanya_ya_tidak(f"\nPakai konfigurasi default (cache {DEF_CACHE} byte, blok {DEF_BLOK} byte, "
                      f"{DEF_AKSES} akses)? (y/n, b = kembali): "):
        return DEF_CACHE, DEF_BLOK, ways_default, DEF_AKSES, DEF_THRESHOLD

    while True:
        ukuran = tanya_int(f"Ukuran cache (byte) [{DEF_CACHE}]: ", 1, DEF_CACHE)
        blok = tanya_int(f"Ukuran blok (byte) [{DEF_BLOK}]: ", 1, DEF_BLOK)
        if kode_desain == "1":
            ways = 1
        else:
            ways = tanya_int(f"Jumlah way [{DEF_WAY_SA}]: ", 2, DEF_WAY_SA)
        try:
            Cache(ukuran, blok, ways)   # validasi konfigurasi
        except ValueError:
            print(f"Konfigurasi tidak valid: ukuran cache harus kelipatan blok x way "
                  f"({blok} x {ways} = {blok * ways}). Coba lagi.\n")
            continue
        akses = tanya_int(f"Jumlah akses (untuk workload otomatis) [{DEF_AKSES}]: ", 1, DEF_AKSES)
        threshold = DEF_THRESHOLD
        if kode_desain == "3":
            threshold = tanya_int(f"Threshold confidence prefetcher (0 = prefetch buta) "
                                  f"[{DEF_THRESHOLD}]: ", 0, DEF_THRESHOLD)
        return ukuran, blok, ways, akses, threshold


# ---------- alur pemilihan (dengan tombol kembali) ----------
def pilih_parameter():
    """Return (kd, kw, konfigurasi, trace), atau None jika pengguna memilih keluar."""
    langkah = 0
    kd = kw = konfig = trace = None
    while True:
        try:
            if langkah == 0:
                print(GARIS)
                print("       SIMULASI CACHE MEMORY")
                print(GARIS)
                print("\nPilih Desain Cache:")
                for k, nama in DESAIN.items():
                    print(f"{k}. {nama}")
                print("0. Keluar")
                kd = tanya_pilihan("\nMasukkan pilihan: ", list(DESAIN) + ["0"])
                if kd == "0":
                    return None
                langkah = 1
            elif langkah == 1:
                print("\nPilih Workload:")
                for k, nama in WORKLOAD.items():
                    print(f"{k}. {nama}")
                print("b. Kembali ke pilihan desain")
                kw = tanya_pilihan("\nMasukkan pilihan: ", list(WORKLOAD))
                langkah = 2
            elif langkah == 2:
                konfig = tanya_konfigurasi(kd)
                langkah = 3 if kw == "4" else 4
            elif langkah == 3:
                print()
                trace = tanya_alamat()
                langkah = 4
            else:
                if kw != "4":
                    trace = GENERATOR[kw](konfig[3], konfig[0])
                return kd, kw, konfig, trace
        except Kembali:
            if langkah == 0:
                print("(Sudah di menu awal. Ketik 0 untuk keluar.)\n")
            else:
                langkah -= 1
                print("\n--- Kembali ---")


# ---------- jalankan simulasi ----------
def jalankan(kd, kw, konfig, trace):
    ukuran, blok, ways, _, threshold = konfig
    prefetcher = ConfidencePrefetcher(threshold=threshold) if kd == "3" else None
    cache = Cache(ukuran, blok, ways, prefetcher)

    print("\nMemulai Simulasi...\n")
    info = f"Konfigurasi : cache {ukuran} byte, blok {blok} byte, {ways}-way ({cache.sets} set)"
    if kd == "3":
        info += f", prefetch threshold {threshold}"
    print(info + "\n")

    if kd == "3":
        print(f"{'Alamat':<10}{'Status':<8}Keterangan")
        print("-" * 40)
    else:
        print(f"{'Alamat':<10}Status")
        print("-" * 16)

    for alamat in trace:
        issued0, used0 = cache.prefetch_issued, cache.prefetch_used
        status = "HIT" if cache.access(alamat) else "MISS"
        if kd == "3":
            catatan = []
            if cache.prefetch_used > used0:
                catatan.append("hit berkat prefetch")
            if cache.prefetch_issued > issued0:
                catatan.append(f"prefetch blok {alamat // blok + 1}")
            print(f"{alamat:<10}{status:<8}{'; '.join(catatan)}")
        else:
            print(f"{alamat:<10}{status}")

    total = cache.hits + cache.misses
    print("\n" + GARIS)
    print("HASIL SIMULASI")
    print(GARIS)
    print(f"Desain      : {DESAIN[kd]}")
    print(f"Workload    : {WORKLOAD[kw]}")
    print(f"Total Akses : {total}")
    print(f"Cache Hit   : {cache.hits}")
    print(f"Cache Miss  : {cache.misses}")
    print(f"Hit Rate    : {cache.hits / total * 100:.2f}%")
    print(f"Miss Rate   : {cache.misses / total * 100:.2f}%")
    if kd == "3":
        s = cache.stats()
        akurasi = ("-" if s["prefetch_accuracy"] is None
                   else f"{s['prefetch_accuracy'] * 100:.2f}%")
        print("-" * 40)
        print(f"Prefetch Dikeluarkan : {s['prefetch_issued']}")
        print(f"Prefetch Terpakai    : {cache.prefetch_used}")
        print(f"Akurasi Prefetch     : {akurasi}")
        print(f"Trafik Memori (blok) : {s['mem_traffic']}")
    print(GARIS)


def main():
    while True:
        hasil = pilih_parameter()
        if hasil is None:
            print("Terima kasih.")
            break
        jalankan(*hasil)
        if not tanya_ya_tidak("\nKembali ke menu awal? (y = menu awal, n = keluar): ",
                              boleh_kembali=False):
            print("Terima kasih.")
            break
        print()


if __name__ == "__main__":
    main()