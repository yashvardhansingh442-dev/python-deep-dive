# COLLECTIONS
# Collections store multiple values in a single variable.

# List  = [] Ordered, changeable, duplicates allowed.
# Tuple = () Ordered, unchangeable, duplicates allowed.
# Set   = {} Unordered, changeable, no duplicates allowed.


# LIST
fruits = ["apple", "banana", "cherry"]
print(fruits)

# TUPLE
vegetables = ("carrot", "broccoli", "spinach")
print(vegetables)

# SET
grocery_set = {"milk", "eggs", "bread"}
print(grocery_set)


# BUILT-IN FUNCTIONS
#print(dir(fruits))       # Shows available list methods
#print(help(fruits))    # Shows list documentation

print(len(fruits))       # Returns the number of elements
print("apple" in fruits) # Checks if an element exists


# LIST METHODS
fruits[0] = "kiwi"        # Changes an element
fruits.append("orange")   # Adds an element at the end
fruits.remove("banana")   # Removes an element by value
fruits.insert(1, "grape") # Inserts an element at a specific index

fruits.sort()             # Sorts the list
fruits.reverse()        # Reverses the list
fruits.pop()             # Removes the last element
# fruits.clear()         # Removes all elements

print(fruits.index("kiwi")) # Returns the index of an element
print(fruits.count("kiwi")) # Counts occurrences of an element


# TUPLE METHODS
print(vegetables.index("broccoli")) # Returns the index of an element
print(vegetables.count("carrot"))   # Counts occurrences of an element

# Tuples cannot be modified after creation.
# vegetables[0] = "potato"  # TypeError
# vegetables.append("onion") # AttributeError


# SET METHODS
grocery_set.add("butter")       # Adds an element
grocery_set.update(["rice", "flour"]) # Adds multiple elements
grocery_set.remove("eggs")      # Removes an element (error if not found)
grocery_set.discard("milk")     # Removes an element (no error if not found)
grocery_set.pop()               # Removes a random element
# grocery_set.clear()           # Removes all elements

# SET OPERATIONS
set_a = {1, 2, 3, 4}
set_b = {3, 4, 5, 6}

print(set_a.union(set_b))        # Combines both sets
print(set_a.intersection(set_b)) # Returns common elements
print(set_a.difference(set_b))   # Elements in set_a but not set_b
print(set_a.symmetric_difference(set_b)) # Elements not common to both

print(3 in set_a)                # Checks if an element exists
print(len(set_a))                # Returns the number of elements


# LOOPS
for fruit in fruits:
    print(fruit)

for vegetable in vegetables:
    print(vegetable)

for item in grocery_set:
    print(item)
