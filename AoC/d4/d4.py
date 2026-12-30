import itertools

color = ['r', 'o', 'y', 'g', 'b', 'v']
setcolor = set(color)

damcode = list(map(str, open('/home/nanami/rubbish/AoC/d4/d4input.txt', 'r').read().split()))

# Part One
count = 0

for i in range(len(damcode)):
    flag = 1
    slicec = damcode[i]
    if slicec.count('?') == len(damcode[i]):
        count += 1
        flag = 0
        continue
    for j in range(len(damcode[i]) - 1, - 1, -1):
        if flag == 0:
            break
        if damcode[i][j] != '?':
            endc = j
            break
    for k in range(len(damcode[i])):
        if flag == 0:
            break
        if damcode[i][k] != '?':
            startc = k
            break
    if flag == 1:
        slicec = damcode[i][startc: endc + 1]
    dup = set(slicec)
    inter = dup & setcolor
    if len(inter) == 1:
        count += 1
    else:
        tempc = ''.join(sorted(inter))
        for length in range(len(inter), len(slicec) + 1):
            arrangenum = itertools.product(tempc, repeat=length)
            for tryarrange in arrangenum:
                flag2 = 1
                for pos, c in enumerate(slicec):
                    if c != '?' and c != tryarrange[pos % length]:
                        flag2 = 0
                        break
                if flag2 == 1:
                    count += length
                    break
            if flag2 == 1:
                break


print(count)

# Part Two
barcode = ''.join(damcode)
for length in range(1, len(barcode) + 1):
    tryarrange = ['?'] * length
    flag2 = 1
    for pos, c in enumerate(barcode):
        if c == '?':
            continue
        j = pos % length
        if tryarrange[j] == '?':
            tryarrange[j] = c
        elif tryarrange[j] != c:
            flag2 = 0
            break
    if flag2 == 1:
        print(length)
        break
