color = ['r', 'o', 'y', 'g', 'b', 'v']
setcolor = set(color)

damcode = list(map(str, open('/home/nanami/rubbish/AoC/d4/d4input.txt', 'r').read().split()))

# lenmax = 0
# for i in range(len(damcode)):
#     if len(damcode[i]) > lenmax:
#         lenmax = len(damcode[i])

# trycode = [0] * lenmax * 2
# count = 0
# for j in damcode:
#     for k in range(len(j)):
#         trycode[k] = j[k]
#     if (trycode.count('?') + trycode.count(0)) == lenmax * 2:
#         count += 1

count = 0

for i in range(len(damcode)):
    flag = 1
    slicec = damcode[i]
    if slicec.count('?') == len(damcode[i]):
        count += 1
        flag = 0
        print(slicec)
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
    elif len(inter) != 1:
        tempc = ''.join(inter)
        if tempc in damcode[i]:
            count += len(tempc)
    print(inter)
    # print(slicec)


print(count)
