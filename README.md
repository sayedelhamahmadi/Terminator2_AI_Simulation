# Terminator 2 — Autonomous Multi-Agent AI Simulation

**Project:** CPS5002 Artificial Intelligence  
**Developer:** Sayed Elham Ahmadi  
**Language:** Python 3  
**Development Environment:** PyCharm  
**Interface:** Tkinter

## 1. Project Overview

Terminator 2 AI Simulation is a Python-based multi-agent artificial intelligence system inspired by the Terminator 2 scenario.

The simulation contains three autonomous agents:

- **John Connor:** Attempts to survive and reach a safe location.
- **T-800:** Protects John by following, guarding and intercepting threats.
- **T-1000:** Pursues John and attempts to eliminate him.

The agents operate inside a 20 × 20 grid containing obstacles and a designated safe zone.

The project demonstrates autonomous decision-making, A* pathfinding, finite-state AI, collision detection, resource management and agent interaction.

## 2. Main Features

- 20 × 20 grid environment with obstacles.
- Three autonomous agents with different objectives.
- A* pathfinding using the Manhattan-distance heuristic.
- Obstacle avoidance and collision detection.
- Health, energy and combat mechanics.
- AI decision-making based on threats and resources.
- T-800 protective and interception behaviour.
- John Connor survival and evasion behaviour.
- Interactive Tkinter graphical interface.
- Adjustable simulation speed.
- Start, Pause, Next Step and Reset controls.
- Five selectable experiment scenarios.
- Automated experiment logging and CSV results.
- Original-versus-improved AI performance comparison.

## 3. AI Techniques

### A* Pathfinding

A* calculates routes through the grid while avoiding blocked positions.

The Manhattan-distance heuristic is used because agents move horizontally and vertically rather than diagonally.

### T-800 Finite-State AI

The T-800 selects between four main behaviours:

- FOLLOW: Move towards John.
- GUARD: Select a protective position.
- INTERCEPT: Respond to an approaching threat.
- RECOVER: Conserve or recover energy when appropriate.

### John Connor Survival AI

John makes decisions based on enemy distance, energy availability and safety objectives.

Its behaviours include:

- ESCAPE
- EVADE
- RECOVER

### T-1000 Pursuit

The T-1000 uses pathfinding to pursue John's updated position while navigating around obstacles and occupied cells.

## 4. Project Files

| File | Purpose |
|---|---|
| `main.py` | Runs the command-line simulation |
| `environment.py` | Creates the grid, obstacles and safe zone |
| `agents.py` | Defines the agents and movement rules |
| `pathfinding.py` | Implements A* pathfinding |
| `ai_controller.py` | Improved T-800 AI |
| `ai_controller_original.py` | Original T-800 AI baseline |
| `john_ai.py` | John Connor's survival AI |
| `combat.py` | Handles attacks, damage and health |
| `simulation_gui.py` | Tkinter graphical interface |
| `experiments.py` | Runs improved AI experiments |
| `experiments_original.py` | Runs original AI experiments |
| `compare_results.py` | Produces comparison graphs |
| `debug_scenario.py` | Debugging and scenario investigation |

## 5. Installation and Running

Requirements:

- Python 3.12 or compatible Python 3 version.
- Matplotlib for generating experimental graphs.
- Tkinter for the graphical interface.

Install Matplotlib:

```bash
python -m pip install matplotlib
```

Launch the graphical simulation:

```bash
python simulation_gui.py
```

Run the command-line simulation:

```bash
python main.py
```

## 6. Using the GUI

1. Run `simulation_gui.py`.
2. Select a scenario from the dropdown.
3. Adjust the speed slider.
4. Press START to begin the simulation.
5. Press PAUSE to temporarily stop the simulation.
6. Use NEXT STEP to advance one simulation turn.
7. Press RESET to restore the scenario's starting conditions.

The interface displays the grid, agent positions, health, energy, AI states and simulation events.

## 7. Experimental Scenarios

The project evaluates five scenarios:

1. Close threat
2. Distant threat
3. Mid-range threat
4. Low guardian energy
5. Low John energy

Each experiment records the outcome, number of steps, John Connor's survival, remaining health and energy, and other available agent measurements.

## 8. Experimental Comparison

The original and improved T-800 controllers were evaluated using the same current simulation components and five fixed scenarios.

| Measurement | Original AI | Improved AI |
|---|---:|---:|
| Scenarios tested | 5 | 5 |
| John survived | 5/5 | 5/5 |
| Total simulation steps | 145 | 86 |
| Mid-range scenario steps | 46 | 15 |
| Low guardian energy steps | 50 | 22 |

Across these five fixed scenarios, the improved AI reduced the total number of steps to termination by **40.69%**.

Both controllers achieved 100% John survival in this test set. Therefore, the results demonstrate changes in mission outcomes, defensive behaviour and completion time rather than an increase in survival rate.

These results are limited to five deterministic scenarios and should not be treated as proof of general AI performance.

## 9. Reproducing Experiments

Run the original guardian experiments:

```bash
python experiments_original.py
```

Run the improved guardian experiments:

```bash
python experiments.py
```

Create comparison graphs:

```bash
python compare_results.py
```

The comparison script produces three PNG graphs inside `comparison_graphs/`:

- `simulation_steps_comparison.png`
- `john_health_comparison.png`
- `john_survival_comparison.png`

The corresponding data files are:

- `experiment_results_original_rerun.csv`
- `experiment_results_after.csv`

The original-controller rerun uses later versions of the shared simulation components. It is not an exact historical replay of the earlier project.

## 10. Testing and Validation

Testing performed during development included:

- Agent movement and grid boundaries.
- Obstacle and collision avoidance.
- Preventing diagonal movement and jumping.
- A* path validation.
- AI decision-making and behaviour transitions.
- Energy and combat functionality.
- Five scenario experiments.
- GUI Start, Pause, Resume, Next Step, Reset and Speed controls.

The graphical simulation was also launched successfully and produced a completed mid-range threat scenario.

## 11. Limitations and Future Improvements

Current limitations include a fixed-size grid, predefined scenarios, relatively simple T-1000 pursuit behaviour and a limited number of experimental trials.

Possible future improvements include more advanced enemy planning, randomised environments, additional agents, probabilistic decisions and a larger experimental evaluation.

## 12. Conclusion

This project demonstrates a working autonomous multi-agent simulation combining A* search, rule-based decision-making, finite-state behaviours, navigation and combat.

The experimental comparison shows that the improved T-800 controller can reach successful outcomes in fewer simulation steps for selected scenarios, while highlighting the need for broader testing before drawing general conclusions.