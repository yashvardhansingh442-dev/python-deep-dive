fruits =          ["apple", "banana", "cherry", "coconut"]
vegetables = ["carrot", "broccoli", "spinach", "cabbage"]
meat =          ["chicken", "beef", "pork", "lamb"]

groceries = [fruits, vegetables, meat]
print(groceries)  # Accessing elements of groceries
print(groceries[0])  # Accessing the first list (fruits)
print(groceries[1][2])  # Accessing the 2d element (spinach) of the second list (vegetables)

cart =[ ["apple", "banana", "carrot", "chicken"],
            ["carrots", "broccoli", "spinach", "cabbage"],
            ["chicken", "beef", "pork", "lamb"]]

print(cart)  # Accessing elements of cart
for collection in cart:
    print (collection)  # Accessing each collection in cart, It will print each collection in a new line
for collection in cart:
    for item in collection:
        print(item)  # Accessing each item in each collection, It will print each item in a new line