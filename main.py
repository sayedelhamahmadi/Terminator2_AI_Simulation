
from collections import Counter

from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


def display_map(environment, john, guardian, enemy):
    grid = [row.copy() for row in environment.grid]

    for agent, symbol in [
        (john, "J"),
        (guardian, "G"),
        (enemy, "T")
    ]:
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


def show_decisions(title, history):
    print(f"\n--- {title} ---")

    counts = Counter(
        record["state"]
        for record in history
    )

    for state, count in sorted(counts.items()):
        print(f"{state}: {count}")

    return counts


def main():
    print("=" * 50)
    print("TERMINATOR 2 - ADVANCED MULTI-AGENT AI")
    print("=" * 50)

    # Create simulation environment
    environment = Environment()
    pathfinder = AStarPathfinder(environment)
    combat = CombatSystem()

    # Create agents
    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(4, 2)

    # Register agents for collision detection
    environment.agents = [john, guardian, enemy]

    # Create AI controllers
    john_ai = JohnAIController(john, enemy)
    guardian_ai = T800AIController(
        guardian, john, enemy
    )

    safe_zone = (18, 18)
    max_steps = 60
    completed_steps = 0
    mission_result = "TIME LIMIT REACHED"

    print("\nINITIAL ENVIRONMENT")
    display_map(environment, john, guardian, enemy)

    # Main simulation loop
    for step in range(1, max_steps + 1):
        completed_steps = step

        print(f"\n{'=' * 15} STEP {step} {'=' * 15}")

        # STEP 1: John makes an autonomous decision
        john_ai.act(environment, pathfinder)

        if not john.is_alive():
            mission_result = "JOHN ELIMINATED"
            break

        if john.get_position() == safe_zone:
            mission_result = "JOHN REACHED SAFETY"
            break

        # STEP 2: T-1000 makes its own decision
        if enemy.is_alive():
            enemy.act(
                john,
                guardian,
                environment,
                pathfinder
            )

        # STEP 3: T-800 decides how to protect John
        if guardian.is_alive():
            guardian_ai.act(environment, pathfinder)

        # STEP 4: Resolve combat
        print("\n--- COMBAT PHASE ---")

        if combat.can_attack(guardian, enemy):
            combat.attack(
                guardian,
                enemy,
                combat.guardian_damage
            )

        # Enemy can only attack if still alive
        if enemy.is_alive() and combat.can_attack(enemy, john):
            combat.attack(
                enemy,
                john,
                combat.enemy_damage
            )

        display_status(john, guardian, enemy)

        # STEP 5: Check termination conditions
        if not john.is_alive():
            mission_result = "JOHN ELIMINATED"
            break

        if not enemy.is_alive():
            mission_result = "T-1000 ELIMINATED"
            break

        if john.get_position() == safe_zone:
            mission_result = "JOHN REACHED SAFETY"
            break

    # Final results
    print("\n" + "=" * 50)
    print("FINAL SIMULATION RESULTS")
    print("=" * 50)

    print("Mission outcome:", mission_result)
    print("Steps completed:", completed_steps)

    display_status(john, guardian, enemy)

    print("\nFINAL SIMULATION MAP")
    display_map(environment, john, guardian, enemy)

    # AI decision statistics
    john_states = show_decisions(
        "JOHN AI DECISIONS",
        john_ai.decision_history
    )

    guardian_states = show_decisions(
        "T-800 AI DECISIONS",
        guardian_ai.decision_history
    )

    enemy_states = show_decisions(
        "T-1000 AI DECISIONS",
        enemy.decision_history
    )

    print("\n--- DECISION SUMMARY ---")
    print("John:", dict(john_states))
    print("T-800:", dict(guardian_states))
    print("T-1000:", dict(enemy_states))

    # Automated validation
    print("\n--- SIMULATION VALIDATION ---")

    assert 0 <= completed_steps <= max_steps

    for agent in [john, guardian, enemy]:
        assert agent.health >= 0
        assert agent.energy >= 0
        assert environment.is_valid_position(
            *agent.get_position()
        )

    living_positions = [
        agent.get_position()
        for agent in [john, guardian, enemy]
        if agent.is_alive()
    ]

    assert len(living_positions) == len(
        set(living_positions)
    )

    assert len(enemy.decision_history) <= completed_steps
    assert len(john_ai.decision_history) <= completed_steps
    assert len(guardian_ai.decision_history) <= completed_steps

    print("PASS: Agent positions and resources valid")
    print("PASS: Living agents occupy different cells")
    print("PASS: AI decision histories valid")
    print("PASS: Simulation completed within step limit")

    print("\nSIMULATION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
