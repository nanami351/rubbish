countall = 0

with open('/Users/nanami/rubbish/AoC/d1/d1input.txt', 'r') as f:
    for i in f.readlines():
        countall += 1

array = [[0 for j in range(3)] for k in range(countall)]
m = 0

numbers = list(map(int, open('/Users/nanami/rubbish/AoC/d1/d1input.txt', 'r').read().split()))

with open('/Users/nanami/rubbish/AoC/d1/d1input.txt', 'r') as f:
    for l in f.readlines():
        if m <= countall:
            l = l.strip('\n')
            array[m][0] = l
            m += 1

for n in range(countall):
    for o in range(countall):
        if array[n][0] == array[o][0]:
            if array[n][2] == 0:
                if array[n][0] == 0:
                    array[o][0], array[o][1], array[o][2] = 0, 0, 0
                else:
                    array[n][2] = 1
                    array[n][1] += 1
            elif array[n][2] == 1:
                array[n][1] += 1
                array[o][0], array[o][1], array[o][2] = 0, 0, 0

# three most common IDs
num = [[0, 0] ,[0 , 0] ,[0 ,0]]

for q in range(3):
    for p in range(countall):
        if array[p][1] > num[q][1]:
            if array[p][1] != 0:
                num[q][0] = array[p][0]
                num[q][1] = array[p][1]
    for r in range(countall):
        if num[q][0] == array[r][0]:
            array[r][0] = 0
            array[r][1] = 0

result = int(num[0][0]) * int(num[1][0]) * int(num[2][0])

# three least common IDs
num = [[0, 100000] ,[0 , 100000] ,[0 ,100000]]

for q in range(3):
    for p in range(countall):
        if array[p][1] < num[q][1]:
            if array[p][1] != 0:
                num[q][0] = array[p][0]
                num[q][1] = array[p][1]
    for r in range(countall):
        if num[q][0] == array[r][0]:
            array[r][0] = 0
            array[r][1] = 0

result = int(num[0][0]) * int(num[1][0]) * int(num[2][0])

print(array)
print(num)
print(result)
sorted()
