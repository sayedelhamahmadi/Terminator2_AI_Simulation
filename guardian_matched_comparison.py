
"""Compare original and improved T-800 guardian AI fairly.

Both controllers use the same direct-pursuit T-1000,
environment, scenarios and combat rules.
"""

import csv
from pathlib import Path

import experiments_original as experiment

from ai_controller_original import (
    T800AIController as OriginalGuardian
)

from ai_controller import (
    T800AIController as ImprovedGuardian
)


SCENARIOS = [
    ("Close threat", (2, 2), (3, 2), (4, 2), 100, 150),
    ("Distant threat", (2, 2), (3, 2), (17, 17), 100, 150),
    ("Mid-range threat", (2, 2), (3, 2), (9, 8), 100, 150),
    ("Low guardian energy", (2, 2), (3, 2), (17, 17), 100, 10),
    ("Low John energy", (2, 2), (3, 2), (17, 17), 10, 150),
]


def run():
    results = []

    original_controller = experiment.T800AIController

    try:
        for label, controller in [
            ("original_guardian", OriginalGuardian),
            ("improved_guardian", ImprovedGuardian),
        ]:
            experiment.T800AIController = controller

            for name, john, guardian, enemy, john_energy, guardian_energy in SCENARIOS:

                data = experiment.run_experiment(
                    name,
                    john,
                    guardian,
                    enemy,
                    john_energy=john_energy,
                    guardian_energy=guardian_energy,
                )

                results.append({
                    "guardian_policy": label,
                    "enemy_policy": "direct_pursuit",
                    **data,
                })

                print(
                    f"{label:19s} "
                    f"{name:21s} "
                    f"{data['steps']:2d} steps "
                    f"{data['outcome']}"
                )

    finally:
        experiment.T800AIController = original_controller

    output = (
        Path(__file__).resolve().parent
        / "guardian_matched_results.csv"
    )

    with output.open(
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

    print("\n========== FINAL COMPARISON ==========")

    for policy in [
        "original_guardian",
        "improved_guardian",
    ]:
        rows = [
            row for row in results
            if row["guardian_policy"] == policy
        ]

        total_steps = sum(
            int(row["steps"]) for row in rows
        )

        survival = sum(
            int(row["john_survived"]) for row in rows
        )

        print(
            f"{policy}: "
            f"{total_steps} total steps, "
            f"John survived {survival}/{len(rows)}"
        )

    print(f"\nResults saved to: {output}")
    print("COMPARISON COMPLETED")


if __name__ == "__main__":
    run()
