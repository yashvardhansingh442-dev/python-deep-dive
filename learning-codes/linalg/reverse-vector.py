a = [1, 2, 3, 4, 5 ]  # Create a vector
print("original vector:", a)  # Display the original vector
print("reversed vector:", a[::-1])  # Display the reversed vector

#Creating a new vector by multiplying each element of the original vector by 2
b = [2 * x for x in a]  # Create a new vector by multiplying each element by 2
print("new vector:", b)  # Display the new vector