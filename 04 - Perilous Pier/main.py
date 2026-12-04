from typing import Optional

class Solution:
    def __init__(self, filename: str):
        self.barcodes: list[tuple[str, Optional[int]]] = []
        self.part_2_expected_answer = None

        with open(filename, "r") as f:
            for line in f.readlines():
                # In part 2, add the expected total to the top of the test file
                try:
                    self.part_2_expected_answer = int(line)
                    continue
                except ValueError:
                    pass

                # Expected format is either:
                #
                #    <barcode>|<expected value>
                #    ...
                # or
                #
                #   <barcode>
                #   ...

                line = line.strip()
                if line.find('|') >= 0:
                    barcode, expected_answer = line.split('|')
                    self.barcodes.append((barcode, int(expected_answer)))
                else:
                    self.barcodes.append((line, None))


    @staticmethod
    def analyze_barcode(barcode: str, chunk_size: int) -> Optional[str]:
        '''
        We call analyze_barcode with successively longer chunk sizes. Based on the chunk size, we split the
        barcode down into chunks of that size (with the last chunk often being a partial chunk). We then go
        through each position (1...chunk_size-1) and check all the chunks to see if that column has only
        one color (or ?, or missing in the last chunk). If there are 2 or more colors in a column, we quit.
        :param barcode: ?rov??r??v etc.
        :param chunk_size: 1, 2, 3, ...
        :return: the string that can be replicated and match the barcode, or None
        '''
        chunks: list[str] = []
        while barcode:
            chunks.append(barcode[:chunk_size])
            barcode = barcode[chunk_size:]

        answer = ''
        for i in range(chunk_size):
            established_color = '?'
            for c in chunks:
                if i < len(c):                          # handle the partial last chunk - if column is missing, ignore
                    if c[i] != '?':                     # only check colors that are real colors (not '?')
                        if established_color == '?':    # If we have not established a color for the column...
                            established_color = c[i]    # ... set the color to check for.
                        elif c[i] != established_color: # If we find a color, validate that it matches the established color, if not...
                            return None                 # ... quit
            answer += established_color
        return answer

    def solve_1(self):
        total = 0
        for (barcode, expected_answer) in self.barcodes:
            n = 1                                               # Start with a chunk size of 1
            while True:
                sol = Solution.analyze_barcode(barcode, n)      # Check if chunks of size n have common colors in each column
                if not sol:                                     # If no solution for chunk size of 'n'...
                    n += 1                                      # ...try longer
                else:                                           # If we found a solution...
                    total += len(sol)                           # ...add to the total

                    if expected_answer:                         # Confirm the expected answer if supplied (in the test file)
                        assert len(sol) == expected_answer
                    break

        return total

    def solve_2(self):
        full_barcode = ''.join([b[0] for b in self.barcodes])   # Concatenate all barcodes into one long one

        total = 0
        n = 1
        while True:
            sol = Solution.analyze_barcode(full_barcode, n)
            if not sol:                                             # If no solution found for chunk 'n'...
                n += 1                                              # ...try a longer chunk
            else:                                                   # If we find a solution...
                total += len(sol)                                   # ...track the total

                if self.part_2_expected_answer is not None:         # Validate an expected answer for the test (2) file
                    assert len(sol) == self.part_2_expected_answer
                return total


if __name__ == '__main__':
    sol_test = Solution("test-1.txt")
    ans_test = sol_test.solve_1()
    print("Test answer:", ans_test)

    sol_test_2 = Solution("test-2.txt")
    ans_test_2 = sol_test_2.solve_2()
    print("Test answer 2:", ans_test_2)

    sol = Solution("data-1.txt")
    ans1 = sol.solve_1()
    print("Answer 1:", ans1)

    ans2 = sol.solve_2()
    print("Answer 2:", ans2)
