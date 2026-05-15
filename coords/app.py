import csv
import random

ignore_blank = True
show_options = False

with open("coords/colors.csv", newline="") as f:
    reader = list(csv.reader(f))

# headers
x_headers = reader[0][1:]
rows = reader[1:]

# collect all valid coordinates
coords = []
for y_i, row in enumerate(rows):
    for x_i, value in enumerate(row[1:]):
        if ignore_blank and value.strip() == "":
            continue
        coords.append((x_i, y_i))

while True:
    x_i, y_i = random.choice(coords)

    x_label = x_headers[x_i]
    y_label = rows[y_i][0]
    correct = rows[y_i][x_i + 1]

    # possible options from same column
    if show_options:
        options = []
        for row in rows:
            v = row[x_i + 1]
            if ignore_blank and v.strip() == "":
                continue
            if v in options:
                continue
            options.append(v)

    print(f"\nWhat is at ({y_label}, {x_label})?")
    if show_options: print("Options:", ", ".join(options))

    ans = input("> ").strip()

    if ans == correct:
        print("Correct!")
    else:
        print("Wrong. Correct answer:", correct)