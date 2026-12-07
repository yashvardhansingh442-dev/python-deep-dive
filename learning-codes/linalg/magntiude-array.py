import numpy as np  # Import NumPy library

a = np.array([1, 2])  # First vector
b = np.array([3, 4])  # Second vector

# Way 1: Step-by-step NumPy
sq_a = np.square(a)  # Square each element
magnitude_a = np.sqrt(np.sum(sq_a))  # Sum squares and take square root
print(magnitude_a)  # Display result

# Way 2: Built-in NumPy shortcut
magnitude_b = np.linalg.norm(b)  # Calculate magnitude directly
print(magnitude_b)  # Display result

# Way 3: Manual loop
total = 0  # Start total at zero
for i in range(len(b)):  # Loop through each index
    total += b[i] ** 2  # Square each element and add to total

magnitude_b_loop = total ** 0.5  # Take square root
print(magnitude_b_loop)  # Display result
