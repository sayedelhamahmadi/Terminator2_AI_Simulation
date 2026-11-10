from environment import Environment
from agents import JohnConnor, T800, T1000


def main():
    print("================================")
    print(" TERMINATOR 2 - AI SIMULATION")
    print("================================")

    # Create the environment
    environment = Environment()

    # Create our three agents
    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(17, 17)

    # Check all starting positions
    agents = [
        (john, "J"),
        (guardian, "G"),
        (enemy, "T")
    ]

    # Create a display copy of the environment
    display_grid = [
        row.copy() for row in environment.grid
    ]

    for agent, symbol in agents:
        if environment.is_valid_position(agent.x, agent.y):
            display_grid[agent.y][agent.x] = symbol
        else:
            print(f"Invalid position for {agent.name}")

    print("\nSIMULATION MAP\n")

    for row in display_grid:
        print(" ".join(row))

    print("\nLegend:")
    print("J = John Connor")
    print("G = T-800 Guardian")
    print("T = T-1000 Enemy")
    print("# = Obstacle")
    print("S = Safe Zone")
    print(". = Empty Space")


if __name__ == "__main__":
    main()