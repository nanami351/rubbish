pattern = [['r', 0], ['o', 1], ['y', 2], ['g', 3], ['b', 4], ['v', 5]]

with open("/home/nanami/rubbish/AoC/d2/d2input.txt", "r") as f:
    path = f.read().strip()

lenpath = len(path)

# Part One
# distance = 0
# previous = 0
# for i in range(6):
#     if path[0] == pattern[i][0]:
#         if pattern[i][1] == 0:
#             distance += 6
#         else:
#             distance += pattern[i][1]
# for j in range(1, lenpath):
#     for i in range(6):
#         if path[j - 1] == pattern[i][0]:
#             previous = i
#     for l in range(6):
#         if path[j] == pattern[l][0]:
#             if pattern[l][1] > pattern[previous][1]:
#                 distance = distance + pattern[l][1] - pattern[previous][1]
#             elif pattern[l][1] <= pattern[previous][1]:
#                 distance = distance + 6 - pattern[previous][1] + pattern[l][1]


# Part Two
remaining = [0] * 6
for color in path:
    for i in range(6):
        if color == pattern[i][0]:
            remaining[i] += 1

distance = 0
previous = 0
for j in range(lenpath):
    furthest = 0
    next_color = previous
    for i in range(6):
        if remaining[i] > 0:
            if pattern[i][1] > pattern[previous][1]:
                step = pattern[i][1] - pattern[previous][1]
            elif pattern[i][1] <= pattern[previous][1]:
                step = 6 - pattern[previous][1] + pattern[i][1]
            if step > furthest:
                furthest = step
                next_color = i

    remaining[next_color] -= 1
    distance += furthest
    previous = next_color

print(distance)
