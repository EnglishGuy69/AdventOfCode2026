# 02 - Fulminating Farmland
#
# File format (robot instructions):
#
# This solution supports two formats - one with expected answers (for testing) and one without an expected answer
# (the supplied test file) for final validation.
#
# Either:
#
#       <instructions>|<expected result>
#       <instructions>|<expected result>
#       <instructions>|<expected result>
#
# Or:
#
#       <instructions>
#
# The solve functions will process each row, process the instructions through the roygbvroygbv...
# and result the last result. If an expected result is supplied, it will be 'asserted'.

from typing import Optional

class Solution:
    def __init__(self, filename: str):
        self.waypoints = 'roygbv'
        self.instructions: list[tuple[str,Optional[int]]] = []

        with open(filename, 'r') as f:
            for line in f:
                if line.find('|') >= 0:     # Format 1: <instructions>|<expected result>
                    program, target = line.strip().split('|')
                    self.instructions.append((program, int(target)))
                else:                       # Format 2: <instructions>
                    self.instructions.append((line.strip(), None))

    def _run_robot(self, instructions: str) -> int:
        '''

        :param instructions:
        :return: The distance the instructions reached along the sequence: roygbv roygbv ...
        '''
        n = 0
        s = self.waypoints
        for instruction in instructions:
            if len(s) < 2 * len(self.waypoints):  # Always keep at least two sets of 'roygbv' sequences
                s = s + self.waypoints

            #     r o y g b v r o y g b v
            #     ^           ^
            #     |           |
            # current pos     |
            #             next pos (for 'r')
            # Search:
            #       o y g b v r ...
            #                 ^
            #                 |
            #               p = 6 (5 plus 1 for the initial 'r')
            #
            # New 's':
            #                 r o y g b v ...
            #                 ^
            #                 |
            #              New pos

            p = s[1:].find(instruction) + 1  # Find the next match to instruction, excluding the current/first position
            n = n + p                        # Count the number of jumped positions
            s = s[p:]                        # Remove the sequence before the new current position p

        return n

    def solve_1(self) -> int:
        '''
        This first solution simply runs the robot per the instructions, counting the distance covered and returning
        the result of the last (or only) set of instructions.
        :return: distance covered
        '''
        for instructions, target in self.instructions:
            n = self._run_robot(instructions)

            if target:              # If target was supplied, assert the counte matches
                assert n == target

        return n

    @staticmethod
    def _rearrange(instructions: str) -> str:
        '''
        We know that the sequence starts with 'r', so we order the instructions so that all r's are first,
        then v's, then b's, etc. This maximizes the distance covered. 'r' is first, then each of the remaining
        letters in reverse from the original sequence (i.e. oygbv -> vbgyo).
        :param instructions:
        :return: sorted instructions
        '''
        order = 'rvbgyo'
        ret = sorted(instructions, key=lambda p: order.find(p))
        return ''.join(ret)

    def solve_2(self) -> int:
        '''
        The second part requires us to rearrange the instructions to maximize the distance. So we still run each
        set of instructions, just in the optimal order for maximum distance (see _rearrange()).
        :return: distance covered
        '''
        for instructions, target in self.instructions:
            rearranged_program = Solution._rearrange(instructions)
            n = self._run_robot(rearranged_program)

            if target:
                assert n == target

        return n


if __name__ == '__main__':
    sol_test = Solution("test.txt")
    ans_test = sol_test.solve_1()
    print("Test answer:  ", ans_test)


    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:     ", ans1)

    sol_test2 = Solution("test-2.txt")
    ans_test2 = sol_test2.solve_2()
    print("Test answer 2:", ans_test2)

    sol_data2 = Solution("data-1.txt")
    ans_data2 = sol_data2.solve_2()
    print("Answer 2:     ", ans_data2)
