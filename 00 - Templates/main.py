from typing import Optional

class Solution:
    def __init__(self, filename: str):
        pass

    def solve_1(self):
        pass

    def solve_2(self):
        pass


if __name__ == '__main__':
    sol_test_1 = Solution("test-1.txt")
    ans_test_1 = sol_test_1.solve_1()
    print("Test 1 answer:", ans_test_1)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    sol_test_2 = Solution("test-2.txt")
    ans_test_2 = sol_test_2.solve_2()
    print("Test 2 answer:", ans_test_2)

    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
