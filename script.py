#!/usr/bin/env python3

import math


example_grid = [[5,3,0,0,7,0,0,0,0],
                [6,0,0,1,9,5,0,0,0],
                [0,9,8,0,0,0,0,6,0],
                [8,0,0,0,6,0,0,0,3],
                [4,0,0,8,0,3,0,0,1],
                [7,0,0,0,2,0,0,0,6],
                [0,6,0,0,0,0,2,8,0],
                [0,0,0,4,1,9,6,3,5],
                [0,0,0,0,8,0,0,7,9]]

grid_solved = [[5,3,4,6,7,8,9,1,2],
               [6,7,2,1,9,5,3,4,8],
               [1,9,8,3,4,2,5,6,7],
               [8,5,9,7,6,1,4,2,3],
               [4,2,6,8,5,3,7,9,1],
               [7,1,3,9,2,4,8,5,6],
               [9,6,1,5,3,7,2,8,4],
               [2,8,7,4,1,9,6,3,5],
               [3,4,5,2,8,6,1,7,9]]

def flatten_2d_list(l):
    return [c for sl in l for c in sl] #Dutifully stolen from stackoverflow, I think


class Sudoku:
    def __init__(self, grid):
        self.grid=grid
        self.subgrid_size = int(math.sqrt(len(grid)))
    
    def size(self):
        return len(self.grid)

    def rows(self):
        return self.grid
    def columns(self):
        return list(map(list, zip(*self.grid))) #transposes the grid
    def subgrids(self):
        subgrid_number = self.subgrid_size
        subgrids = [[list() for x in range(subgrid_number)] for y in range(subgrid_number)]
        sg_amount = self.size()*self.size() // self.subgrid_size
        for y,row in enumerate(self.grid):
            for x,cell in enumerate(row):
                subgrids[y//subgrid_number][x//subgrid_number].append(cell)
        return flatten_2d_list(subgrids)
                

        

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
        return True

    def is_solved(self):
        filled_out = 0 not in flatten_2d_list(self.grid)
        return filled_out and self.is_valid_so_far()

    #Taken from https://www.geeksforgeeks.org/dsa/sudoku-backtracking-7/
    def solve(self, y=0, x=0):
        # Base case
        if y==self.size()-1 and x==self.size():
            return True
    
        # If on last column, go to next row
        if x == self.size():
            y += 1
            x = 0
        
        # If occupied, move on
        if self.grid[y][x] != 0:
            return self.solve( y, x+1)
        for num in range(1,self.size()+1):
            if self.is_safe(y,x,num):
                self.grid[y][x] = num
                if self.solve(y,x+1):
                    return True
                self.grid[y][x] = 0
        return False

    def is_safe(self,y,x,num):
        for i in range(self.size()):
            if self.grid[y][i] == num:
                return False
        for i in range(self.size()):
            if self.grid[i][x] == num:
                return False
        size = int(math.sqrt(self.size()))
        startRow = y - (y % size)
        startCol = x - (x % size)
        for i in range(size):
            for j in range(size):
                if self.grid[i+ startRow][j+ startCol] == num:
                    return False
        return True



if __name__ == "__main__":
    s = Sudoku(example_grid)
    s2 = Sudoku(grid_solved)
    print(f"Subgrids: {s.subgrids()}")
    print(f"Is valid so far? {s.is_valid_so_far()}")
    print(f"Is solved? {s.is_solved()}")
    print(f"Subgrids: {s2.subgrids()}")
    print(f"Is valid so far? {s2.is_valid_so_far()}")
    print(f"Is solved? {s2.is_solved()}")
    s.solve()
    print(f"Subgrids: {s.subgrids()}")
    print(f"Is valid so far? {s.is_valid_so_far()}")
    print(f"Is solved? {s.is_solved()}")
    
