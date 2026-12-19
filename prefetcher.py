class ConfidencePrefetcher:
    def __init__(self, threshold=2, degree=1, max_conf=3, policy="tolerant"):
        if policy not in ("reset", "tolerant"):
            raise ValueError("policy harus 'reset' atau 'tolerant'")
        self.threshold, self.degree, self.max_conf = threshold, degree, max_conf
        self.policy = policy
        self.last = None
        self.conf = 0

    def train(self, blk):
        if self.last is not None and blk == self.last + 1:
            self.conf = min(self.conf + 1, self.max_conf)
            self.last = blk
        elif self.policy == "tolerant" and self.conf > 0:
            self.conf -= 1                 # abaikan gangguan, pointer stream tetap
            return []
        else:
            self.conf = 0
            self.last = blk
        if self.conf >= self.threshold:
            return [blk + d for d in range(1, self.degree + 1)]
        return []