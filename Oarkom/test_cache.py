"""Skenario uji fungsional (jalankan: python test_cache.py  atau  pytest)."""
from cache import Cache
from prefetcher import ConfidencePrefetcher


def test_1_cold_miss():
    c = Cache(1024, 16, 1)
    assert c.access(0) is False


def test_2_repeat_hit():
    c = Cache(1024, 16, 1)
    c.access(100)
    assert c.access(100) is True


def test_3_conflict_direct_vs_2way():
    dm, tw = Cache(1024, 16, 1), Cache(1024, 16, 2)
    for _ in range(4):
        for a in (0, 1024):
            dm.access(a); tw.access(a)
    assert dm.hits == 0          # direct-mapped: thrashing
    assert tw.hits == 6          # 2-way: hanya 2 cold miss


def test_4_lru_eviction():
    c = Cache(1024, 16, 2)       # 32 set; 0, 512, 1024 jatuh ke set yang sama
    c.access(0); c.access(512)
    assert c.access(0) is True   # 512 kini LRU
    c.access(1024)               # mengusir 512
    assert c.access(0) is True
    assert c.access(512) is False


def test_5_block_boundary():
    c = Cache(1024, 16, 1)
    assert c.access(0) is False
    assert c.access(15) is True   # byte terakhir blok 0
    assert c.access(16) is False  # byte pertama blok 1


def test_6_prefetch_stops_on_random():
    c = Cache(1024, 16, 2, ConfidencePrefetcher(threshold=2))
    for a in (0, 16, 32):         # 3 blok berurutan -> prefetch blok 3
        c.access(a)
    assert c.prefetch_issued == 1
    for a in (16 * 100, 16 * 300, 16 * 77):   # lompat acak
        c.access(a)
    assert c.prefetch_issued == 1             # tidak ada prefetch baru


def test_7_prefetch_used_counts():
    c = Cache(1024, 16, 2, ConfidencePrefetcher(threshold=2))
    for a in (0, 16, 32, 48):
        c.access(a)
    assert c.prefetch_used == 1 and c.contains(48)


def test_9_tolerant_vs_reset_with_noise():
    seq = (0, 16, 32, 16 * 100, 48)   # blok 0,1,2, gangguan acak, lalu blok 3 (hasil prefetch)
    v1 = Cache(1024, 16, 2, ConfidencePrefetcher(policy="reset"))
    v2 = Cache(1024, 16, 2, ConfidencePrefetcher(policy="tolerant"))
    for a in seq:
        v1.access(a); v2.access(a)
    assert v1.prefetch_issued == 1    # v1 kehilangan stream
    assert v2.prefetch_issued == 2    # v2 melanjutkan stream


def test_8_invalid_config():
    try:
        Cache(1000, 16, 2)
    except ValueError:
        return
    raise AssertionError("seharusnya ValueError")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("LULUS", t.__name__)
    print(f"\n{len(tests)} skenario lulus.")