
import heapq


class AStarPathfinder:
    def __init__(self, environment):
        self.environment = environment

    def heuristic(self, position, goal):
        return (
            abs(position[0] - goal[0])
            + abs(position[1] - goal[1])
        )

    def get_occupied_positions(self, start):
        occupied = set()

        for agent in getattr(self.environment, "agents", []):
            if (
                agent.is_alive()
                and agent.get_position() != start
            ):
                occupied.add(agent.get_position())

        return occupied

    def get_neighbours(self, position, occupied=None):
        if occupied is None:
            occupied = set()

        x, y = position
        neighbours = []

        directions = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0)
        ]

        for dx, dy in directions:
            new_position = (x + dx, y + dy)

            if (
                self.environment.is_valid_position(
                    *new_position
                )
                and new_position not in occupied
            ):
                neighbours.append(new_position)

        return neighbours

    def search(self, start, goal, occupied):
        open_set = [
            (self.heuristic(start, goal), start)
        ]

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

            for neighbour in self.get_neighbours(
                current, occupied
            ):
                if neighbour in closed_set:
                    continue

                new_cost = g_score[current] + 1

                if new_cost < g_score.get(
                    neighbour, float("inf")
                ):
                    came_from[neighbour] = current
                    g_score[neighbour] = new_cost

                    priority = (
                        new_cost
                        + self.heuristic(neighbour, goal)
                    )

                    heapq.heappush(
                        open_set,
                        (priority, neighbour)
                    )

        return []

    def find_path(self, start, goal):
        # Validate starting and destination positions
        if not self.environment.is_valid_position(*start):
            return []

        if not self.environment.is_valid_position(*goal):
            return []

        occupied = self.get_occupied_positions(start)

        # If target cell is occupied, approach an
        # accessible neighbouring cell instead.
        if goal in occupied:
            possible_goals = self.get_neighbours(
                goal, occupied
            )
        else:
            possible_goals = [goal]

        best_path = []

        for destination in possible_goals:
            path = self.search(
                start,
                destination,
                occupied
            )

            if path and (
                not best_path or len(path) < len(best_path)
            ):
                best_path = path

        return best_path


if __name__ == "__main__":
    from environment import Environment
    from agents import JohnConnor, T800, T1000

    environment = Environment()
    pathfinder = AStarPathfinder(environment)

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(4, 2)

    environment.agents = [john, guardian, enemy]

    print("=== DYNAMIC A* PATHFINDING TESTS ===")

    # Test 1: Navigate around a physical obstacle
    print("\nTest 1: Obstacle avoidance")

    path = pathfinder.find_path(
        (4, 5), (6, 5)
    )

    assert path
    assert (5, 5) not in path
    assert path[-1] == (6, 5)
    print("PASS: Path avoids wall")
    print("Path:", path)

    # Test 2: Navigate around another agent
    print("\nTest 2: Dynamic obstacle avoidance")

    path = pathfinder.find_path(
        john.get_position(),
        (5, 2)
    )

    assert path
    assert guardian.get_position() not in path
    assert enemy.get_position() not in path
    assert path[-1] == (5, 2)
    print("PASS: Path avoids occupied cells")
    print("Path:", path)

    # Test 3: Approach an occupied destination
    print("\nTest 3: Approach an occupied target")

    path = pathfinder.find_path(
        enemy.get_position(),
        john.get_position()
    )

    assert path
    assert path[-1] != john.get_position()
    assert path[-1] != guardian.get_position()
    assert pathfinder.heuristic(
        path[-1], john.get_position()
    ) == 1

    print("PASS: Agent approaches without overlapping")
    print("Path:", path)

    # Test 4: Invalid destination
    print("\nTest 4: Invalid destination")

    path = pathfinder.find_path(
        (2, 2), (25, 25)
    )

    assert path == []
    print("PASS: Invalid destination rejected")

    # Test 5: Verify all movements are valid
    print("\nTest 5: Path movement validation")

    path = pathfinder.find_path(
        (4, 5), (6, 5)
    )

    assert all(
        environment.is_valid_position(x, y)
        for x, y in path
    )

    assert all(
        pathfinder.heuristic(
            path[i - 1], path[i]
        ) == 1
        for i in range(1, len(path))
    )

    print("PASS: All path movements are valid")

    print("\n================================")
    print("ALL 5 PATHFINDING TESTS PASSED")
    print("================================")
