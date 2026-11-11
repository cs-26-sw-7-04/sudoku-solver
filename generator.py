#!/usr/bin/env python3

import math
import random
from copy import deepcopy

from script import Sudoku


def flatten_2d_list(values):
    return [cell for sublist in values for cell in sublist]


class Sudoku_gen:
    def __init__(self, size):
        self.size = size
        self.subgrid_size = int(math.sqrt(size))
        self.grid = []

        if self.subgrid_size ** 2 != self.size:
            raise ValueError(
                "Sudoku size must be a perfect square "
                "(4, 9, 16, 25, etc.)"
            )

        self.generate()

    def rows(self):
        return self.grid

    def columns(self):
        return list(map(list, zip(*self.grid)))

    def subgrids(self):
        b = self.subgrid_size

        subgrids = [
            [list() for _ in range(b)]
            for _ in range(b)
        ]

        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                subgrids[y // b][x // b].append(cell)

        return flatten_2d_list(subgrids)

    def is_valid_so_far(self):
        # Check rows
        for row in self.rows():
            seen = set()

            for cell in row:
                if cell == 0:
                    continue

                if cell < 1 or cell > self.size:
                    return False

                if cell in seen:
                    return False

                seen.add(cell)

        # Check columns
        for column in self.columns():
            seen = set()

            for cell in column:
                if cell == 0:
                    continue

                if cell in seen:
                    return False

                seen.add(cell)

        # Check subgrids
        for subgrid in self.subgrids():
            seen = set()

            for cell in subgrid:
                if cell == 0:
                    continue

                if cell in seen:
                    return False

                seen.add(cell)

        return True

    def generate(self):
        """
        Generate a complete valid Sudoku directly.

        This avoids recursive guessing while constructing the board,
        which makes it practical for:

        4x4
        9x9
        16x16
        25x25
        """

        n = self.size
        b = self.subgrid_size

        def shuffled(values):
            values = list(values)
            random.shuffle(values)
            return values

        # Shuffle row bands and rows inside each band.
        rows = [
            band * b + row
            for band in shuffled(range(b))
            for row in shuffled(range(b))
        ]

        # Shuffle column stacks and columns inside each stack.
        columns = [
            stack * b + column
            for stack in shuffled(range(b))
            for column in shuffled(range(b))
        ]

        # Randomize the symbols.
        numbers = shuffled(range(1, n + 1))

        # Create valid completed grid.
        self.grid = [
            [
                numbers[
                    (
                        b * (row % b)
                        + row // b
                        + column
                    ) % n
                ]
                for column in columns
            ]
            for row in rows
        ]

        # Remove clues while keeping each removed value forced.
        self.unSolved()

    def unSolved(self):
        """
        Remove clues while preserving a guaranteed unique solution.

        A number is removed only when, at the time of removal,
        it is the only possible value for that cell.

        This is intentionally conservative, but it is much faster
        than repeatedly solving/counting solutions on 16x16 and 25x25.
        """

        n = self.size
        b = self.subgrid_size

        numbers = set(range(1, n + 1))

        cells = [
            (row, column)
            for row in range(n)
            for column in range(n)
        ]

        random.shuffle(cells)

        for row, column in cells:
            original = self.grid[row][column]

            # Temporarily remove clue.
            self.grid[row][column] = 0

            used = set()

            # Numbers used in row.
            used.update(
                value
                for value in self.grid[row]
                if value != 0
            )

            # Numbers used in column.
            used.update(
                self.grid[y][column]
                for y in range(n)
                if self.grid[y][column] != 0
            )

            # Numbers used in subgrid.
            box_start_y = (row // b) * b
            box_start_x = (column // b) * b

            for y in range(box_start_y, box_start_y + b):
                for x in range(box_start_x, box_start_x + b):
                    value = self.grid[y][x]

                    if value != 0:
                        used.add(value)

            candidates = numbers - used

            # Only keep the clue removed when its original value
            # is the only possible value for this position.
            if candidates != {original}:
                self.grid[row][column] = original

    def solve(self):
        """
        Return a separate Sudoku object containing a solved copy.

        The generated puzzle itself is not modified.
        """

        sudo = Sudoku(deepcopy(self.grid))
        sudo.solve()

        return sudo

    def print_grid(self):
        """
        Print the grid in a reasonably readable format.
        """

        width = len(str(self.size))

        for row in self.grid:
            print(
                " ".join(
                    ".".rjust(width)
                    if value == 0
                    else str(value).rjust(width)
                    for value in row
                )
            )


if __name__ == "__main__":
    # Change this to:
    #
    # 4
    # 9
    # 16
    # 25
    #
    size = 25

    s = Sudoku_gen(size)

    print(f"\nGenerated {size}x{size} Sudoku:\n")
    s.print_grid()

    print()
    print(f"Valid so far: {s.is_valid_so_far()}")

    print("\nSolving...\n")

    solved = s.solve()

    print(f"Solved: {solved.is_solved()}")

    if solved.is_solved():
        print("\nSolved grid:\n")

        width = len(str(size))

        for row in solved.grid:
            print(
                " ".join(
                    str(value).rjust(width)
                    for value in row
                )
            )