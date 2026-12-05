from typing import Optional, Dict
from enum import IntEnum
from math import floor
from itertools import product

class ButtonType(IntEnum):
    NUM = 1
    MULT = 2
    DIV = 3
    REPLACE = 4
    OCT = 5
    BKSP = 6

class Button:
    def __init__(self, s: str):
        '''

        :param s: e.g. [9] or [*5] or [bksp] etc.
        '''
        self.argument_1: Optional[int] = None
        self.argument_2: Optional[int] = None
        if s[0] == '*':
            self.button_type = ButtonType.MULT
            self.argument_1 = int(s[1:])
        elif s[0] == '/':
            self.button_type = ButtonType.DIV
            self.argument_1 = int(s[1:])
        elif s.find('>') >= 0:
            self.button_type = ButtonType.REPLACE
            arg1, arg2 = s.split('>')
            self.argument_1 = int(arg1[:-1])
            self.argument_2 = int(arg2[:])
        elif s == 'oct':
            self.button_type = ButtonType.OCT
        elif s == 'bksp':
            self.button_type = ButtonType.BKSP
        else:
            self.button_type = ButtonType.NUM
            self.argument_1 = int(s)

    def apply_button(self, prior_number: int) -> int:
        '''

        :param prior_number: The number to apply the button to
        :return: The result of applying the button to the prior number. values over 4 digits are ignored
        '''
        if self.button_type == ButtonType.NUM:          # [N]
            assert self.argument_1 is not None
            if prior_number == 0:
                ret =  self.argument_1
            else:
                ret = int(str(prior_number) + str(self.argument_1))
        elif self.button_type == ButtonType.MULT:       # [*N]
            assert self.argument_1 is not None
            ret = prior_number * self.argument_1
        elif self.button_type == ButtonType.DIV:        # [/N]
            assert self.argument_1 is not None
            ret = floor(prior_number / self.argument_1)
        elif self.button_type == ButtonType.REPLACE:    # [N->M]
            assert self.argument_1 is not None
            assert self.argument_2 is not None
            ret = int(str(prior_number).replace(str(self.argument_1), str(self.argument_2)))
        elif self.button_type == ButtonType.OCT:        # [oct]
            ret = int(format(prior_number, 'o'))
        elif self.button_type == ButtonType.BKSP:       # [bksp]
            s = str(prior_number)[:-1]
            if s == '': ret = 0
            else: ret = int(str(prior_number)[:-1])
        else:
            raise ValueError(f"Invalid button type: {self.button_type}")

        # Part 2 - limit output to 4 digits - buttons resulting beyond 4 have no effect
        if len(str(ret)) > 4:
            return prior_number
        else:
            return ret

    def __str__(self):
        return f'{self.button_type.name} ({self.argument_1 if self.argument_1 is not None else ""},{self.argument_2 if self.argument_1 is not None else ""})'

'''
Level is used to track one node in the tree/path. Each Level calculates the answer by applying each button to the
prior node and checking if the answer is unique. If not, it forgets perusing that path. If unique, generate a
child Level for each answer that can be explored by solve_2().

  Step 1: Populate the 'answers' list for any unique answers by applying the button to the prior number.
  Step 2: Each iteration, if children are not populated, populate them.
  Step 3: Each iteration, if there are any children remaining, add them to the stack and iterate back to Step 1
          for the new child that is at the end of the stack.    
'''
class Level:
    outputs: dict[int] = {}
    max_depth: int = 0

    def __init__(self,
                 level_number: int,
                 buttons: list[Button],
                 prior_number: int):
        self.level_number = level_number
        self.buttons = buttons

        if level_number > Level.max_depth:
            Level.max_depth = level_number

        self.answers: list[Optional[int]] = [None]*len(self.buttons)
        self._apply_buttons(prior_number)       # Calculate the next number from each of the buttons
        self.children: list[Level] = []
        self.children_appended = False

    def _apply_buttons(self, start_number: int):
        for i, btn in enumerate(self.buttons):
            answer = btn.apply_button(start_number)
            if answer not in Level.outputs:
                self.answers[i] = answer
                Level.outputs[answer] = 1
                pass

    def generate_next_level(self):
        for i, a in enumerate(self.answers):
            if a is not None:
                self.children.append(Level(level_number=self.level_number+1,
                                           buttons=self.buttons,
                                           prior_number=a))
        self.children_appended = True

    @property
    def is_level_complete(self):
        return len(self.children) == 0

    def __str__(self):
        return f"Level: {self.level_number}, children: {len(self.children)}"

