
class T800AIController:
    def __init__(self, guardian, john, enemy):
        self.guardian = guardian
        self.john = john
        self.enemy = enemy

        # Improved threat detection
        self.critical_distance = 2
        self.intercept_distance = 10
        self.alert_distance = 14

        self.low_energy_threshold = 20
        self.max_energy = 150

        self.decision_history = []

    def calculate_distance(self, agent1, agent2):
        return (
            abs(agent1.x - agent2.x)
            + abs(agent1.y - agent2.y)
        )

    def decide(self):
        threat_distance = self.calculate_distance(
            self.enemy, self.john
        )

        guardian_distance = self.calculate_distance(
            self.guardian, self.john
        )

        # No threat when the enemy is eliminated
        if not self.enemy.is_alive():
            state = "FOLLOW"

        # Immediate threats override energy recovery
        elif threat_distance <= self.critical_distance:
            state = "INTERCEPT"

        # Recover only when danger is not approaching
        elif (
            self.guardian.energy <= self.low_energy_threshold
            and threat_distance > self.intercept_distance
        ):
            state = "RECOVER"

        # Proactively intercept approaching threats
        elif threat_distance <= self.intercept_distance:
            state = "INTERCEPT"

        # Defensive positioning before interception
        elif (
            threat_distance <= self.alert_distance
            and guardian_distance <= 2
        ):
            state = "GUARD"

        # Otherwise follow John
        else:
            state = "FOLLOW"

        self.guardian.state = state

        self.decision_history.append({
            "state": state,
            "threat_distance": threat_distance,
            "guardian_distance": guardian_distance,
            "energy": self.guardian.energy
        })

        return state

    def find_guard_position(self, environment):
        directions = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0)
        ]

        possible_positions = []

        for dx, dy in directions:
            x = self.john.x + dx
            y = self.john.y + dy

            if not environment.is_valid_position(x, y):
                continue

            occupied = any(
                agent is not self.guardian
                and agent.is_alive()
                and agent.get_position() == (x, y)
                for agent in getattr(
                    environment, "agents", []
                )
            )

            if not occupied:
                possible_positions.append((x, y))

        if not possible_positions:
            return None

        # Prefer a position facing the approaching threat
        return min(
            possible_positions,
            key=lambda position: (
                abs(position[0] - self.enemy.x)
                + abs(position[1] - self.enemy.y)
            )
        )

    def act(self, environment, pathfinder):
        if not self.guardian.is_alive():
            return False

        state = self.decide()

        print(f"T-800 AI Decision: {state}")

        if state == "FOLLOW":
            return self.guardian.move_towards(
                self.john.x,
                self.john.y,
                environment,
                pathfinder
            )

        elif state == "INTERCEPT":
            print("T-800: Intercepting approaching threat!")

            return self.guardian.move_towards(
                self.enemy.x,
                self.enemy.y,
                environment,
                pathfinder
            )

        elif state == "GUARD":
            target = self.find_guard_position(
                environment
            )

            if target is None:
                print("T-800: No available guard position.")
                return False

            if self.guardian.get_position() == target:
                print("T-800: Holding defensive position.")
                return False

            return self.guardian.move_towards(
                target[0],
                target[1],
                environment,
                pathfinder
            )

        elif state == "RECOVER":
            self.guardian.energy = min(
                self.max_energy,
                self.guardian.energy + 5
            )

            print(
                f"T-800 recovering energy: "
                f"{self.guardian.energy}"
            )

            return True

        return False


if __name__ == "__main__":
    from agents import JohnConnor, T800, T1000
    from environment import Environment

    environment = Environment()

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(17, 17)

    environment.agents = [john, guardian, enemy]

    controller = T800AIController(
        guardian, john, enemy
    )

    print("=== PROACTIVE GUARDIAN AI TESTS ===")

    # Test 1: Distant enemy
    print("\nTest 1: FOLLOW")
    assert controller.decide() == "FOLLOW"
    print("PASS: Guardian follows John")

    # Test 2: Immediate threat
    print("\nTest 2: Emergency INTERCEPT")
    enemy.x, enemy.y = 3, 3

    assert controller.decide() == "INTERCEPT"
    print("PASS: Immediate threat intercepted")

    # Test 3: Alert distance
    print("\nTest 3: GUARD")
    enemy.x, enemy.y = 12, 3

    assert controller.decide() == "GUARD"
    print("PASS: Guardian prepares defensive position")

    # Test 4: Proactive interception
    print("\nTest 4: Early INTERCEPT")
    enemy.x, enemy.y = 9, 3

    assert controller.decide() == "INTERCEPT"
    print("PASS: Threat detected early")

    # Test 5: Recovery
    print("\nTest 5: RECOVER")
    guardian.energy = 10
    enemy.x, enemy.y = 17, 17

    assert controller.decide() == "RECOVER"
    print("PASS: Energy recovery prioritised")

    # Test 6: Danger overrides low energy
    print("\nTest 6: Emergency priority")
    enemy.x, enemy.y = 9, 3

    assert controller.decide() == "INTERCEPT"
    print("PASS: Threat overrides recovery")

    # Test 7: Defeated enemy
    print("\nTest 7: Enemy eliminated")
    enemy.health = 0

    assert controller.decide() == "FOLLOW"
    print("PASS: Guardian resumes following John")

    # Test 8: Decision logging
    print("\nTest 8: Decision history")

    assert len(controller.decision_history) == 7
    assert all(
        "state" in record
        and "threat_distance" in record
        and "energy" in record
        for record in controller.decision_history
    )

    print("PASS: Decisions recorded correctly")

    print("\n================================")
    print("ALL 8 PROACTIVE AI TESTS PASSED")
    print("================================")
