from typing import Optional

class Forest:
    def __init__(self, data: list[str]):
        self.raw_data = data
        self.expected_result: Optional[int] = None
        self.data_points: list[tuple[int,int]] = []

        try:
            self.expected_result = int(data[0])
            data = data[1:]
        except ValueError:
            pass  # This request does not have a number in front

        for y, row in enumerate(data):
            for x, col in enumerate(row):
                if data[y][x] == '#':
                    self.data_points.append((x, y))

class Solution:
    def __init__(self, filename: str):
        self.forests: list[Forest] = []
        self.load(filename)

    def load(self, filename: str):
        with open(filename, "r") as f:
            buffer = []
            for line in f.readlines():
                if line.strip() == '':
                    self.forests.append(Forest(buffer))
                    buffer = []
                else:
                    buffer.append(line.strip())

            if buffer:
                self.forests.append(Forest(buffer))

    def find_squares(self, forest: Forest) -> int:
        ret: list[tuple[tuple[int,int],tuple[int,int],tuple[int,int],tuple[int,int]]] = []

        for i,top_left in enumerate(forest.data_points):
            for top_right in forest.data_points[i+1:]:
                if not (top_left[1] == top_right[1] and top_left[0] < top_right[0]):
                    continue

                for bottom_left in forest.data_points[i+1:]:
                    if not (top_left[0] == bottom_left[0] and
                            bottom_left[1] > top_left[1] and
                            top_right[0] - top_left[0] == bottom_left[1] - top_left[1]):
                        continue

                    for bottom_right in forest.data_points[i+1:]:
                        if not (top_right[0] == bottom_right[0] and bottom_left[1] == bottom_right[1] and bottom_right[0] - bottom_left[0] == top_right[0] - top_left[0]):
                            continue

                        ret.append((top_left,top_right,bottom_left,bottom_right))

        return len(ret)

    @staticmethod
    def find_squares_v2(forest: Forest) -> int:
        squares: list[list[tuple[int,int],tuple[int,int],tuple[int,int],tuple[int,int]]] = []

        for i,corner_1 in enumerate(forest.data_points):
            for i, corner_3 in enumerate(forest.data_points):
                if corner_1[0] == corner_3[0] or corner_1[1] == corner_3[1]: # check for no area
                    continue

                if abs(corner_3[0] - corner_1[0]) != abs(corner_3[1] - corner_1[1]):  # check for equal sides
                    continue

                square = sorted([corner_1, corner_3], key=lambda p: (p[0],p[1]))

                corner_2 = (square[0][0],square[1][1])
                corner_4 = (square[1][0],square[0][1])

                # Now check for the other two corners:
                if corner_2 not in forest.data_points or corner_4 not in forest.data_points:
                    continue

                square.append(corner_2)
                square.append(corner_4)

                square = sorted(square, key=lambda p: (p[0],p[1]))

                if square not in squares:
                    squares.append(square)


        return len(squares)

    @staticmethod
    def find_squares_all_orientations(forest: Forest) -> int:
        squares: list[list[tuple[int,int]]] = []

        for i,corner_1 in enumerate(forest.data_points):
            for i, corner_2 in enumerate(forest.data_points):
                if corner_1 == corner_2:
                    continue

                if corner_2[0] <= corner_1[0]: # ensure corner 2 is to the right of corner 1 (above or below)
                    continue

                square = sorted([corner_1, corner_2], key=lambda p: (p[0],p[1]))

                dx = corner_2[0] - corner_1[0]  # always positive
                dy = corner_2[1] - corner_1[1]  # could be positive or negative

                corner_4 = (corner_1[0] - dy, corner_1[1] + dx)
                corner_3 = (corner_4[0] + dx, corner_4[1] + dy)


                if corner_4 not in forest.data_points or corner_3 not in forest.data_points:
                    continue

                square.append(corner_4)
                square.append(corner_3)
                square = sorted(square, key=lambda p: (p[0],p[1]))

                if square not in squares:
                    squares.append(square)


        return len(squares)

    def solve_1(self):
        ans: Optional[int] = None
        for forest in self.forests:
            ans = Solution.find_squares_v2(forest)
            if forest.expected_result is not None:
                assert(forest.expected_result == ans)

        return ans

    def solve_2(self):
        ans: Optional[int] = None
        for forest in self.forests:
            ans = Solution.find_squares_all_orientations(forest)
            if forest.expected_result is not None:
                assert(forest.expected_result == ans)

        return ans


if __name__ == '__main__':
    sol_test_1 = Solution("test-1.txt")
    ans_test_1 = sol_test_1.solve_1()
    print("Test answer 1:", ans_test_1)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    sol_test_2 = Solution("test-2.txt")
    ans_test_2 = sol_test_2.solve_2()
    print("Test Answer 2:", ans_test_2)

    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