class Solution:
    def __init__(self, filename: str):
        self.expected_value = None
        self.buttons: list[Button] = []

        with open(filename, "r") as f:
            line = f.readline().strip()
            if line.find('|') >= 0:
                (expected_value, input_text) = line.split('|')
            else:
                input_text = line

            buttons = input_text.split(']')
            buttons = [b.strip()[1:].strip() for b in buttons if b.strip() != '']
            self.buttons = [Button(b) for b in buttons]

    def solve_1(self, num_pushes: int = 3):
        outputs = {}

        for i in range(num_pushes+1):
            combos = product(tuple(range(len(self.buttons))), repeat=i)

            for c in combos:
                n = 0
                for j in list(c):
                    btn = self.buttons[j]
                    n = btn.apply_button(n)
                if n not in outputs:
                    outputs[n] = 1
        ans = sum(list(outputs))
        if self.expected_value:
            assert ans == self.expected_value

        return ans


    def solve_2(self, max_levels: int = 999999):
        '''
        Doing exhaustive combinations for larger depths is too expensive. Instead we will implement a recursive pattern
        using iteration. Recursively we will calculate the result for each of the button presses and store the results
        as 'outputs'. If an output has already been detected we can ignore that path as a duplicate (it doesn't matter
        how you get to answer N, if another path got it, they will also explore beyond it).
        Next we'll check that answer with each of the buttons (child checks). Eventually the paths will reach a point
        where all child tests hit existing output numbers. At that point, the path is dead and we can unwind. Once all
        paths are unwound, we have our solution.

        To do this iteratively we create a 'stack' list that contains the chain of 'Levels'. We start with level_0 which
        has the results for all buttons and for any non-zero (non-repeating) answer, we allow children. Within the
        iteration loop we separate the answer creation from the children creation. That way, we can start iteration
        with the end of the stack, check if children need to be added and if so add them. Then, we simply add the first
        child in the current level to the stack and iterate. This will result with the very top-most chain being fully
        explored until there are no new numbers to be found. Then we go back to the N-1 level, and explore the next
        child and so on.
        :param max_levels:
        :return: sum of outputs
        '''
        Level.outputs.clear()
        Level.max_depth = 1

        level_0 = Level(level_number=0,
                        buttons=self.buttons,
                        prior_number=0)
        level_0.generate_next_level()

        level_stack: list[Level] = [level_0]

        should_quit = False
        while not should_quit:
            current_level = level_stack[-1]

            if not level_stack[-1].children_appended:
                level_stack[-1].generate_next_level()

            if current_level.is_level_complete:
                complete_level = level_stack.pop(-1)
                if level_stack:
                    current_level = level_stack[-1]
                    current_level.children.pop(0)
            else:

                if level_stack[-1].children:
                    level_stack.append(level_stack[-1].children[0])

            if level_0.is_level_complete:
                should_quit = True

        ans = sum(list(Level.outputs))

        if self.expected_value:
            assert ans == self.expected_value

        return ans



if __name__ == '__main__':
    # Perform basic button tests to confirm logic of each button type
    test_num = Button('9')
    assert test_num.apply_button(test_num.apply_button(0)) == 99
    test_mul = Button('*5')
    assert test_mul.apply_button(7) == 35
    test_div = Button('/9')
    assert test_div.apply_button(20) == 2
    test_replace = Button('3->5')
    assert test_replace.apply_button(303) == 505
    test_oct = Button('oct')
    assert test_oct.apply_button(123) == 173
    test_bksp = Button('bksp')
    assert test_bksp.apply_button(123) == 12
    assert test_bksp.apply_button(1) == 0

    sol_test = Solution("test-1.txt")
    ans_test = sol_test.solve_1()
    print("Test answer:", ans_test)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    sol_test_2 = Solution("test-2.txt")
    ans_test_2 = sol_test_2.solve_2()
    print("Test 2 answer:", ans_test_2)

    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
