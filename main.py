
from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from combat import CombatSystem

def display_map(environment, john, guardian, enemy):
    grid = [row.copy() for row in environment.grid]

    for agent, symbol in [
        (john, "J"),
        (guardian, "G"),
        (enemy, "T")
    ]:
        grid[agent.y][agent.x] = symbol

    for row in grid:
        print(" ".join(row))


def main():
    print("================================")
    print(" TERMINATOR 2 - AI SIMULATION")
    print("================================")

    environment = Environment()
    pathfinder = AStarPathfinder(environment)

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(4, 2)

    # Register agents for collision detection
    environment.agents = [john, guardian, enemy]

    guardian_ai = T800AIController(guardian, john, enemy)
    combat = CombatSystem()

    print("\nINITIAL ENVIRONMENT")
    display_map(environment, john, guardian, enemy)

    # Run 10 simulation steps
    for step in range(1, 11):
        print(f"\n========== STEP {step} ==========")

        # John attempts to reach safety
        john.move_towards(
            18, 18, environment, pathfinder
        )

        # T-1000 follows John's updated location
        enemy.move_towards(
            john.x, john.y, environment, pathfinder
        )

        # T-800 makes an AI-based decision
        guardian_ai.act(environment, pathfinder)

        # Resolve combat after agent movement
        print("\n--- COMBAT PHASE ---")

        # Guardian attacks enemy when within range
        if combat.can_attack(guardian, enemy):
            combat.attack(
                guardian,
                enemy,
                combat.guardian_damage
            )

        # Enemy attacks John when within range
        if combat.can_attack(enemy, john):
            combat.attack(
                enemy,
                john,
                combat.enemy_damage
            )

        # Stop if John is eliminated
        if not john.is_alive():
            print("\nGAME OVER: John Connor eliminated!")
            break

        # Stop if the T-1000 is eliminated
        if not enemy.is_alive():
            print("\nMISSION SUCCESS: T-1000 eliminated!")
            break

        # Stop when John reaches safety
        if john.get_position() == (18, 18):
            print("\nMISSION SUCCESS: John reached safety!")
            break


        print("\nAgent positions:")
        print("John:", john.get_position())
        print("T-800:", guardian.get_position())
        print("T-1000:", enemy.get_position())

    print("\nFINAL SIMULATION MAP")
    display_map(environment, john, guardian, enemy)

    print("\nFINAL ENERGY LEVELS")
    print("John:", john.energy)
    print("T-800:", guardian.energy)
    print("T-1000:", enemy.energy)


if __name__ == "__main__":
    main()
