v = [1, 2, 3, 4, 5]  # Create a vector
print(v)  # Display the vector
print(len(v))  # Display the length of the vector
print(sum(v))  # Calculate the sum of the vector


# Another way to calculate the sum of a vector
result = 0  # Start sum at zero
for i in range(len(v)):  # Loop through each index
    result += v[i]  # Add each element to the result
print(result)  # Display the final sum

average = sum(v) / len(v)  # Calculate the average of the vector
print(average)  # Display the average

largest = max(v)  # Find the largest element using built-in function
print(largest)  # Display the largest element

smallest = min(v)  # Find the smallest element using built-in function
print(smallest)  # Display the smallest element

# Another way of finding the largest and smallest elements
largest = v[0]  # Initialize largest to the first element
for i in range(len(v)):  # Loop through each index
    if largest < v[i]:  # Compare each element to the current largest
        largest = v[i]  # Update largest if a larger element is found
print(largest)  # Display the largest element

smallest = v[0]  # Initialize smallest to the first element
for i in range(len(v)):  # Loop through each index
    if smallest > v[i]:  # Compare each element to the current smallest
        smallest = v[i]  # Update smallest if a smaller element is found
print(smallest)  # Display the smallest element
