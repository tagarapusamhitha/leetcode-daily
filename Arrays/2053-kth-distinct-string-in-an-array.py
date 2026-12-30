class Solution:
    def kthDistinct(self, arr: list[str], k: int) -> str:
        unique=[]
        for word in arr:
            if arr.count(word)==1:
                unique.append(word)
        if k<=len(unique):
            return unique[k-1]
        else:
                return ""
        

        