
import tkinter as tk
from tkinter import ttk
from contextlib import redirect_stdout
import io

from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


SCENARIOS = {
    "Close Threat": {
        "john": (2, 2),
        "guardian": (3, 2),
        "enemy": (4, 2),
        "john_energy": 100,
        "guardian_energy": 150
    },
    "Distant Threat": {
        "john": (2, 2),
        "guardian": (3, 2),
        "enemy": (17, 17),
        "john_energy": 100,
        "guardian_energy": 150
    },
    "Mid-Range Threat": {
        "john": (2, 2),
        "guardian": (3, 2),
        "enemy": (9, 8),
        "john_energy": 100,
        "guardian_energy": 150
    },
    "Low Guardian Energy": {
        "john": (2, 2),
        "guardian": (3, 2),
        "enemy": (17, 17),
        "john_energy": 100,
        "guardian_energy": 10
    },
    "Low John Energy": {
        "john": (2, 2),
        "guardian": (3, 2),
        "enemy": (17, 17),
        "john_energy": 10,
        "guardian_energy": 150
    }
}


class SimulationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Terminator 2 - AI Simulation")
        self.root.geometry("1150x830")
        self.root.minsize(1000, 750)
        self.root.configure(bg="#111827")

        self.cell_size = 25
        self.max_steps = 60
        self.running = False
        self.finished = False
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
        self.root.protocol(
            "WM_DELETE_WINDOW", self.close_window
        )

    def create_interface(self):
        tk.Label(
            self.root,
            text="TERMINATOR 2 - AI SIMULATION",
            font=("Consolas", 21, "bold"),
            fg="#22d3ee",
            bg="#111827"
        ).pack(pady=(12, 3))

        tk.Label(
            self.root,
            text="Autonomous Multi-Agent Artificial Intelligence",
            font=("Consolas", 10),
            fg="#cbd5e1",
            bg="#111827"
        ).pack(pady=(0, 12))

        # Scenario and speed controls
        settings = tk.Frame(
            self.root, bg="#111827"
        )
        settings.pack(fill="x", padx=25, pady=5)

        tk.Label(
            settings,
            text="SCENARIO:",
            fg="#22d3ee",
            bg="#111827",
            font=("Consolas", 11, "bold")
        ).pack(side="left", padx=5)

        self.scenario_var = tk.StringVar(
            value="Close Threat"
        )

        self.scenario_box = ttk.Combobox(
            settings,
            textvariable=self.scenario_var,
            values=list(SCENARIOS.keys()),
            state="readonly",
            width=24
        )
        self.scenario_box.pack(
            side="left", padx=8
        )
        self.scenario_box.bind(
            "<<ComboboxSelected>>",
            self.change_scenario
        )

        tk.Label(
            settings,
            text="SPEED:",
            fg="#22d3ee",
            bg="#111827",
            font=("Consolas", 11, "bold")
        ).pack(side="left", padx=(30, 5))

        self.speed_var = tk.IntVar(value=5)

        self.speed_slider = tk.Scale(
            settings,
            from_=1,
            to=10,
            orient="horizontal",
            variable=self.speed_var,
            fg="white",
            bg="#111827",
            highlightthickness=0,
            troughcolor="#374151",
            length=190
        )
        self.speed_slider.pack(side="left")

        tk.Label(
            settings,
            text="Slow                       Fast",
            fg="#94a3b8",
            bg="#111827",
            font=("Consolas", 8)
        ).pack(side="left", padx=10)

        # Main content
        main_frame = tk.Frame(
            self.root, bg="#111827"
        )
        main_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        left_frame = tk.Frame(
            main_frame, bg="#111827"
        )
        left_frame.pack(
            side="left",
            anchor="n",
            padx=(0, 18)
        )

        self.canvas = tk.Canvas(
            left_frame,
            width=500,
            height=500,
            bg="#111827",
            highlightthickness=0
        )
        self.canvas.pack()

        tk.Label(
            left_frame,
            text=(
                "J = John Connor     G = T-800\n"
                "T = T-1000          # = Obstacle\n"
                "S = Safe Zone"
            ),
            fg="#cbd5e1",
            bg="#111827",
            font=("Consolas", 10),
            justify="left"
        ).pack(pady=12)

        right_frame = tk.Frame(
            main_frame, bg="#111827"
        )
        right_frame.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.step_label = tk.Label(
            right_frame,
            text="STEP: 0 / 60",
            fg="#facc15",
            bg="#111827",
            font=("Consolas", 15, "bold")
        )
        self.step_label.pack(anchor="w", pady=4)

        self.status_label = tk.Label(
            right_frame,
            text="READY",
            fg="#22c55e",
            bg="#111827",
            font=("Consolas", 12, "bold")
        )
        self.status_label.pack(anchor="w", pady=5)

        # Agent status cards
        self.agent_labels = {}

        for name, color in [
            ("John Connor", "#60a5fa"),
            ("T-800", "#4ade80"),
            ("T-1000", "#f87171")
        ]:
            frame = tk.LabelFrame(
                right_frame,
                text=name,
                fg=color,
                bg="#1f2937",
                font=("Consolas", 11, "bold"),
                padx=10,
                pady=6
            )
            frame.pack(fill="x", pady=5)

            label = tk.Label(
                frame,
                text="",
                fg="white",
                bg="#1f2937",
                font=("Consolas", 10),
                justify="left",
                anchor="w"
            )
            label.pack(fill="x")

            self.agent_labels[name] = label

        tk.Label(
            right_frame,
            text="AI EVENT LOG",
            fg="#22d3ee",
            bg="#111827",
            font=("Consolas", 11, "bold")
        ).pack(anchor="w", pady=(10, 4))

        log_frame = tk.Frame(right_frame)
        log_frame.pack(
            fill="both", expand=True
        )

        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side="right", fill="y")

        self.log_text = tk.Text(
            log_frame,
            height=10,
            fg="#e2e8f0",
            bg="#020617",
            font=("Consolas", 9),
            wrap="word",
            yscrollcommand=scrollbar.set
        )
        self.log_text.pack(
            side="left",
            fill="both",
            expand=True
        )
        scrollbar.config(
            command=self.log_text.yview
        )

        # Simulation controls
        buttons = tk.Frame(
            self.root, bg="#111827"
        )
        buttons.pack(pady=12)

        button_data = [
            ("START", self.start_simulation, "#15803d"),
            ("PAUSE", self.pause_simulation, "#b45309"),
            ("NEXT STEP", self.manual_step, "#1d4ed8"),
            ("RESET", self.reset_simulation, "#b91c1c")
        ]

        for title, command, color in button_data:
            tk.Button(
                buttons,
                text=title,
                command=command,
                font=("Consolas", 11, "bold"),
                fg="white",
                bg=color,
                activeforeground="white",
                width=14,
                relief="flat",
                pady=8
            ).pack(side="left", padx=7)

    def log(self, message):
        self.log_text.insert(
            tk.END, message + "\n"
        )
        self.log_text.see(tk.END)

    def change_scenario(self, event=None):
        self.reset_simulation()

    def get_delay(self):
        speed = self.speed_var.get()
        return max(60, 1100 - speed * 100)

    def reset_simulation(self):
        self.pause_simulation()

        config = SCENARIOS[
            self.scenario_var.get()
        ]

        self.environment = Environment()
        self.pathfinder = AStarPathfinder(
            self.environment
        )
        self.combat = CombatSystem()

        self.john = JohnConnor(
            *config["john"]
        )
        self.guardian = T800(
            *config["guardian"]
        )
        self.enemy = T1000(
            *config["enemy"]
        )

        self.john.energy = config["john_energy"]
        self.guardian.energy = config["guardian_energy"]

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
        self.running = False

        self.log_text.delete("1.0", tk.END)

        self.log("=" * 35)
        self.log("TERMINATOR 2 - AI SIMULATION")
        self.log("=" * 35)
        self.log(
            f"Scenario: {self.scenario_var.get()}"
        )
        self.log("Simulation ready.")

        self.status_label.config(
            text="READY",
            fg="#22c55e"
        )

        self.update_display()

    def draw_map(self):
        self.canvas.delete("all")

        grid = [
            row.copy()
            for row in self.environment.grid
        ]

        for agent, symbol in [
            (self.john, "J"),
            (self.guardian, "G"),
            (self.enemy, "T")
        ]:
            if agent.is_alive():
                x, y = agent.get_position()

                if self.environment.is_valid_position(x, y):
                    grid[y][x] = symbol

        for y, row in enumerate(grid):
            for x, symbol in enumerate(row):
                size = self.cell_size

                x1 = x * size
                y1 = y * size
                x2 = x1 + size
                y2 = y1 + size

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=self.colors.get(
                        symbol, "#1f2937"
                    ),
                    outline="#374151"
                )

                if symbol in ("J", "G", "T", "S"):
                    self.canvas.create_text(
                        x1 + size / 2,
                        y1 + size / 2,
                        text=symbol,
                        fill="white",
                        font=("Consolas", 11, "bold")
                    )

    def update_display(self):
        self.draw_map()

        self.step_label.config(
            text=(
                f"STEP: {self.step_count} "
                f"/ {self.max_steps}"
            )
        )

        for agent in [
            self.john, self.guardian, self.enemy
        ]:
            text = (
                f"Position: {agent.get_position()}\n"
                f"Health: {agent.health}\n"
                f"Energy: {agent.energy}\n"
                f"AI State: {agent.state}"
            )

            self.agent_labels[
                agent.name
            ].config(text=text)

    def finish_simulation(self, outcome):
        self.pause_simulation()
        self.finished = True

        if outcome == "JOHN ELIMINATED":
            color = "#f87171"
        elif outcome == "TIME LIMIT REACHED":
            color = "#facc15"
        else:
            color = "#22c55e"

        self.status_label.config(
            text=outcome, fg=color
        )

        self.log("\n" + "=" * 35)
        self.log(f"MISSION RESULT: {outcome}")
        self.log(
            f"Steps completed: {self.step_count}"
        )
        self.log(
            f"John remaining health: {self.john.health}"
        )
        self.log("=" * 35)

    def next_step(self):
        if self.finished:
            return

        if self.step_count >= self.max_steps:
            self.finish_simulation(
                "TIME LIMIT REACHED"
            )
            return

        self.step_count += 1
        self.log(f"\n--- STEP {self.step_count} ---")

        # Capture output from existing AI methods
        # so the GUI records movements and decisions.
        output = io.StringIO()

        outcome = None

        with redirect_stdout(output):
            self.john_ai.act(
                self.environment, self.pathfinder
            )

            if self.john.get_position() == (18, 18):
                outcome = "JOHN REACHED SAFETY"

            if outcome is None:
                if self.enemy.is_alive():
                    self.enemy.state = "PURSUIT"

                    self.enemy.move_towards(
                        self.john.x,
                        self.john.y,
                        self.environment,
                        self.pathfinder
                    )

                self.guardian_ai.act(
                    self.environment,
                    self.pathfinder
                )

                if self.combat.can_attack(
                    self.guardian, self.enemy
                ):
                    self.combat.attack(
                        self.guardian,
                        self.enemy,
                        self.combat.guardian_damage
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

        captured = output.getvalue().strip()

        if captured:
            self.log(captured)

        self.log(
            f"John AI: {self.john.state} | "
            f"T-800 AI: {self.guardian.state}"
        )

        self.update_display()

        if outcome is not None:
            self.finish_simulation(outcome)
        elif not self.john.is_alive():
            self.finish_simulation(
                "JOHN ELIMINATED"
            )
        elif not self.enemy.is_alive():
            self.finish_simulation(
                "T-1000 ELIMINATED"
            )
        elif self.step_count >= self.max_steps:
            self.finish_simulation(
                "TIME LIMIT REACHED"
            )

    def manual_step(self):
        # A manual step pauses automatic playback
        # to avoid two overlapping step requests.
        self.pause_simulation()
        self.next_step()

    def automatic_step(self):
        self.after_id = None

        if not self.running or self.finished:
            return

        self.next_step()

        if self.running and not self.finished:
            self.after_id = self.root.after(
                self.get_delay(),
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
            self.get_delay(),
            self.automatic_step
        )

    def pause_simulation(self):
        self.running = False

        if self.after_id is not None:
            self.root.after_cancel(
                self.after_id
            )
            self.after_id = None

        if (
            hasattr(self, "finished")
            and not self.finished
        ):
            self.status_label.config(
                text="PAUSED",
                fg="#facc15"
            )

    def close_window(self):
        self.pause_simulation()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = SimulationGUI(root)
    root.mainloop()
