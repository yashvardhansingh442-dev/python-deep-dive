import numpy as np  # Import NumPy library

# Create two standard Python lists
v = [1, 2, 3, 4, 5]
u = [6, 7, 8, 9, 10]
print(u + v)  # Join the two lists together we cannot add two vectors like this we need numpy

# Create two NumPy arrays
a = np.array([1, 2, 3, 4, 5])
b = np.array([6, 7, 8, 9, 10])
print(a + b)  # Add matching elements together
print(np.ndim(a))  # Display the number of dimensions of the array

# Manual vector addition using a loop
A = [1, 2, 3, 4, 5]  # First vector
B = [6, 7, 8, 9, 10]  # Second vector

result = []  # Empty list to store the sum

# Loop through each position and add matching elements
for i in range(len(A)):
    result.append(A[i] + B[i])

print(result)  # Display the final sum [7, 9, 11, 13, 15]
