
import tkinter as tk
from tkinter import ttk

from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


class SimulationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Terminator 2 - AI Simulation")
        self.root.geometry("1100x780")
        self.root.minsize(950, 700)
        self.root.configure(bg="#111827")

        self.cell_size = 25
        self.max_steps = 60
        self.delay = 350
        self.running = False
        self.after_id = None

        self.colors = {
            ".": "#1f2937",
            "#": "#64748b",
            "S": "#15803d",
            "J": "#2563eb",
            "G": "#22c55e",
            "T": "#dc2626"
        }

        self.create_interface()
        self.reset_simulation()

    def create_interface(self):
        title = tk.Label(
            self.root,
            text="TERMINATOR 2 - AI SIMULATION",
            font=("Consolas", 20, "bold"),
            fg="#22d3ee",
            bg="#111827"
        )
        title.pack(pady=(15, 4))

        subtitle = tk.Label(
            self.root,
            text="Autonomous Multi-Agent Artificial Intelligence",
            font=("Consolas", 10),
            fg="#cbd5e1",
            bg="#111827"
        )
        subtitle.pack(pady=(0, 12))

        main_frame = tk.Frame(
            self.root, bg="#111827"
        )
        main_frame.pack(
            fill="both", expand=True, padx=15
        )

        # Left side - simulation map
        left_frame = tk.Frame(
            main_frame, bg="#111827"
        )
        left_frame.pack(
            side="left", anchor="n", padx=(0, 15)
        )

        self.canvas = tk.Canvas(
            left_frame,
            width=500,
            height=500,
            bg="#111827",
            highlightthickness=0
        )
        self.canvas.pack()

        legend = tk.Label(
            left_frame,
            text=(
                "J = John    G = T-800    T = T-1000\n"
                "# = Obstacle    S = Safe Zone"
            ),
            font=("Consolas", 10),
            fg="white",
            bg="#111827",
            justify="left"
        )
        legend.pack(pady=10)

        # Right side - dashboard
        right_frame = tk.Frame(
            main_frame, bg="#111827"
        )
        right_frame.pack(
            side="left", fill="both", expand=True
        )

        self.step_label = tk.Label(
            right_frame,
            text="STEP: 0 / 60",
            font=("Consolas", 15, "bold"),
            fg="#facc15",
            bg="#111827"
        )
        self.step_label.pack(anchor="w", pady=5)

        self.status_label = tk.Label(
            right_frame,
            text="READY",
            font=("Consolas", 12, "bold"),
            fg="#22c55e",
            bg="#111827",
            wraplength=440
        )
        self.status_label.pack(anchor="w", pady=5)

        self.agent_labels = {}

        for name, color in [
            ("John Connor", "#60a5fa"),
            ("T-800", "#4ade80"),
            ("T-1000", "#f87171")
        ]:
            frame = tk.LabelFrame(
                right_frame,
                text=name,
                font=("Consolas", 11, "bold"),
                fg=color,
                bg="#1f2937",
                padx=10,
                pady=7
            )
            frame.pack(fill="x", pady=5)

            label = tk.Label(
                frame,
                text="",
                font=("Consolas", 10),
                fg="white",
                bg="#1f2937",
                justify="left",
                anchor="w"
            )
            label.pack(fill="x")

            self.agent_labels[name] = label

        # Event log
        log_label = tk.Label(
            right_frame,
            text="SIMULATION EVENT LOG",
            font=("Consolas", 11, "bold"),
            fg="#22d3ee",
            bg="#111827"
        )
        log_label.pack(anchor="w", pady=(12, 4))

        log_frame = tk.Frame(right_frame)
        log_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side="right", fill="y")

        self.log_text = tk.Text(
            log_frame,
            height=9,
            bg="#020617",
            fg="#e2e8f0",
            font=("Consolas", 9),
            wrap="word",
            yscrollcommand=scrollbar.set
        )
        self.log_text.pack(
            side="left", fill="both", expand=True
        )

        scrollbar.config(command=self.log_text.yview)

        # Buttons
        button_frame = tk.Frame(
            self.root, bg="#111827"
        )
        button_frame.pack(pady=15)

        buttons = [
            ("START", self.start_simulation, "#15803d"),
            ("PAUSE", self.pause_simulation, "#b45309"),
            ("NEXT STEP", self.next_step, "#1d4ed8"),
            ("RESET", self.reset_simulation, "#b91c1c")
        ]

        for text, command, color in buttons:
            button = tk.Button(
                button_frame,
                text=text,
                command=command,
                font=("Consolas", 11, "bold"),
                fg="white",
                bg=color,
                activeforeground="white",
                width=13,
                relief="flat",
                padx=8,
                pady=8
            )
            button.pack(side="left", padx=7)

    def log(self, message):
        self.log_text.insert(
            tk.END, message + "\n"
        )
        self.log_text.see(tk.END)

    def reset_simulation(self):
        self.pause_simulation()

        self.environment = Environment()
        self.pathfinder = AStarPathfinder(
            self.environment
        )
        self.combat = CombatSystem()

        self.john = JohnConnor(2, 2)
        self.guardian = T800(3, 2)
        self.enemy = T1000(17, 17)

        self.environment.agents = [
            self.john,
            self.guardian,
            self.enemy
        ]

        self.john_ai = JohnAIController(
            self.john, self.enemy
        )
        self.guardian_ai = T800AIController(
            self.guardian,
            self.john,
            self.enemy
        )

        self.step_count = 0
        self.finished = False

        self.log_text.delete("1.0", tk.END)
        self.log("Simulation initialised.")
        self.log("John must reach safety or survive.")
        self.log("T-800 must protect John.")
        self.log("T-1000 is pursuing John.")

        self.status_label.config(
            text="READY", fg="#22c55e"
        )
        self.update_display()

    def draw_map(self):
        self.canvas.delete("all")

        grid = [
            row.copy()
            for row in self.environment.grid
        ]

        agents = [
            (self.john, "J"),
            (self.guardian, "G"),
            (self.enemy, "T")
        ]

        for agent, symbol in agents:
            if agent.is_alive():
                grid[agent.y][agent.x] = symbol

        for y, row in enumerate(grid):
            for x, symbol in enumerate(row):
                x1 = x * self.cell_size
                y1 = y * self.cell_size

                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                color = self.colors.get(
                    symbol, "#1f2937"
                )

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline="#374151"
                )

                if symbol in ("J", "G", "T", "S"):
                    self.canvas.create_text(
                        x1 + self.cell_size / 2,
                        y1 + self.cell_size / 2,
                        text=symbol,
                        fill="white",
                        font=("Consolas", 11, "bold")
                    )

    def update_display(self):
        self.draw_map()

        self.step_label.config(
            text=f"STEP: {self.step_count} / {self.max_steps}"
        )

        for agent in [
            self.john,
            self.guardian,
            self.enemy
        ]:
            text = (
                f"Position: {agent.get_position()}\n"
                f"Health: {agent.health}\n"
                f"Energy: {agent.energy}\n"
                f"AI State: {agent.state}"
            )

            self.agent_labels[agent.name].config(
                text=text
            )

    def finish_simulation(self, result):
        self.pause_simulation()
        self.finished = True

        self.status_label.config(
            text=result,
            fg="#facc15"
        )

        self.log("=" * 35)
        self.log(f"MISSION RESULT: {result}")
        self.log(f"Steps completed: {self.step_count}")
        self.log("=" * 35)

    def next_step(self):
        if self.finished:
            return

        if self.step_count >= self.max_steps:
            self.finish_simulation("TIME LIMIT REACHED")
            return

        self.step_count += 1
        self.log(f"\n--- STEP {self.step_count} ---")

        # John makes his AI decision
        self.john_ai.act(
            self.environment,
            self.pathfinder
        )

        self.log(f"John decision: {self.john.state}")
        self.log(f"John position: {self.john.get_position()}")

        if self.john.get_position() == (18, 18):
            self.update_display()
            self.finish_simulation("JOHN REACHED SAFETY")
            return

        # T-1000 pursues John
        if self.enemy.is_alive():
            self.enemy.state = "PURSUIT"

            self.enemy.move_towards(
                self.john.x,
                self.john.y,
                self.environment,
                self.pathfinder
            )

            self.log(
                f"T-1000 position: "
                f"{self.enemy.get_position()}"
            )

        # T-800 chooses its protective action
        self.guardian_ai.act(
            self.environment,
            self.pathfinder
        )

        self.log(
            f"T-800 decision: {self.guardian.state}"
        )

        # Combat
        if self.combat.can_attack(
            self.guardian, self.enemy
        ):
            self.combat.attack(
                self.guardian,
                self.enemy,
                self.combat.guardian_damage
            )

            self.log(
                f"T-800 attacked T-1000! "
                f"Enemy health: {self.enemy.health}"
            )

        if (
            self.enemy.is_alive()
            and self.combat.can_attack(
                self.enemy, self.john
            )
        ):
            self.combat.attack(
                self.enemy,
                self.john,
                self.combat.enemy_damage
            )

            self.log(
                f"T-1000 attacked John! "
                f"John health: {self.john.health}"
            )

        self.update_display()

        if not self.john.is_alive():
            self.finish_simulation("JOHN ELIMINATED")
            return

        if not self.enemy.is_alive():
            self.finish_simulation("T-1000 ELIMINATED")
            return

        if self.step_count >= self.max_steps:
            self.finish_simulation("TIME LIMIT REACHED")

    def automatic_step(self):
        self.after_id = None

        if not self.running or self.finished:
            return

        self.next_step()

        if self.running and not self.finished:
            self.after_id = self.root.after(
                self.delay,
                self.automatic_step
            )

    def start_simulation(self):
        if self.running or self.finished:
            return

        self.running = True
        self.status_label.config(
            text="SIMULATION RUNNING",
            fg="#22c55e"
        )

        self.after_id = self.root.after(
            self.delay,
            self.automatic_step
        )

    def pause_simulation(self):
        self.running = False

        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        if hasattr(self, "finished") and not self.finished:
            self.status_label.config(
                text="PAUSED",
                fg="#facc15"
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = SimulationGUI(root)
    root.mainloop()
