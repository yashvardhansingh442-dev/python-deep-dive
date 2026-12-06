# nested - loops = A loop within another loop (outer , inner)
#       outer loop :
#           inner loop:
#               block of inner code loop
#       block of outer code loop

for _ in range(3):
    for y in range (1,11):
        print(y, end = " ")
    print()
        #print(y)
