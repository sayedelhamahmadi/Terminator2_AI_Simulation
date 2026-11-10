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

    def move_towards(self, target_x, target_y, environment, pathfinder):
        # Calculate a route to the target
        start = self.get_position()
        goal = (target_x, target_y)

        path = pathfinder.find_path(start, goal)

        # No path available
        if not path:
            print(f"{self.name}: No route to {goal}")
            return False

        # Already at the destination
        if len(path) == 1:
            print(f"{self.name}: Already at destination")
            return False

        # Choose the next cell on the calculated route
        next_x, next_y = path[1]

        dx = next_x - self.x
        dy = next_y - self.y

        # Use our existing movement method
        return self.move(dx, dy, environment)


    def move(self, dx, dy, environment):
        new_x = self.x + dx
        new_y = self.y + dy

        if self.energy <= 0:
            print(f"{self.name} cannot move: no energy.")
            return False

        if environment.is_valid_position(new_x, new_y):
            self.x = new_x
            self.y = new_y
            self.energy -= 1

            print(f"{self.name} moved to ({self.x}, {self.y})")
            return True

        print(f"{self.name} cannot move to ({new_x}, {new_y})")
        return False


    def is_alive(self):
        return self.health > 0

    def display_status(self):
        print(f"\nAgent: {self.name}")
        print(f"Position: ({self.x}, {self.y})")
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

    print("\n--- AGENT MOVEMENT TESTS ---")

    # Test 1: Normal movement
    john.move(1, 0, environment)

    # Test 2: Movement into an obstacle
    john.x = 4
    john.y = 5
    john.move(1, 0, environment)

    # Test 3: Movement outside the grid
    john.x = 0
    john.y = 0
    john.move(-1, 0, environment)

    # Test 4: Movement with no energy
    john.energy = 0
    john.move(1, 0, environment)

    print("\n--- FINAL AGENT STATUS ---")
    john.display_status()
    guardian.display_status()
    enemy.display_status()
