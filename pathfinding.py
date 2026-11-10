import heapq


class AStarPathfinder:
    def __init__(self, environment):
        self.environment = environment

    def heuristic(self, position, goal):
        # Manhattan distance for 4-direction movement
        return (abs(position[0] - goal[0])
                + abs(position[1] - goal[1]))

    def get_neighbours(self, position):
        x, y = position
        neighbours = []

        # Up, down, left, right
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]

        for dx, dy in directions:
            new_x = x + dx
            new_y = y + dy

            if self.environment.is_valid_position(new_x, new_y):
                neighbours.append((new_x, new_y))

        return neighbours

    def find_path(self, start, goal):
        # Reject invalid starting or destination cells
        if not self.environment.is_valid_position(*start):
            return []

        if not self.environment.is_valid_position(*goal):
            return []

        # Priority queue: (estimated total cost, position)
        open_set = [(self.heuristic(start, goal), start)]
        came_from = {}
        g_score = {start: 0}
        closed_set = set()

        while open_set:
            _, current = heapq.heappop(open_set)

            if current in closed_set:
                continue

            if current == goal:
                path = [current]

                while current in came_from:
                    current = came_from[current]
                    path.append(current)

                path.reverse()
                return path

            closed_set.add(current)

            for neighbour in self.get_neighbours(current):
                if neighbour in closed_set:
                    continue

                tentative_g = g_score[current] + 1

                if tentative_g < g_score.get(
                        neighbour, float("inf")):
                    came_from[neighbour] = current
                    g_score[neighbour] = tentative_g

                    f_score = (
                        tentative_g
                        + self.heuristic(neighbour, goal)
                    )

                    heapq.heappush(
                        open_set, (f_score, neighbour)
                    )

        # No accessible path
        return []


if __name__ == "__main__":
    from environment import Environment

    environment = Environment()
    pathfinder = AStarPathfinder(environment)

    start = (4, 5)
    goal = (6, 5)

    path = pathfinder.find_path(start, goal)

    print("=== A* PATHFINDING TEST ===")
    print("Start:", start)
    print("Goal:", goal)
    print("Path found:", bool(path))
    print("Path length:", max(0, len(path) - 1))
    print("Path:", path)

    print("\n--- PATH VALIDATION ---")

    # Check that every cell is accessible
    valid_cells = all(
        environment.is_valid_position(x, y)
        for x, y in path
    )

    # Check that each step moves exactly one cell
    valid_steps = all(
        abs(path[i][0] - path[i - 1][0])
        + abs(path[i][1] - path[i - 1][1]) == 1
        for i in range(1, len(path))
    )

    # Check the start and destination
    correct_endpoints = (
        bool(path)
        and path[0] == start
        and path[-1] == goal
    )

    print("All cells accessible:", valid_cells)
    print("All moves are valid:", valid_steps)
    print("Correct start and goal:", correct_endpoints)

    if valid_cells and valid_steps and correct_endpoints:
        print("RESULT: ALL PATH VALIDATION TESTS PASSED")
    else:
        print("RESULT: PATH VALIDATION FAILED")

