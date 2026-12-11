# Shopping cart program

foods = []       # Stores food names
prices = []      # Stores food prices
quantities = []  # Stores food quantities

print("--- WELCOME TO THE STORE ---")
print("Commands: Type 'done' to checkout, or 'remove' to delete an item.\n")

while True:
    food = input("Enter food item: ").strip()  # Get item name and remove extra spaces

    if not food:  # Check if input is empty
        print("Item name cannot be empty. Please try again.")
        continue

    if food.lower() == 'done':  # Stop adding items and checkout
        break

    elif food.lower() == 'remove':  # Remove an item from the cart
        if not foods:  # Check if cart is empty
            print("Your cart is already empty!")
            continue

        item_to_remove = input("Enter item name to remove: ").strip()

        if item_to_remove in foods:  # Check if item exists in cart
            index = foods.index(item_to_remove)  # Find the item's position

            foods.pop(index)       # Remove food name
            prices.pop(index)      # Remove its price
            quantities.pop(index)  # Remove its quantity

            print(f"Removed '{item_to_remove}' from your cart.\n")
        else:
            print(f"'{item_to_remove}' was not found in your cart.\n")

        continue

    try:
        # Get price and quantity
        price = float(input(f"Enter price for {food}: $"))
        qty = int(input(f"Enter quantity for {food}: "))

        if price < 0 or qty <= 0:  # Check for invalid values
            print("Price must be 0 or more, and quantity must be at least 1.\n")
            continue

        foods.append(food)          # Add food name to list
        prices.append(price)        # Add price to list
        quantities.append(qty)      # Add quantity to list

        print(f"Added {qty}x {food} to cart.\n")

    except ValueError:  # Handle invalid number inputs
        print("Invalid input! Enter numbers for price and quantity.\n")


# Print receipt

print("\n" + "=" * 35)
print("        YOUR SHOPPING CART")
print("=" * 35)

if not foods:  # Check if cart is empty
    print("Your cart is empty.")

else:
    total = 0  # Store the final bill amount

    # Get items, prices and quantities together
    for food, price, qty in zip(foods, prices, quantities):

        item_total = price * qty  # Calculate item cost
        total += item_total       # Add item cost to final total

        print(f"{qty}x {food:<15} ${item_total:>8.2f}")

    print("-" * 35)
    print(f"{'TOTAL:':<18} ${total:>8.2f}")  # Print final bill

print("=" * 35)