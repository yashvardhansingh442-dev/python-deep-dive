# Shopping cart program

foods = []
price = []
total = 0

while True:
    food = input("Enter food item (or 'done' to finish): ")
    if food.lower() == 'done': # We use .lower() to make the input case-insensitive, if we wont use the lower function then the user might enter DONE or Done or something else way which will not break the loop. 
        break
print("The food item you entered is:", food)

    