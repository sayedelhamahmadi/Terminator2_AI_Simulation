
class Environment:
    def __init__(self, width=20, height=20):
        self.width = width
        self.height = height

        self.grid = [
            ["." for _ in range(width)]
            for _ in range(height)
        ]

        self.add_obstacles()
        self.add_safe_zone()

    def add_obstacles(self):
        # Create three obstacle groups
        obstacles = [
            (5, 5), (5, 6), (5, 7), (5, 8),
            (10, 3), (10, 4), (10, 5), (10, 6),
            (14, 12), (15, 12), (16, 12),
            (17, 12)
        ]

        for x, y in obstacles:
            self.grid[y][x] = "#"

    def add_safe_zone(self):
        # John Connor's escape destination
        self.grid[18][18] = "S"

    def is_valid_position(self, x, y):
        # Check boundaries and obstacles
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False

        return self.grid[y][x] != "#"

    def display(self):
        print("\nTERMINATOR 2 - SIMULATION ENVIRONMENT\n")

        for row in self.grid:
            print(" ".join(row))

        print("\nLegend:")
        print(". = Empty space")
        print("# = Obstacle")
        print("S = Safe zone")
        print(f"\nGrid size: {self.width} x {self.height}")



if __name__ == "__main__":
    environment = Environment()
    environment.display()

    print("\n--- ENVIRONMENT TESTS ---")

    print("Empty cell (0, 0):",
          environment.is_valid_position(0, 0))

    print("Obstacle (5, 5):",
          environment.is_valid_position(5, 5))

    print("Outside boundary (-1, 0):",
          environment.is_valid_position(-1, 0))

    print("Outside boundary (20, 20):",
          environment.is_valid_position(20, 20))

    print("Safe zone (18, 18):",
          environment.is_valid_position(18, 18))
