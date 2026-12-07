from typing import Optional
from enum import Enum

class InstructionsSet:
    def __init__(self):
        self.instructions: dict[str,"InstructionStep"] = {}

    def find_step(self, step_name: str) -> "InstructionStep":
        return self.instructions.get(step_name, None)

class InstructionStep:
    def __init__(self, instructions_set: InstructionsSet, step_name: str):
        instructions_set.instructions[step_name.strip().upper()] = self
        self.instructions_set = instructions_set
        self.step_name = step_name.strip().upper()

    def get_position(self) -> tuple[int,int]:
        raise NotImplementedError()

    def __str__(self):
        return self.step_name

class IsAtInstruction(InstructionStep):
    def __init__(self, instructions_set: InstructionsSet, step_name: str, x: int, y: int) -> None:
        super().__init__(instructions_set, step_name)
        self.x = x
        self.y = y

    def get_position(self) -> tuple[int,int]:
        return self.x, self.y

class IsRelativeInstruction(InstructionStep):
    def __init__(self,
                 instructions_set: InstructionsSet,
                 step_name: str,
                 dx: int,
                 dy: int,
                 other_step: str) -> None:
        super().__init__(instructions_set, step_name)
        self.dx = dx
        self.dy = dy
        self.other_step = other_step

    def get_position(self) -> tuple[int,int]:
        (x,y) = self.instructions_set.find_step(self.other_step).get_position()
        return x+self.dx, y+self.dy

class IsBetweenInstruction(InstructionStep):
    def __init__(self,
                 instructions_set: InstructionsSet,
                 step_name: str,
                 step_1: str,
                 step_2: str) -> None:
        super().__init__(instructions_set, step_name)
        self.step_1 = step_1
        self.step_2 = step_2

    def get_position(self) -> tuple[int,int]:
        (x1,y1) = self.instructions_set.find_step(self.step_1).get_position()
        (x2,y2) = self.instructions_set.find_step(self.step_2).get_position()
        return int((x1+x2)/2), int((y1+y2)/2)


class Solution:
    def __init__(self, filename: str):
        self.expected_answer_1 = None
        self.instruction_set = InstructionsSet()
        self.instructions: list[InstructionStep] = []

        with open(filename, "r") as f:
            for row in f.readlines():
                if row.find('#Answer:') >= 0:
                    answer = row.split('#Answer:')[-1].strip()
                    self.expected_answer = tuple([int(x) for x in answer.split(',')])
                    continue

                if row.find('is at') >= 0:
                    step_name, arguments = row.strip().split('is at')
                    x,y = [int(n) for n in arguments.split(',')]
                    self.instructions.append(IsAtInstruction(self.instruction_set,
                                                             step_name=step_name,
                                                             x=int(x),
                                                             y=int(y)))
                elif row.find('is between') >= 0:
                    step_name, arguments = row.strip().split('is between')
                    step_1, step_2 = arguments.split(' and ')
                    self.instructions.append(IsBetweenInstruction(self.instruction_set,
                                                                  step_name=step_name,
                                                                  step_1=step_1.strip(),
                                                                  step_2=step_2.strip()))
                elif row.find('is') >= 0:
                    step_name, arguments = row.strip().split('is')
                    deltas, other_step = arguments.split(' from ')
                    deltas = [int(n) for n in deltas.split(',')]
                    self.instructions.append(IsRelativeInstruction(self.instruction_set,
                                                                   step_name=step_name,
                                                                   dx=int(deltas[0]),
                                                                   dy=int(deltas[1]),
                                                                   other_step=other_step))
                else:
                    raise ValueError('Invalid instruction format')
        pass

    def solve_1(self):
        shovel = self.instruction_set.find_step('SHOVEL')
        x,y = shovel.get_position()
        return x,y

    def solve_2(self):
        ans = self.instruction_set.find_step('X')
        x,y = ans.get_position()
        return x,y


if __name__ == '__main__':
    sol_test_1 = Solution("test-1.txt")
    ans_test_1 = sol_test_1.solve_1()
    print("Test 1 answer:", ans_test_1)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
