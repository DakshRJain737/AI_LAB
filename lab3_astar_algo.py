
import heapq

n = int(input("Enter number of nodes: "))

graph = []

print("Enter adjacency matrix row by row (0 for no edge):")

for i in range(n):
    row = list(map(int, input().split()))
    graph.append(row)

h = list(map(int, input("Enter heuristic values: ").split()))

start = int(input("Enter start node: "))
goal = int(input("Enter goal node: "))


pq = [(h[start], 0, start, [start])]
visited = set()

while pq:
    f, g, node, path = heapq.heappop(pq)

    if node in visited:
        continue

    visited.add(node)

    print("Visiting:", node, "g =", g, "h =", h[node], "f =", f)

    if node == goal:
        print("\nBest path:", " -> ".join(map(str, path)))
        print("Total cost:", g)
        break

    for neighbor in range(n):
        cost = graph[node][neighbor]

        if cost > 0 and neighbor not in visited:
            new_g = g + cost
            new_f = new_g + h[neighbor]

            heapq.heappush(
                pq, (new_f, new_g, neighbor, path + [neighbor])
            )

else:
    print("No path found!")
