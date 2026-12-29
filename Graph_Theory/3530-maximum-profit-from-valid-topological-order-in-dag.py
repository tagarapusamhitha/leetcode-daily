class Solution:
    def maxProfit(self, n: int, edges: List[List[int]], score: List[int]) -> int:
        prereq = [0] * n
        for u, v in edges:
            prereq[v] |= 1 << u
        if not edges:
            score.sort()
            return sum(s * (i + 1) for i, s in enumerate(score))
        full = 1 << n
        dp = [-1] * full
        dp[0] = 0

        for mask in range(full):
            cur = dp[mask]
            if cur == -1:
                continue

            # 1-based position for the next node to be placed
            pos = mask.bit_count() + 1

            remaining = (full - 1) ^ mask
            while remaining:
                lsb = remaining & -remaining
                i = lsb.bit_length() - 1
                remaining ^= lsb

                if (mask & prereq[i]) == prereq[i]:
                    nxt = mask | lsb
                    val = cur + score[i] * pos
                    if val > dp[nxt]:
                        dp[nxt] = val

        return dp[full - 1]