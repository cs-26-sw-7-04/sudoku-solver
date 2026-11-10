import random,math
from copy import deepcopy
from script import *


def flatten_2d_list(l):
    return [c for sl in l for c in sl] #Dutifully stolen from stackoverflow, I think

class Sudoku_gen:
    def __init__(self,size):
        self.seed = random.seed(a=None, version=2)
        self.size = size
        self.grid = []
        self.subgrid_size = int(math.sqrt(size))
        self.generate()
    def rows(self):
        return self.grid
    def columns(self):
        return list(map(list, zip(*self.grid))) #transposes the grid
    def subgrids(self):
        subgrid_number = self.subgrid_size
        subgrids = [[list() for x in range(subgrid_number)] for y in range(subgrid_number)]
        sg_amount = self.size*self.size // self.subgrid_size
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

    def generate(self):
        self.grid = []
        for i in range(self.size):
            array2 = []
            for j in range(self.size):
                array2.append(0)
            self.grid.append(array2)
        self.solved()
    def solved(self):
        for i in range(self.size):
            numbers = []
            for n in range(1, self.size+1):
                numbers.append(n)
            j = 0
            while (j < self.size):
                attempts = 0
                while(j < self.size and self.grid[i][j] == 0 ):
                    
                    attempts +=1
                    number = random.randint(0,len(numbers)-1)
                    self.grid[i][j] = numbers[number]
                    if self.is_valid_so_far():
                        del numbers[number]
                        attempts = 0
                    else:
                        self.grid[i][j] = 0
                        j-=1
                    if attempts == 10:
                        attempts = 0
                        numbers = []
                        for n in range(1, self.size+1):
                            numbers.append(n)
                        array2 = []
                        for g in range(self.size):
                            array2.append(0)
                        self.grid[i] = array2
                        j = 0
                        continue
                    j+=1

    def unSolved(self):
        for i in range(self.size):
            for j in range(self.size):
                number = random.randint(0,self.size-1)
                if self.grid[i][number] != 0:
                    temp = self.grid[i][number]
                    self.grid[i][number] = 0
                    sudo  = Sudoku(deepcopy(self.grid))
                    sudo.solve()
                    if not sudo.is_solved():
                        self.grid[i][number] = temp
    def solve(self):
        sudo  = Sudoku(deepcopy(self.grid))
        sudo.solve()      
        return sudo         

if __name__ == "__main__":
    s = Sudoku_gen(9)

    print(f"Grid: {s.grid}")
    print(f"Is valid so far? {s.is_valid_so_far()}")

    s.unSolved()

    print(f"Grid: {s.grid}")
    print(f"Is valid so far? {s.is_valid_so_far()}")

    temp = s.solve()
    print(temp.is_solved())