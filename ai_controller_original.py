
class T800AIController:
    def __init__(self, guardian, john, enemy):
        self.guardian = guardian
        self.john = john
        self.enemy = enemy
        self.threat_distance = 6
        self.low_energy_threshold = 20

    def calculate_distance(self, agent1, agent2):
        # Manhattan distance between two agents
        return (
            abs(agent1.x - agent2.x)
            + abs(agent1.y - agent2.y)
        )

    def decide(self):
        # Measure distance between enemy and John
        threat_distance = self.calculate_distance(
            self.enemy, self.john
        )

        # Check guardian's remaining energy
        if self.guardian.energy <= self.low_energy_threshold:
            self.guardian.state = "RECOVER"

        # React when enemy approaches John
        elif threat_distance <= self.threat_distance:
            self.guardian.state = "INTERCEPT"

        # Otherwise, stay close to John
        else:
            self.guardian.state = "FOLLOW"

        return self.guardian.state

    def act(self, environment, pathfinder):
        state = self.decide()

        print(f"T-800 AI Decision: {state}")

        if state == "FOLLOW":
            self.guardian.move_towards(
                self.john.x,
                self.john.y,
                environment,
                pathfinder
            )

        elif state == "INTERCEPT":
            self.guardian.move_towards(
                self.enemy.x,
                self.enemy.y,
                environment,
                pathfinder
            )

        elif state == "RECOVER":
            # Recovery costs one turn
            self.guardian.energy = min(
                150,
                self.guardian.energy + 5
            )

            print(
                f"T-800 recovering. Energy: "
                f"{self.guardian.energy}"
            )


if __name__ == "__main__":
    from agents import JohnConnor, T800, T1000
    from environment import Environment
    from pathfinding import AStarPathfinder

    environment = Environment()
    pathfinder = AStarPathfinder(environment)

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(17, 17)

    controller = T800AIController(
        guardian, john, enemy
    )

    print("--- T-800 AI DECISION TEST ---")

    # Test 1: Enemy is far away
    print("\nTest 1 - Enemy far away")
    print("Decision:", controller.decide())

    # Test 2: Enemy approaches John
    enemy.x = 4
    enemy.y = 3

    print("\nTest 2 - Enemy nearby")
    print("Decision:", controller.decide())

    # Test 3: Guardian has low energy
    guardian.energy = 10

    print("\nTest 3 - Guardian low energy")
    print("Decision:", controller.decide())
