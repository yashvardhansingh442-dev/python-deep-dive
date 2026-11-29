
import time

# Take the countdown time from the user (in seconds)
my_time = int(input("Enter the time in seconds: "))

# Start countdown from my_time - 1 down to 0
for x in reversed(range(0, my_time)):

    # Convert seconds into minutes and seconds
    minutes = x // 60
    seconds = x % 60

    # Display countdown in HH:MM:SS format
    print(f"00:{minutes:02}:{seconds:02}")

    # Pause the program for 1 second
    time.sleep(1)

# Display this message when countdown finishes
print("TIME UP!")
