# Number pad (2D tuple)

num_pad = ((1, 2, 3),
           (4, 5, 6),
           (7, 8, 9),
           ("*", 0, "#"))  # Each inner tuple represents one row

print(num_pad)  # Print the complete tuple

# Access each row
for row in num_pad:

    # Access each item in the current row
    for item in row:
        print(item, end=" ")  # Print items in the same line with a space

    print()  # Move to the next line after each row