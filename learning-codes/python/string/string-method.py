name = input("Enter your heavenly name: ")

# String length
length = len(name)

# Find character
first_o = name.find("o")      # First occurrence
last_o = name.rfind("o")      # Last occurrence

# Change case
capitalized = name.capitalize()
uppercase = name.upper()
lowercase = uppercase.lower()

# Check characters
is_digit = name.isdigit()     # Checks for digits
is_alpha = name.isalpha()     # Checks for alphabets

# Output
print("\nLength:", length)
print("First o:", first_o)
print("Last o:", last_o)
print("Capitalized:", capitalized)
print("Uppercase:", uppercase)
print("Lowercase:", lowercase)
print("Is digit:", is_digit)
print("Is alphabetic:", is_alpha)