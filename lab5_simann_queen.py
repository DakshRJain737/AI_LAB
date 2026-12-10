import random
import math

def conflicts(board):
    count = 0

    for i in range(8):
        for j in range(i + 1, 8):


            if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
                count += 1

    return count


board = [random.randint(0, 7) for _ in range(8)]

T = 100
cooling = 0.99
iterations = 10000

best = board[:]

for i in range(iterations):

    if conflicts(board) == 0:
        break

    new_board = board[:]
    col = random.randint(0, 7)
    new_board[col] = random.randint(0, 7)

    delta = conflicts(new_board) - conflicts(board)

    if delta < 0 or random.random() < math.exp(-delta / T):
        board = new_board


    if conflicts(board) < conflicts(best):
        best = board[:]

    T *= cooling

print("Best Board:")

for row in range(8):
    for col in range(8):
        if best[col] == row:
            print("Q", end=" ")
        else:
            print("-", end=" ")
    print()

if conflicts(best) == 0:
    print("Solution found!")
else:
    print("No solution found!")
