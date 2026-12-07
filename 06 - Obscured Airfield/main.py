import this
from enum import nonmember
from typing import Optional
from math import sqrt
import math

class Solution:
    '''
    Part 1 was reasonably straighforward - using the first corner as an anchor to fill in the top row and the first
    column. Then subsequent positions were filled in by identifying the only connections that contain the two neighbors
    already populated. Edges only need one neighbor, inner positions need two neighbors.

    Part 2 was very confusing. I initially thought we needed to perform geometric translation, rotation and scaling of
    the provided points. However, it turns out that the grid of light numbers (0-N) represented the layout in a larger
    'ground' grid, e.g.

        0 1 2 3 4 5 6 7 8 9
        1
        2
        3     G G G
        4     G G G
        5     G G G
        6
        7
        8
        9

    The goal of part 2 was to determine the offset required to position the grid on the ground, and determine the
    correct orientation - including flipping the grid horizontally and/or vertically and rotating until the three
    supplied 'ground' locations matched the grid (accounting for the offsets).

    The supplied instructions did in fact relate to the 3x3 test grid, even though the 'ground' positions supplied
    were outside the range 0...2.

    This simply required code to rotate and flip the grid and apply an offset, then try all combinations of flipping
    and rotation until the positions matched those supplied.
    '''
    def __init__(self, filename: str):
        self.expected_result = None     # center number from Part 1
        self.expected_result_2 = None   # (N, (X,Y)) from Part 2
        self.coordinate_checks: list[tuple[int,tuple[int,int]]] = [] # Array of 3 points to check the orientation
        self.connections: dict[int, list[int]] = {}     # source data: (n, [m,n,o)

        with open(filename, "r") as f:
            for row in f.readlines():
                # Read the Answer1:N line to validate the first test
                if row.find("Answer1:") >= 0:
                    self.expected_result = int(row.strip().split(':')[1].strip())
                    continue
                # Read the Answer2:N|X,Y line to validate the location of rotated/flipped/shifted position N
                if row.find("Answer2:") >= 0:
                    answer = row.strip().split(':')[1].strip()
                    find_num = int(answer.split('|')[0])
                    if answer.split('|')[1].strip():
                        position = tuple([int(n) for n in answer.split('|')[1].split(',')])
                    else:
                        position = None
                    self.expected_result_2 = (find_num, position)
                    continue
                # Read the Locations:N:X,Y|N,X,Y|N:X,Y line that provides the coordinates that must match rotated/flipped/shifted positions
                if row.find('Locations:') == 0:
                    locations = row[row.find('Locations:')+len('Locations:'):].strip()
                    self.coordinate_checks = [(int(dd[0]), tuple([int(ddd) for ddd in dd[1].split(',')])) for dd in [(d.split(':')) for d in locations.split('|')] ]
                    continue

                # Read all the supplied connection data anbd populate a dictionary in both directions, i.e.
                # 1-2,3
                # 3-2,4
                # Generates:
                # 1: [2,3]
                # 2: [1,3]
                # 3: [2,4,1]
                src, dest = row.strip().split('-')
                src = int(src)
                dest_all = [int(n) for n in dest.split(',')]
                for d in dest_all:
                    if src not in self.connections:
                        self.connections[src] = []

                    if d not in self.connections:
                        self.connections[d] = []

                    self.connections[src].append(d)
                    self.connections[d].append(src)

        pass

        # Create an empty 2D Grid:
        # [[None,None,None],[None,None,None],...]
        # Remember grid[y][x] addressing
        self.grid_side = int(sqrt(len(self.connections)))
        self.grid = []
        for i in range(self.grid_side):
            self.grid.append([None]*self.grid_side)

        # Keep track of which numbers we have already positioned, so we can exclude them efficiently
        self.found = {}

    def find_neighbors(self, x: int, y: int) -> list[int]:
        '''
        Looks at the immediate neighbors in the grid, ignoring locations out of bounds.

               O
             O . O
               O

        :param x: location to find neighbors for
        :param y: location to find neighbors for
        :return: List of neighbors already filled in
        '''
        surrounding = [(-1,0),(0,-1),(0,1),(1,0)]
        return [self.grid[y+dy][x+dx] for dx,dy in surrounding if 0 <=y+dy < self.grid_side and
                                                                  0 <=x+dx<self.grid_side and
                                                                  self.grid[y+dy][x+dx] is not None]

    def is_edge(self, x: int, y: int) -> bool:
        '''
        Determines if a location is on the outer edge (including corners)
        :param x:
        :param y:
        :return: True if on outer edge, or False if in the middle
        '''
        return  x in [0, self.grid_side - 1] or y in [0, self.grid_side - 1]

    def store_found(self, n: int) -> None:
        self.found[n] = 1

    def solve_1(self):
        corners = [c for c in self.connections if len(self.connections[c]) == 2]
        edges_or_corners = [c for c in self.connections if len(self.connections[c]) in [2,3]]

        # Start by populating the corners
        self.grid[0][0] = corners[0]
        self.store_found(self.grid[0][0])

        # now iterate left to right, top to borrom
        for y in range(self.grid_side):
            for x in range(self.grid_side):
                if self.grid[y][x] is not None: # Ignore [0][0] because it is already populated
                    continue

                # find all neighbors, then pick one
                neighbors = self.find_neighbors(x,y)
                any_neighbor = neighbors[0]

                # The current value must be a neighbor or our neighbor, but can't have already been found...
                possible_answers = list(set(self.connections[any_neighbor]) - set(self.found))

                # First line and first column, possible answer must be edge or corner
                if y == 0 or x == 0:
                    possible_answers = set([p for p in possible_answers if p in edges_or_corners])

                # Now check each possible answer, check if the connection includes at least 1 or 2 neighbors
                # depending on whether they are an edge or not.
                for p in possible_answers:

                    matching_neighbors = set(self.connections[p]).intersection(neighbors)

                    first_row = (x == 0)
                    first_column = (y == 0)
                    if (((first_row or first_column) and self.connections[p] != 4 and len(matching_neighbors) >= 1)
                            or
                            len(matching_neighbors) >= 2):
                        self.grid[y][x] = p
                        self.store_found(p)
                        break

                # Validate we found a solution for the current position
                assert self.grid[y][x] is not None

        pos_center = int(self.grid_side / 2)
        return self.grid[pos_center][pos_center]

    def flip_vertically(self):
        for y in range(int(self.grid_side/2)):
            for x in range(self.grid_side):
                self.grid[y][x], self.grid[self.grid_side - y - 1][x] = self.grid[self.grid_side - y - 1][x], self.grid[y][x]

    def flip_horizontally(self):
        for y in range(self.grid_side):
            for x in range(int(self.grid_side/2)):
                self.grid[y][x], self.grid[y][self.grid_side - x - 1] = self.grid[y][self.grid_side - x - 1], self.grid[y][x]

    def rotate_right(self):
        new_grid: list[list[Optional[int]]] = []

        # Create a new empty grid
        for g in range(self.grid_side):
            new_grid.append([None] * self.grid_side)

        for y in range(self.grid_side):
            for x in range(self.grid_side):
                new_grid[x][self.grid_side - y-1] = self.grid[y][x]

        self.grid = new_grid

    def find_position(self, id: int) -> Optional[tuple[int,int]]:
        for y in range(self.grid_side):
            for x in range(self.grid_side):
                if self.grid[y][x] == id:
                    return x,y

        return None

    def shift(self,
              p: tuple[int,int],
              offset: tuple[int,int]) -> tuple[int,int]:
        return (p[0]+offset[0],p[1]+offset[1])

    def solve_2(self):
        self.solve_1()  # Fill in the grid

        target = [self.coordinate_checks[0][1],
                  self.coordinate_checks[1][1],
                  self.coordinate_checks[2][1]]
        for flip_v in [0,1]:
            for flip_h in [0,1]:
                if flip_v == 1:
                    self.flip_vertically()
                if flip_h == 1:
                    self.flip_horizontally()

                for _ in [0,1,2,3]:
                    self.rotate_right()

                    p1 = self.find_position(1)
                    p2 = self.find_position(2)
                    p3 = self.find_position(3)

                    offset = ((target[0][0]-p1[0], target[0][1]-p1[1]))
                    p1_shifted = self.shift(p1,offset)
                    p2_shifted = self.shift(p2,offset)
                    p3_shifted = self.shift(p3,offset)

                    if p1_shifted == target[0] and p2_shifted == target[1] and p3_shifted == target[2]:
                        ans = self.find_position(self.expected_result_2[0])
                        shifted_answer = self.shift(ans, offset)
                        if self.expected_result_2[1]:
                            assert shifted_answer == self.expected_result_2[1]
                        return shifted_answer

if __name__ == '__main__':
    sol_test_1 = Solution("test-1.txt")
    ans_test_1 = sol_test_1.solve_1()
    print("Test 1 answer:", ans_test_1)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    sol_test_2 = Solution("test-1.txt")
    test_ans2 = sol_test_2.solve_2()
    print("Test 2:", test_ans2)


    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
