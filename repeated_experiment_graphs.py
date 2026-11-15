
import csv
import os
from collections import Counter, defaultdict

import matplotlib.pyplot as plt


INPUT_FILE = "repeated_experiment_results.csv"
OUTPUT_DIR = "comparison_graphs"


def load_results():
    with open(INPUT_FILE, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_graph(filename):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, filename)
    plt.tight_layout()
    plt.savefig(path, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"Graph saved: {path}")


def main():
    results = load_results()

    modes = ["Original", "Upgraded"]
    grouped = defaultdict(list)

    for row in results:
        grouped[row["enemy_mode"]].append(row)

    for mode in modes:
        if not grouped[mode]:
            raise ValueError(f"No results found for {mode}")

    # GRAPH 1: JOHN SURVIVAL RATE
    survival_rates = [
        100 * sum(int(row["john_survived"])
                  for row in grouped[mode]) / len(grouped[mode])
        for mode in modes
    ]

    plt.figure(figsize=(7, 5))
    bars = plt.bar(modes, survival_rates)
    plt.title("John Connor Survival Rate")
    plt.ylabel("Survival Rate (%)")
    plt.ylim(0, 105)

    for bar, value in zip(bars, survival_rates):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value + 1,
            f"{value:.1f}%",
            ha="center"
        )

    save_graph("repeated_survival_comparison.png")

    # GRAPH 2: MISSION OUTCOMES
    outcomes = [
        "ENEMY ELIMINATED",
        "ESCAPED",
        "JOHN ELIMINATED",
        "TIME LIMIT"
    ]

    original_counts = Counter(
        row["outcome"] for row in grouped["Original"]
    )
    upgraded_counts = Counter(
        row["outcome"] for row in grouped["Upgraded"]
    )

    positions = list(range(len(outcomes)))
    width = 0.35

    plt.figure(figsize=(10, 5))
    plt.bar(
        [p - width / 2 for p in positions],
        [original_counts[outcome] for outcome in outcomes],
        width,
        label="Original T-1000"
    )
    plt.bar(
        [p + width / 2 for p in positions],
        [upgraded_counts[outcome] for outcome in outcomes],
        width,
        label="Upgraded T-1000"
    )

    plt.xticks(
        positions,
        ["Enemy eliminated", "John escaped",
         "John eliminated", "Time limit"],
        rotation=15
    )
    plt.ylabel("Number of Trials")
    plt.title("Mission Outcomes: Original vs Upgraded T-1000")
    plt.legend()

    save_graph("repeated_outcomes_comparison.png")

    # GRAPH 3: AVERAGE SIMULATION STEPS
    average_steps = [
        sum(int(row["steps"]) for row in grouped[mode])
        / len(grouped[mode])
        for mode in modes
    ]

    plt.figure(figsize=(7, 5))
    bars = plt.bar(modes, average_steps)
    plt.title("Average Simulation Steps")
    plt.ylabel("Average Steps")
    plt.ylim(0, max(average_steps) * 1.2)

    for bar, value in zip(bars, average_steps):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.5,
            f"{value:.2f}",
            ha="center"
        )

    save_graph("repeated_steps_comparison.png")

    print("\nALL 3 REPEATED EXPERIMENT GRAPHS GENERATED")


if __name__ == "__main__":
    main()
