
class Solution:
    def __init__(self, filename: str):
        self.parts: list[int] = []  # List of numbers to be counted/sorted.

        with open(filename, "r") as f:
            for row in f.readlines():
                self.parts.append(int(row.strip()))

    def _analyze_parts(self) -> list[tuple[int,int]]:
        '''
        _analyze_parts iterates through each number in the list and adds it to a dictionary that tracks
        the frequency. As new numbers are found they are added with a frequency of 1. Subsequent instances
        increment the count. Finally, we turn the dict into a list of tuples and sort them

        :return: list of tuples (number, frequency) sorted by frequency (descending)
        '''
        part_freq = {}

        for part in self.parts:
            if part in part_freq:
                part_freq[part] += 1
            else:
                part_freq[part] = 1

        count_list: list[tuple[int,int]]
        count_list = sorted([(p, part_freq[p]) for p in part_freq], key=lambda x: x[1], reverse=True)

        return count_list

    def solve_1(self):
        count_list = self._analyze_parts()

        return count_list[0][0] * count_list[1][0] * count_list[2][0]

    def solve_2(self):
        count_list = self._analyze_parts()

        return count_list[-1][0] * count_list[-2][0] * count_list[-3][0]


if __name__ == '__main__':
    sol_test = Solution("test.txt")
    ans_test = sol_test.solve_1()
    print("Test answer:", ans_test)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
