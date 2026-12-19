"""Generator trace alamat. Semua deterministik (seed tetap) agar bisa diulang."""
import random


def sequential(n=4096, stride=4, base=0):
    """Scan array berurutan."""
    return [base + i * stride for i in range(n)]


def random_access(n=4096, space=64 * 1024, seed=42):
    """Akses acak (word-aligned) dalam ruang `space` byte."""
    rng = random.Random(seed)
    return [rng.randrange(0, space, 4) for _ in range(n)]


def conflict(reps=200, words=8, cache_size=1024):
    """Dua array yang jaraknya = ukuran cache -> index sama (menyerang direct-mapped)."""
    trace = []
    for _ in range(reps):
        for i in range(words):
            trace.append(i * 4)
            trace.append(cache_size + i * 4)
    return trace


def mixed(n=4096, noise=0.1, seed=7, space=64 * 1024):
    """Scan sekuensial yang disisipi akses acak dengan probabilitas `noise` (untuk uji revisi)."""
    rng = random.Random(seed)
    trace, ptr = [], 0
    while len(trace) < n:
        if rng.random() < noise:
            trace.append(rng.randrange(0, space, 4))
        else:
            trace.append(ptr)
            ptr += 4
    return trace


WORKLOADS = {
    "sequential": sequential,
    "random": random_access,
    "conflict": conflict,
}