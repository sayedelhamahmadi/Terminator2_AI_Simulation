
import csv
import io
import random
from collections import Counter
from contextlib import redirect_stdout

from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


RUNS_PER_SCENARIO = 30
MAX_STEPS = 60
SEED = 2026
OUTPUT_FILE = "repeated_experiment_results.csv"

SCENARIOS = [
    ("Close threat", (4, 2), 100, 150),
    ("Distant threat", (17, 17), 100, 150),
    ("Mid-range threat", (9, 8), 100, 150),
    ("Low guardian energy", (17, 17), 100, 10),
    ("Low John energy", (17, 17), 10, 150),
]


def generate_positions(base, environment, rng):
    """Choose a valid position near the original enemy start."""
    possible = []

    for dx in range(-2, 3):
        for dy in range(-2, 3):
            x = base[0] + dx
            y = base[1] + dy

            if (x, y) in [(2, 2), (3, 2)]:
                continue

            if environment.is_valid_position(x, y):
                possible.append((x, y))

    if not possible:
        raise ValueError("No valid enemy starting position")

    return rng.choice(possible)


def run_simulation(
    name, enemy_start, john_energy,
    guardian_energy, enemy_mode, trial
):
    environment = Environment()
    pathfinder = AStarPathfinder(environment)
    combat = CombatSystem()

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(*enemy_start)

    john.energy = john_energy
    guardian.energy = guardian_energy

    environment.agents = [john, guardian, enemy]

    john_ai = JohnAIController(john, enemy)
    guardian_ai = T800AIController(
        guardian, john, enemy
    )

    outcome = "TIME LIMIT"
    steps = 0

    with redirect_stdout(io.StringIO()):
        for step in range(1, MAX_STEPS + 1):
            steps = step

            # John makes a decision
            john_ai.act(environment, pathfinder)

            if not john.is_alive():
                outcome = "JOHN ELIMINATED"
                break

            if john.get_position() == (18, 18):
                outcome = "ESCAPED"
                break

            # Compare the two T-1000 behaviours
            if enemy.is_alive():
                if enemy_mode == "Original":
                    enemy.state = "PURSUIT"
                    enemy.move_towards(
                        john.x, john.y,
                        environment, pathfinder
                    )
                else:
                    enemy.act(
                        john, guardian,
                        environment, pathfinder
                    )

            # Guardian responds
            if guardian.is_alive():
                guardian_ai.act(
                    environment, pathfinder
                )

            # Combat
            if combat.can_attack(guardian, enemy):
                combat.attack(
                    guardian,
                    enemy,
                    combat.guardian_damage
                )

            if enemy.is_alive() and combat.can_attack(
                enemy, john
            ):
                combat.attack(
                    enemy,
                    john,
                    combat.enemy_damage
                )

            # Check outcome
            if not john.is_alive():
                outcome = "JOHN ELIMINATED"
                break

            if not enemy.is_alive():
                outcome = "ENEMY ELIMINATED"
                break

            if john.get_position() == (18, 18):
                outcome = "ESCAPED"
                break

    assert 0 <= steps <= MAX_STEPS
    assert john.health >= 0
    assert guardian.health >= 0
    assert enemy.health >= 0

    states = Counter(
        entry["state"]
        for entry in enemy.decision_history
    )

    return {
        "scenario": name,
        "trial": trial,
        "enemy_mode": enemy_mode,
        "enemy_start_x": enemy_start[0],
        "enemy_start_y": enemy_start[1],
        "outcome": outcome,
        "steps": steps,
        "john_survived": int(john.is_alive()),
        "john_health": john.health,
        "guardian_health": guardian.health,
        "enemy_health": enemy.health,
        "enemy_search": states["SEARCH"],
        "enemy_pursuit": states["PURSUIT"],
        "enemy_flank": states["FLANK"]
    }


def main():
    print("=" * 55)
    print("TERMINATOR 2 - REPEATED AI EXPERIMENTS")
    print("=" * 55)

    rng = random.Random(SEED)
    environment = Environment()
    results = []

    for name, base, john_energy, guardian_energy in SCENARIOS:
        print(f"\nTesting: {name}")

        for trial in range(1, RUNS_PER_SCENARIO + 1):
            # Same starting position for both controllers
            position = generate_positions(
                base, environment, rng
            )

            for mode in ["Original", "Upgraded"]:
                result = run_simulation(
                    name,
                    position,
                    john_energy,
                    guardian_energy,
                    mode,
                    trial
                )

                results.append(result)

        print(f"Completed {RUNS_PER_SCENARIO} matched trials")

    with open(
        OUTPUT_FILE, "w",
        newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("FINAL EXPERIMENT SUMMARY")
    print("=" * 55)

    for mode in ["Original", "Upgraded"]:
        subset = [
            r for r in results
            if r["enemy_mode"] == mode
        ]

        count = len(subset)
        survived = sum(
            r["john_survived"] for r in subset
        )
        escaped = sum(
            r["outcome"] == "ESCAPED"
            for r in subset
        )
        enemy_eliminated = sum(
            r["outcome"] == "ENEMY ELIMINATED"
            for r in subset
        )
        john_eliminated = sum(
            r["outcome"] == "JOHN ELIMINATED"
            for r in subset
        )
        average_steps = sum(
            r["steps"] for r in subset
        ) / count

        print(f"\n{mode} T-1000:")
        print(f"  Trials: {count}")
        print(f"  John survived: {survived}/{count}")
        print(f"  John escaped: {escaped}")
        print(f"  Enemy eliminated: {enemy_eliminated}")
        print(f"  John eliminated: {john_eliminated}")
        print(f"  Average steps: {average_steps:.2f}")

    print(f"\nTotal runs: {len(results)}")
    print(f"Random seed: {SEED}")
    print(f"Results saved to: {OUTPUT_FILE}")
    print("\nALL REPEATED EXPERIMENTS COMPLETED")


if __name__ == "__main__":
    main()
