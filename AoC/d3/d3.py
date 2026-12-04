with open("/home/nanami/rubbish/AoC/d3/d3input.txt","r") as f:
    map = f.read().splitlines()

lenmap = len(map[0])
hightmap = len(map)

row1 = 0
column1 = 0
row2 = 0
column2 = 0
row3 = 0
column3 = 0
row4 = 0
column4 = 0
count = 0

# Part One
for i in range(hightmap):
    for j in range(lenmap):
        if map[i][j] == '#':
            row1 = i
            column1 = j
            for k in range(column1 + 1, lenmap):
                if map[row1][k] == '#':
                    row2 = row1
                    column2 = k
                    for l in range(row1 + 1, hightmap):
                        if map[l][column1] == '#':
                            row3 = l
                            column3 = column1
                            for m in range(column1 + 1, lenmap):
                                 for n in range(row1 + 1, hightmap):
                                     if map[n][m] == '#':
                                        row4 = n
                                        column4 = m
                                        if (column2 - column1) == (column4 - column3) == (row3 - row1) == (row4 - row2):
                                            count += 1

# Part Two
for i in range(hightmap):
    for j in range(lenmap):
        if map[i][j] == '#':
            row1 = i
            column1 = j
            for k in range(column1 + 1, lenmap):
                for l in range(row1, hightmap):
                    if map[l][k] == '#':
                        row2 = l
                        column2 = k
                        row3 = column2 - column1 + row1
                        column3 = column1 - row2 + row1
                        row4 = row3 + row2- row1
                        column4 = column3 + column2 - column1
                        if 0 <= row3 < hightmap and 0 <= column3 < lenmap and 0 <= row4 < hightmap and 0 <= column4 < lenmap and map[row3][column3] == '#' and map[row4][column4] == '#':
                            if (pow(abs(row1 - row2), 2) + pow(abs(column1 - column2), 2)) == (pow(abs(row2 - row4), 2) + pow(abs(column2 - column4), 2)) == (pow(abs(row3 - row4), 2) + pow(abs(column3 - column4), 2)) == (pow(abs(row3 - row1), 2) + pow(abs(column3 - column1), 2)):
                                if (pow(abs(row1 - row4), 2) + pow(abs(column1 - column4), 2)) == (pow(abs(row2 - row3), 2) + pow(abs(column2 - column3), 2)):
                                    count += 1

print(count)