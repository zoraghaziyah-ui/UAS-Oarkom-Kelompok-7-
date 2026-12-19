class Cache:
    def __init__(self, size=1024, block=16, ways=1, prefetcher=None,
                 hit_time=1, miss_penalty=20):
        if size % (block * ways) != 0:
            raise ValueError("size harus kelipatan block * ways")
        self.size, self.block, self.ways = size, block, ways
        self.sets = size // (block * ways)
        self.prefetcher = prefetcher
        self.hit_time, self.miss_penalty = hit_time, miss_penalty
        # tiap set: list [tag, prefetched_belum_terpakai]; indeks 0 = LRU, terakhir = MRU
        self.data = [[] for _ in range(self.sets)]
        self.hits = self.misses = 0
        self.prefetch_issued = self.prefetch_used = 0

    # ---- helper ----
    def _split(self, blk):
        return blk % self.sets, blk // self.sets

    def _find(self, s, tag):
        for i, e in enumerate(s):
            if e[0] == tag:
                return i
        return -1

    def _insert(self, blk, prefetched):
        idx, tag = self._split(blk)
        s = self.data[idx]
        if len(s) == self.ways:
            s.pop(0)                      # buang LRU
        s.append([tag, prefetched])       # taruh di MRU

    def contains(self, addr):
        idx, tag = self._split(addr // self.block)
        return self._find(self.data[idx], tag) >= 0

    # ---- akses utama ----
    def access(self, addr):
        """Return True jika hit, False jika miss."""
        blk = addr // self.block
        idx, tag = self._split(blk)
        s = self.data[idx]
        i = self._find(s, tag)

        if i >= 0:                                  # HIT
            entry = s.pop(i)
            s.append(entry)                         # jadikan MRU
            self.hits += 1
            if entry[1]:                            # blok hasil prefetch, pertama kali dipakai
                entry[1] = False
                self.prefetch_used += 1
                self._train_and_prefetch(blk)
            return True

        self.misses += 1                            # MISS
        self._insert(blk, prefetched=False)
        self._train_and_prefetch(blk)
        return False

    def _train_and_prefetch(self, blk):
        if self.prefetcher is None:
            return
        for pblk in self.prefetcher.train(blk):
            idx, tag = self._split(pblk)
            if self._find(self.data[idx], tag) < 0:  # jangan prefetch yang sudah ada
                self._insert(pblk, prefetched=True)
                self.prefetch_issued += 1

    # ---- metrik ----
    def stats(self):
        total = self.hits + self.misses
        hit_rate = self.hits / total if total else 0.0
        amat = self.hit_time + (1 - hit_rate) * self.miss_penalty
        acc = (self.prefetch_used / self.prefetch_issued
               if self.prefetch_issued else None)
        return {
            "accesses": total,
            "hit_rate": hit_rate,
            "amat": amat,
            "prefetch_issued": self.prefetch_issued,
            "prefetch_accuracy": acc,
            "mem_traffic": self.misses + self.prefetch_issued,  # blok yang diambil dari memori
        }