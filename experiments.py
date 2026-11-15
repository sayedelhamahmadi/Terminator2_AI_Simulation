
import csv
import io
from collections import Counter
from contextlib import redirect_stdout

from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


def run_experiment(name, john_start, guardian_start,
                   enemy_start, max_steps=60,
                   john_energy=100, guardian_energy=150):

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
    guardian_ai = T800AIController(
        guardian, john, enemy
    )

    outcome = "TIME LIMIT"
    completed_steps = 0

    # Suppress movement messages during batch experiments
    with redirect_stdout(io.StringIO()):
        for step in range(1, max_steps + 1):
            completed_steps = step

            john_ai.act(environment, pathfinder)

            if john.get_position() == (18, 18):
                outcome = "ESCAPED"
                break

            if enemy.is_alive():
                enemy.act(
                    john,
                    guardian,
                    environment,
                    pathfinder
                )

            guardian_ai.act(environment, pathfinder)

            if combat.can_attack(guardian, enemy):
                combat.attack(
                    guardian, enemy,
                    combat.guardian_damage
                )

            if enemy.is_alive() and combat.can_attack(
                enemy, john
            ):
                combat.attack(
                    enemy, john,
                    combat.enemy_damage
                )

            if not john.is_alive():
                outcome = "JOHN ELIMINATED"
                break

            if not enemy.is_alive():
                outcome = "ENEMY ELIMINATED"
                break

    living_positions = [
        agent.get_position()
        for agent in environment.agents
        if agent.is_alive()
    ]

    assert len(living_positions) == len(set(living_positions))

    john_decisions = Counter(
        record["state"]
        for record in john_ai.decision_history
    )

    guardian_decisions = Counter(
        record["state"]
        for record in guardian_ai.decision_history
    )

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
        "guardian_follow": guardian_decisions["FOLLOW"],
        "guardian_guard": guardian_decisions["GUARD"],
        "guardian_intercept": guardian_decisions["INTERCEPT"],
        "guardian_recover": guardian_decisions["RECOVER"]
    }


def main():
    print("=" * 55)
    print("TERMINATOR 2 - AI EXPERIMENTS")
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
            scenario["name"],
            scenario["john_start"],
            scenario["guardian_start"],
            scenario["enemy_start"],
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

    # Save actual experiment measurements
    filename = "experiment_results_t1000_upgrade.csv"

    with open(
        filename, "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("EXPERIMENT SUMMARY")
    print("=" * 55)

    survivors = sum(
        result["john_survived"]
        for result in results
    )

    print(f"Scenarios tested: {len(results)}")
    print(f"John survived: {survivors}/{len(results)}")
    print(f"Results saved to: {filename}")
    print("\nALL SCENARIOS COMPLETED")


if __name__ == "__main__":
    main()
