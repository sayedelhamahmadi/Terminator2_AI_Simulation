
import csv
from pathlib import Path
import matplotlib.pyplot as plt

# Project folder
PROJECT_DIR = Path(__file__).resolve().parent

# Experimental result files
ORIGINAL_FILE = PROJECT_DIR / "experiment_results_original_rerun.csv"
IMPROVED_FILE = PROJECT_DIR / "experiment_results_after.csv"

# Folder for generated graphs
OUTPUT_DIR = PROJECT_DIR / "comparison_graphs"


def load_results(filename):
    if not filename.exists():
        raise FileNotFoundError(
            f"Could not find {filename.name}"
        )

    with open(filename, "r", encoding="utf-8-sig", newline="") as file:
        return {
            row["scenario"]: row
            for row in csv.DictReader(file)
        }


def create_bar_chart(
    scenarios, original_values, improved_values,
    title, ylabel, filename
):
    positions = list(range(len(scenarios)))
    bar_width = 0.35

    original_positions = [
        x - bar_width / 2 for x in positions
    ]
    improved_positions = [
        x + bar_width / 2 for x in positions
    ]

    fig, ax = plt.subplots(figsize=(11, 6))

    bars_original = ax.bar(
        original_positions,
        original_values,
        bar_width,
        label="Original T-800 AI"
    )

    bars_improved = ax.bar(
        improved_positions,
        improved_values,
        bar_width,
        label="Improved T-800 AI"
    )

    ax.set_title(title, fontsize=15, fontweight="bold")
    ax.set_xlabel("Experiment Scenario")
    ax.set_ylabel(ylabel)
    ax.set_xticks(positions)
    ax.set_xticklabels(
        scenarios, rotation=15, ha="right"
    )
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    ax.bar_label(bars_original, padding=3)
    ax.bar_label(bars_improved, padding=3)

    fig.tight_layout()

    output_file = OUTPUT_DIR / filename
    fig.savefig(output_file, dpi=300)
    plt.close(fig)

    print(f"Graph saved: {output_file.name}")


def main():
    print("=" * 55)
    print("TERMINATOR 2 - AI PERFORMANCE COMPARISON")
    print("=" * 55)

    original = load_results(ORIGINAL_FILE)
    improved = load_results(IMPROVED_FILE)

    if set(original) != set(improved):
        raise ValueError(
            "The scenario names do not match between CSV files."
        )

    OUTPUT_DIR.mkdir(exist_ok=True)

    scenarios = list(original.keys())

    # Simulation steps
    original_steps = [
        int(original[name]["steps"])
        for name in scenarios
    ]
    improved_steps = [
        int(improved[name]["steps"])
        for name in scenarios
    ]

    # John Connor's remaining health
    original_health = [
        int(original[name]["john_health"])
        for name in scenarios
    ]
    improved_health = [
        int(improved[name]["john_health"])
        for name in scenarios
    ]

    # John survival
    original_survival = [
        int(original[name]["john_survived"])
        for name in scenarios
    ]
    improved_survival = [
        int(improved[name]["john_survived"])
        for name in scenarios
    ]

    # Graph 1
    create_bar_chart(
        scenarios,
        original_steps,
        improved_steps,
        "Original vs Improved T-800 AI: Simulation Steps",
        "Steps to Mission Termination",
        "simulation_steps_comparison.png"
    )

    # Graph 2
    create_bar_chart(
        scenarios,
        original_health,
        improved_health,
        "Original vs Improved T-800 AI: John Connor Health",
        "John Connor Remaining Health",
        "john_health_comparison.png"
    )

    # Graph 3
    create_bar_chart(
        scenarios,
        original_survival,
        improved_survival,
        "Original vs Improved T-800 AI: John Survival",
        "Survival (1 = Yes, 0 = No)",
        "john_survival_comparison.png"
    )

    print("\nCOMPARISON RESULTS")
    print("-" * 75)

    for i, name in enumerate(scenarios):
        print(f"\nScenario: {name}")
        print(
            f"Original: {original_steps[i]} steps, "
            f"John health {original_health[i]}, "
            f"outcome {original[name]['outcome']}"
        )
        print(
            f"Improved: {improved_steps[i]} steps, "
            f"John health {improved_health[i]}, "
            f"outcome {improved[name]['outcome']}"
        )

    original_total = sum(original_steps)
    improved_total = sum(improved_steps)

    original_survivors = sum(original_survival)
    improved_survivors = sum(improved_survival)

    print("\n" + "=" * 55)
    print("FINAL PERFORMANCE SUMMARY")
    print("=" * 55)

    print(f"Scenarios tested: {len(scenarios)}")
    print(f"Original total steps: {original_total}")
    print(f"Improved total steps: {improved_total}")
    print(
        f"Original John survival: "
        f"{original_survivors}/{len(scenarios)}"
    )
    print(
        f"Improved John survival: "
        f"{improved_survivors}/{len(scenarios)}"
    )

    if original_total > 0:
        reduction = (
            (original_total - improved_total)
            / original_total
        ) * 100
        print(
            f"Reduction in total simulation steps: "
            f"{reduction:.2f}%"
        )

    print("\nAll 3 comparison graphs generated successfully!")
    print(f"Saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
