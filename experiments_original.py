
import csv
import io
from collections import Counter
from contextlib import redirect_stdout

from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller_original import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


def run_experiment(
    name,
    john_start,
    guardian_start,
    enemy_start,
    max_steps=60,
    john_energy=100,
    guardian_energy=150
):
    environment = Environment()
    pathfinder = AStarPathfinder(environment)
    combat = CombatSystem()

    john = JohnConnor(*john_start)
    guardian = T800(*guardian_start)
    enemy = T1000(*enemy_start)

    john.energy = john_energy
    guardian.energy = guardian_energy

    environment.agents = [john, guardian, enemy]

    for agent in environment.agents:
        assert environment.is_valid_position(
            *agent.get_position()
        )

    assert len({
        agent.get_position()
        for agent in environment.agents
    }) == 3

    john_ai = JohnAIController(john, enemy)

    # Use the ORIGINAL T-800 AI
    guardian_ai = T800AIController(
        guardian, john, enemy
    )

    outcome = "TIME LIMIT"
    completed_steps = 0

    # Run the simulation without flooding the console
    with redirect_stdout(io.StringIO()):
        for step in range(1, max_steps + 1):
            completed_steps = step

            # John makes his AI decision
            john_ai.act(environment, pathfinder)

            # John reaches safety
            if john.get_position() == (18, 18):
                outcome = "ESCAPED"
                break

            # T-1000 pursues John
            if enemy.is_alive():
                enemy.move_towards(
                    john.x,
                    john.y,
                    environment,
                    pathfinder
                )

            # Original T-800 makes its decision
            guardian_ai.act(
                environment,
                pathfinder
            )

            # T-800 attacks T-1000
            if combat.can_attack(guardian, enemy):
                combat.attack(
                    guardian,
                    enemy,
                    combat.guardian_damage
                )

            # T-1000 attacks John
            if enemy.is_alive() and combat.can_attack(
                enemy, john
            ):
                combat.attack(
                    enemy,
                    john,
                    combat.enemy_damage
                )

            if not john.is_alive():
                outcome = "JOHN ELIMINATED"
                break

            if not enemy.is_alive():
                outcome = "ENEMY ELIMINATED"
                break

    # Validate agent positions
    living_positions = [
        agent.get_position()
        for agent in environment.agents
        if agent.is_alive()
    ]

    assert len(living_positions) == len(
        set(living_positions)
    )

    # John AI supports decision history
    john_decisions = Counter(
        record["state"]
        for record in getattr(
            john_ai, "decision_history", []
        )
    )

    # Original guardian AI may not record decisions.
    # Missing history is NOT the same as zero decisions.
    guardian_history = getattr(
        guardian_ai, "decision_history", None
    )

    if guardian_history is None:
        guardian_decisions = None
    else:
        guardian_decisions = Counter(
            record["state"]
            for record in guardian_history
        )

    def guardian_count(state):
        if guardian_decisions is None:
            return None
        return guardian_decisions[state]

    return {
        "scenario": name,
        "outcome": outcome,
        "steps": completed_steps,
        "john_survived": int(john.is_alive()),
        "john_health": john.health,
        "john_energy": john.energy,
        "guardian_health": guardian.health,
        "guardian_energy": guardian.energy,
        "enemy_health": enemy.health,
        "john_escape": john_decisions["ESCAPE"],
        "john_evade": john_decisions["EVADE"],
        "john_recover": john_decisions["RECOVER"],
        "guardian_follow": guardian_count("FOLLOW"),
        "guardian_guard": guardian_count("GUARD"),
        "guardian_intercept": guardian_count("INTERCEPT"),
        "guardian_recover": guardian_count("RECOVER")
    }


def main():
    print("=" * 55)
    print("TERMINATOR 2 - ORIGINAL AI EXPERIMENTS")
    print("=" * 55)

    scenarios = [
        {
            "name": "Close threat",
            "john_start": (2, 2),
            "guardian_start": (3, 2),
            "enemy_start": (4, 2)
        },
        {
            "name": "Distant threat",
            "john_start": (2, 2),
            "guardian_start": (3, 2),
            "enemy_start": (17, 17)
        },
        {
            "name": "Mid-range threat",
            "john_start": (2, 2),
            "guardian_start": (3, 2),
            "enemy_start": (9, 8)
        },
        {
            "name": "Low guardian energy",
            "john_start": (2, 2),
            "guardian_start": (3, 2),
            "enemy_start": (17, 17),
            "guardian_energy": 10
        },
        {
            "name": "Low John energy",
            "john_start": (2, 2),
            "guardian_start": (3, 2),
            "enemy_start": (17, 17),
            "john_energy": 10
        }
    ]

    results = []

    for scenario in scenarios:
        result = run_experiment(
            name=scenario["name"],
            john_start=scenario["john_start"],
            guardian_start=scenario["guardian_start"],
            enemy_start=scenario["enemy_start"],
            john_energy=scenario.get(
                "john_energy", 100
            ),
            guardian_energy=scenario.get(
                "guardian_energy", 150
            )
        )

        results.append(result)

        print(f"\nScenario: {result['scenario']}")
        print(f"Outcome: {result['outcome']}")
        print(f"Steps: {result['steps']}")
        print(f"John health: {result['john_health']}")
        print(f"John energy: {result['john_energy']}")
        print(f"T-1000 health: {result['enemy_health']}")

    # Save results in a separate file
    filename = "experiment_results_original_rerun.csv"

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    # Final summary
    survivors = sum(
        result["john_survived"]
        for result in results
    )

    print("\n" + "=" * 55)
    print("EXPERIMENT SUMMARY")
    print("=" * 55)

    print(f"Scenarios tested: {len(results)}")
    print(f"John survived: {survivors}/{len(results)}")
    print(f"Results saved to: {filename}")

    print("\nALL SCENARIOS COMPLETED")


if __name__ == "__main__":
    main()
