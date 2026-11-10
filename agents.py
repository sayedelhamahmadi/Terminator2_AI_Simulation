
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
        # Only one-cell movement is permitted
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

        # Check map boundaries and obstacles
        if not environment.is_valid_position(new_x, new_y):
            print(
                f"{self.name} cannot move to "
                f"({new_x}, {new_y})"
            )
            return False

        # Check for occupied cells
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

        # Successful movement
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
    def __init__(self, x, y):
        super().__init__("T-1000", x, y, 180, 150)
        self.state = "Searching for John"


if __name__ == "__main__":
    from environment import Environment

    environment = Environment()

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(17, 17)

    print("\n=== AGENT MOVEMENT AND COLLISION TESTS ===")

    # Test 1: Block occupied cell
    environment.agents = [john, guardian, enemy]

    print("\nTest 1: Collision detection")
    result = john.move(1, 0, environment)

    assert result is False
    assert john.get_position() == (2, 2)
    assert john.energy == 100
    print("PASS: Collision prevented")

    # Test 2: Prevent jumping
    print("\nTest 2: Prevent jumping")
    result = john.move(5, 0, environment)

    assert result is False
    print("PASS: Jump prevented")

    # Test 3: Prevent diagonal movement
    print("\nTest 3: Prevent diagonal movement")
    result = john.move(1, 1, environment)

    assert result is False
    print("PASS: Diagonal movement prevented")

    # Test 4: Allow valid movement
    print("\nTest 4: Valid movement")
    result = john.move(0, 1, environment)

    assert result is True
    assert john.get_position() == (2, 3)
    assert john.energy == 99
    print("PASS: Normal movement successful")

    # Test 5: Prevent entering obstacle
    print("\nTest 5: Obstacle detection")
    john.x, john.y = 4, 5
    result = john.move(1, 0, environment)

    assert result is False
    print("PASS: Obstacle prevented movement")

    # Test 6: Prevent leaving grid
    print("\nTest 6: Boundary detection")
    john.x, john.y = 0, 0
    result = john.move(-1, 0, environment)

    assert result is False
    print("PASS: Boundary prevented movement")

    # Test 7: Prevent movement without energy
    print("\nTest 7: Energy restriction")
    john.energy = 0
    result = john.move(0, 1, environment)

    assert result is False
    print("PASS: Energy restriction working")

    print("\n================================")
    print("ALL 7 AGENT TESTS PASSED")
    print("================================")
