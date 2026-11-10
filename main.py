
from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


def display_map(environment, john, guardian, enemy):
    grid = [row.copy() for row in environment.grid]

    agents = [
        (john, "J"),
        (guardian, "G"),
        (enemy, "T")
    ]

    for agent, symbol in agents:
        if agent.is_alive():
            if environment.is_valid_position(agent.x, agent.y):
                grid[agent.y][agent.x] = symbol

    for row in grid:
        print(" ".join(row))


def display_status(john, guardian, enemy):
    print("\n--- AGENT STATUS ---")

    for agent in [john, guardian, enemy]:
        print(
            f"{agent.name}: "
            f"Position={agent.get_position()}, "
            f"Health={agent.health}, "
            f"Energy={agent.energy}, "
            f"State={agent.state}"
        )


def main():
    print("=" * 45)
    print("TERMINATOR 2 - AUTONOMOUS AI SIMULATION")
    print("=" * 45)

    # Create environment and pathfinder
    environment = Environment()
    pathfinder = AStarPathfinder(environment)
    combat = CombatSystem()

    # Create agents
    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(4, 2)

    environment.agents = [john, guardian, enemy]

    # Create AI controllers
    john_ai = JohnAIController(john, enemy)

    guardian_ai = T800AIController(
        guardian, john, enemy
    )

    safe_zone = (18, 18)
    max_steps = 60
    mission_result = "TIME LIMIT REACHED"
    completed_steps = 0

    print("\nINITIAL ENVIRONMENT")
    display_map(environment, john, guardian, enemy)

    # Main simulation loop
    for step in range(1, max_steps + 1):
        completed_steps = step

        print(f"\n{'=' * 15} STEP {step} {'=' * 15}")

        # John selects escape, evade or recover
        john_ai.act(environment, pathfinder)

        # Check whether John reached safety
        if john.get_position() == safe_zone:
            mission_result = "JOHN REACHED SAFETY"
            break

        # T-1000 pursues John
        if enemy.is_alive():
            enemy.state = "PURSUIT"

            enemy.move_towards(
                john.x,
                john.y,
                environment,
                pathfinder
            )

        # T-800 makes tactical decisions
        guardian_ai.act(environment, pathfinder)

        print("\n--- COMBAT PHASE ---")

        # Guardian attacks the enemy
        if combat.can_attack(guardian, enemy):
            combat.attack(
                guardian,
                enemy,
                combat.guardian_damage
            )

        # Enemy attacks John if still alive
        if enemy.is_alive() and combat.can_attack(enemy, john):
            combat.attack(
                enemy,
                john,
                combat.enemy_damage
            )

        display_status(john, guardian, enemy)

        # Check mission conditions
        if not john.is_alive():
            mission_result = "JOHN ELIMINATED"
            break

        if not enemy.is_alive():
            mission_result = "T-1000 ELIMINATED"
            break

    print("\n" + "=" * 45)
    print("FINAL SIMULATION RESULTS")
    print("=" * 45)

    print("Mission outcome:", mission_result)
    print("Steps completed:", completed_steps)

    display_status(john, guardian, enemy)

    print("\nFINAL SIMULATION MAP")
    display_map(environment, john, guardian, enemy)

    # AI decision statistics
    print("\n--- AI DECISION STATISTICS ---")

    john_states = {}
    for record in john_ai.decision_history:
        state = record["state"]
        john_states[state] = john_states.get(state, 0) + 1

    guardian_states = {}
    for record in guardian_ai.decision_history:
        state = record["state"]
        guardian_states[state] = (
            guardian_states.get(state, 0) + 1
        )

    print("John AI decisions:", john_states)
    print("T-800 AI decisions:", guardian_states)

    # Basic automated validation
    print("\n--- SIMULATION VALIDATION ---")

    assert completed_steps <= max_steps

    for agent in [john, guardian, enemy]:
        assert 0 <= agent.health
        assert agent.energy >= 0
        assert environment.is_valid_position(
            *agent.get_position()
        )

    living_positions = [
        agent.get_position()
        for agent in [john, guardian, enemy]
        if agent.is_alive()
    ]

    assert len(living_positions) == len(set(living_positions))

    print("PASS: Agent positions and resources valid")
    print("PASS: Living agents occupy distinct cells")
    print("PASS: Simulation completed within step limit")

    print("\nSIMULATION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
