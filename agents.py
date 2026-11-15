
class Agent:
    def __init__(self, name, x, y, health, energy):
        self.name = name
        self.x = x
        self.y = y
        self.health = health
        self.energy = energy
        self.state = "Idle"

    def get_position(self):
        return self.x, self.y

    def is_alive(self):
        return self.health > 0

    def move_towards(self, target_x, target_y,
                     environment, pathfinder):
        start = self.get_position()
        goal = (target_x, target_y)

        if not self.is_alive():
            print(f"{self.name} cannot move: eliminated.")
            return False

        path = pathfinder.find_path(start, goal)

        if not path:
            print(f"{self.name}: No route to {goal}")
            return False

        if len(path) == 1:
            print(f"{self.name}: Already at destination")
            return False

        next_x, next_y = path[1]

        dx = next_x - self.x
        dy = next_y - self.y

        return self.move(dx, dy, environment)

    def move(self, dx, dy, environment):
        if abs(dx) + abs(dy) != 1:
            print(
                f"{self.name} cannot move: "
                "movement must be exactly one cell."
            )
            return False

        if not self.is_alive():
            print(f"{self.name} cannot move: eliminated.")
            return False

        if self.energy <= 0:
            print(f"{self.name} cannot move: no energy.")
            return False

        new_x = self.x + dx
        new_y = self.y + dy

        if not environment.is_valid_position(new_x, new_y):
            print(
                f"{self.name} cannot move to "
                f"({new_x}, {new_y})"
            )
            return False

        for other_agent in getattr(environment, "agents", []):
            if other_agent is self:
                continue

            if (
                other_agent.is_alive()
                and other_agent.get_position() == (new_x, new_y)
            ):
                print(
                    f"{self.name} cannot move: "
                    f"cell ({new_x}, {new_y}) is occupied "
                    f"by {other_agent.name}."
                )
                return False

        self.x = new_x
        self.y = new_y
        self.energy -= 1

        print(f"{self.name} moved to ({self.x}, {self.y})")
        return True

    def display_status(self):
        print(f"\nAgent: {self.name}")
        print(f"Position: {self.get_position()}")
        print(f"Health: {self.health}")
        print(f"Energy: {self.energy}")
        print(f"State: {self.state}")


class JohnConnor(Agent):
    def __init__(self, x, y):
        super().__init__("John Connor", x, y, 100, 100)
        self.state = "Seeking safety"


class T800(Agent):
    def __init__(self, x, y):
        super().__init__("T-800", x, y, 200, 150)
        self.state = "Protecting John"


class T1000(Agent):
    """
    Intelligent T-1000 enemy.

    AI states:
    SEARCH: Look for John.
    PURSUIT: Chase John.
    FLANK: Avoid the guardian when approaching John.
    """

    def __init__(self, x, y):
        super().__init__("T-1000", x, y, 180, 150)

        self.state = "SEARCH"
        self.detection_range = 7
        self.last_seen = None
        self.search_index = 0
        self.decision_history = []

    @staticmethod
    def distance(a, b):
        return (
            abs(a[0] - b[0])
            + abs(a[1] - b[1])
        )

    def act(self, john, guardian, environment, pathfinder):

        if (
            not self.is_alive()
            or self.energy <= 0
            or not john.is_alive()
        ):
            return False

        position = self.get_position()
        john_position = john.get_position()
        guardian_position = guardian.get_position()

        threat_distance = self.distance(
            position, john_position
        )

        guard_distance = self.distance(
            position, guardian_position
        )

        # AI DECISION
        if threat_distance <= self.detection_range:

            self.last_seen = john_position

            if guardian.is_alive() and guard_distance <= 2:
                self.state = "FLANK"
            else:
                self.state = "PURSUIT"

        else:
            self.state = "SEARCH"

        # Record AI decisions
        self.decision_history.append({
            "state": self.state,
            "john_distance": threat_distance,
            "guardian_distance": guard_distance,
            "energy": self.energy,
            "position": position
        })

        print(f"T-1000 AI Decision: {self.state}")

        # PURSUIT
        if self.state == "PURSUIT":
            return self.move_towards(
                *john_position,
                environment,
                pathfinder
            )

        # FLANK
        if self.state == "FLANK":

            candidates = []

            directions = [
                (0, -1),
                (0, 1),
                (-1, 0),
                (1, 0)
            ]

            for dx, dy in directions:

                next_position = (
                    self.x + dx,
                    self.y + dy
                )

                if not environment.is_valid_position(
                    *next_position
                ):
                    continue

                occupied = any(
                    agent is not self
                    and agent.is_alive()
                    and agent.get_position() == next_position
                    for agent in getattr(
                        environment, "agents", []
                    )
                )

                if occupied:
                    continue

                distance_to_john = self.distance(
                    next_position, john_position
                )

                distance_to_guardian = self.distance(
                    next_position, guardian_position
                )

                penalty = 0

                if (
                    guardian.is_alive()
                    and distance_to_guardian <= 1
                ):
                    penalty = 5

                candidates.append((
                    distance_to_john + penalty,
                    distance_to_john,
                    -distance_to_guardian,
                    dx,
                    dy
                ))

            if candidates:
                _, _, _, dx, dy = min(candidates)

                return self.move(
                    dx, dy, environment
                )

            return False

        # SEARCH
        if self.last_seen and position != self.last_seen:

            if self.move_towards(
                *self.last_seen,
                environment,
                pathfinder
            ):
                return True

        # Patrol the environment
        patrol_points = [
            (2, 2),
            (17, 2),
            (17, 17),
            (2, 17)
        ]

        for _ in patrol_points:

            target = patrol_points[
                self.search_index % len(patrol_points)
            ]

            if position == target:
                self.search_index += 1
                continue

            if self.move_towards(
                *target,
                environment,
                pathfinder
            ):
                return True

            self.search_index += 1

        return False


if __name__ == "__main__":
    from environment import Environment

    environment = Environment()

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(17, 17)

    environment.agents = [
        john, guardian, enemy
    ]

    print("\n=== AGENT MOVEMENT AND COLLISION TESTS ===")

    print("\nTest 1: Collision detection")
    result = john.move(1, 0, environment)
    assert result is False
    assert john.get_position() == (2, 2)
    assert john.energy == 100
    print("PASS: Collision prevented")

    print("\nTest 2: Prevent jumping")
    result = john.move(5, 0, environment)
    assert result is False
    print("PASS: Jump prevented")

    print("\nTest 3: Prevent diagonal movement")
    result = john.move(1, 1, environment)
    assert result is False
    print("PASS: Diagonal movement prevented")

    print("\nTest 4: Valid movement")
    result = john.move(0, 1, environment)
    assert result is True
    assert john.get_position() == (2, 3)
    assert john.energy == 99
    print("PASS: Normal movement successful")

    print("\nTest 5: Obstacle detection")
    john.x, john.y = 4, 5
    result = john.move(1, 0, environment)
    assert result is False
    print("PASS: Obstacle prevented movement")

    print("\nTest 6: Boundary detection")
    john.x, john.y = 0, 0
    result = john.move(-1, 0, environment)
    assert result is False
    print("PASS: Boundary prevented movement")

    print("\nTest 7: Energy restriction")
    john.energy = 0
    result = john.move(0, 1, environment)
    assert result is False
    print("PASS: Energy restriction working")

    print("\n================================")
    print("ALL 7 AGENT TESTS PASSED")
    print("================================")
