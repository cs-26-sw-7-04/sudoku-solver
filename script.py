#!/usr/bin/env python3

example_grid = [[5,3,0,0,7,0,0,0,0],
                [6,0,0,1,9,5,0,0,0],
                [0,9,8,0,0,0,0,6,0],
                [8,0,0,0,6,0,0,0,3],
                [4,0,0,8,0,3,0,0,1],
                [7,0,0,0,2,0,0,0,6],
                [0,6,0,0,0,0,2,8,0],
                [0,0,0,4,1,9,6,3,5],
                [0,0,0,0,8,0,0,7,9]]

class Sudoku:
    def __init__(self, grid, subgrid_size):
        self.grid=grid
        self.subgrid_size = subgrid_size
    
    def size(self):
        return len(self.grid())

    def rows(self):
        return self.grid
    def columns(self):
        return list(map(list, zip(*self.grid))) #transposes the grid
    def subgrids(self):
        subgrids = list()
        sg_amount = len(self.grid)*len(self.grid[0]) // self.subgrid_size
        for y,row in enumerate(self.grid):
            for x,col in enumerate(row):
                ... #TODO: Split stuff into subgrids
                

        

    def is_valid_so_far(self):
        for row in self.rows():
            prev_cells = set()
            for cell in row:
                if cell == 0:
                    continue
                elif cell in prev_cells:
                    return False
                else:
                    prev_cells.add(cell)
        for column in self.columns():
            prev_cells = set()
            for cell in column:
                if cell == 0:
                    continue
                elif cell in prev_cells:
                    return False
                else:
                    prev_cells.add(cell)
        for subgrid in self.subgrids():
            prev_cells = set()
            for cell in subgrid:
                if cell == 0:
                    continue
                elif cell in prev_cells:
                    return False
                else:
                    prev_cells.add(cell)

    def is_solved(self):
        filled_out = 0 in [c for sl in self.grid for c in sl] #list flattener
        return filled_out and is_valid_so_far

if __name__ == "__main__":
    s = Sudoku(example_grid)
    print(f"Is valid so far? {s.is_valid_so_far()}")
    print(f"Is solved? {s.is_solved()}")
