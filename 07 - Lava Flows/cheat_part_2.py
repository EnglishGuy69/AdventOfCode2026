from typing import Optional
from z3 import *
from z3 import Int, ArithRef

# I did NOT solve part 2 today, but after looking on Reddit and seeing the recommendation to solve this using the
# z3 solver, I tried that. I used AI to learn how to use the library and developed a solution using it to test
# part 1 again which was successful. I submitted part 2 to validate the solution, but don't deserve the gold
# star for Day 7.
#
# I will document this though because I have learned a new library and it could be useful for other problems in the
# future.

class Solution:
    def make_point(self,name):
        return (Real(f"{name}_x"), Real(f"{name}_y"))       # Has to be Real(), not Int()

    def create_or_retrieve_points(self,name):
        '''
        This creates X_x, X_y, ABC_x, ABC_y, SHOVEL_x, SHOVEL_y, etc. and stores them in the variables dictionary
        so we can look up the x/y pair from the base name (X, ABC, SHOVEL). This declares the 'variables' used in the
        equations.
        :param name: e.g. X, ABC, SHOVEL
        :return:
        '''
        if name in self.variables:
            px, py = self.variables[name]
        else:
            px, py = self.make_point(name)
            self.variables[name] = (px, py)
        return px, py

    def __init__(self, filename: str):
        self.expected_answer_1 = None
        self.solver = Solver()
        self.variables: dict[str,tuple[ArithRef,ArithRef]] = {}

        with open(filename, "r") as f:
            for row in f.readlines():
                if row.find('#Answer:') >= 0:                                           # e.g. #Answer:123,456
                    answer = row.split('#Answer:')[-1].strip()
                    self.expected_answer_1 = tuple([int(x) for x in answer.split(',')])
                    continue

                if row.find('is at') >= 0:                                              # e.g. A is at 123,456
                    step_name, arguments = row.strip().split('is at')
                    step_name = step_name.strip()
                    x,y = [int(n) for n in arguments.strip().split(',')]
                    px, py = self.create_or_retrieve_points(step_name.strip())
                    self.solver.add(px == x, py == y)
                elif row.find('is between') >= 0:                                       # e.g. A is between B and C
                    step_name, arguments = row.strip().split('is between')
                    step_name = step_name.strip()
                    step_1, step_2 = [s.strip() for s in arguments.split(' and ')]
                    px, py = self.create_or_retrieve_points(step_name.strip())
                    qx, qy = self.create_or_retrieve_points(step_1)
                    rx, ry = self.create_or_retrieve_points(step_2)
                    self.solver.add(px == (qx+rx)/2, py == (qy+ry)/2)
                elif row.find('is') >= 0:                                               # e.g. A is +1-,-20 from B
                    step_name, arguments = row.strip().split('is')
                    step_name = step_name.strip()
                    deltas, other_step = [s.strip() for s in arguments.split(' from ')]
                    deltas = [int(n) for n in deltas.split(',')]
                    dx, dy = deltas
                    px, py = self.create_or_retrieve_points(step_name)
                    qx, qy = self.create_or_retrieve_points(other_step)
                    self.solver.add(px == qx+dx, py == qy+dy)
                else:
                    raise ValueError('Invalid instruction format')
        pass

    def solve_1(self):
        if self.solver.check() == sat:
            model = self.solver.model()
            shovel_x, shovel_y = self.create_or_retrieve_points('SHOVEL')
            sx = model[shovel_x].as_long()
            sy = model[shovel_y].as_long()
            p = (sx,sy)
            if self.expected_answer_1 is not None:
                assert(p == self.expected_answer_1)

            return p
        else:
            raise ValueError('Invalid instruction format')

    def solve_2(self):
        if self.solver.check() == sat:
            model = self.solver.model()

            X_x, X_y = self.create_or_retrieve_points('X')
            tx = model[X_x].as_long()
            ty = model[X_y].as_long()
            p = (tx, ty)

            return p
        else:
            raise ValueError('Invalid instruction format')

sol_test_1 = Solution('test-1.txt')
ans_test_1 = sol_test_1.solve_1()
print(f"Test 1: {ans_test_1}")

sol_part_1 = Solution('data-1.txt')
ans_part_1 = sol_part_1.solve_1()
print(f"Part 1: {ans_part_1}")

sol_part_2 = Solution('data-1.txt')
ans_part_2 = sol_part_2.solve_2()
print(f"Part 2: {ans_part_2}")
