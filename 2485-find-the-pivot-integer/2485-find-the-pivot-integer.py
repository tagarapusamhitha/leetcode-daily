class Solution:
    def pivotInteger(self, n: int) -> int:
        total = n * (n + 1) // 2
        prefix_sum = 0

        for x in range(1, n + 1):
            prefix_sum += x
            suffix_sum = total - prefix_sum + x
            if prefix_sum == suffix_sum:
                return x

        return -1