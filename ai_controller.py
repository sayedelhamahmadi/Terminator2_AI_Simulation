
class T800AIController:
    def __init__(self, guardian, john, enemy):
        self.guardian = guardian
        self.john = john
        self.enemy = enemy

        self.threat_distance = 6
        self.critical_distance = 2
        self.low_energy_threshold = 20
        self.max_energy = 150

        self.decision_history = []

    def calculate_distance(self, agent1, agent2):
        return (
            abs(agent1.x - agent2.x)
            + abs(agent1.y - agent2.y)
        )

    def decide(self):
        guardian = self.guardian
        john = self.john
        enemy = self.enemy

        distance_to_enemy = self.calculate_distance(
            enemy, john
        )

        distance_to_john = self.calculate_distance(
            guardian, john
        )

        # If enemy has been defeated, follow John
        if not enemy.is_alive():
            state = "FOLLOW"

        # Immediate danger takes priority
        elif distance_to_enemy <= self.critical_distance:
            state = "INTERCEPT"

        # Recover energy when danger is not immediate
        elif guardian.energy <= self.low_energy_threshold:
            state = "RECOVER"

        # Threat is approaching and guardian is near John
        elif (
            distance_to_enemy <= self.threat_distance
            and distance_to_john <= 2
        ):
            state = "GUARD"

        # Threat is approaching but guardian is too far away
        elif distance_to_enemy <= self.threat_distance:
            state = "INTERCEPT"

        else:
            state = "FOLLOW"

        guardian.state = state

        self.decision_history.append({
            "state": state,
            "threat_distance": distance_to_enemy,
            "guardian_distance": distance_to_john,
            "energy": guardian.energy
        })

        return state

    def find_guard_position(self, environment):
        john = self.john
        enemy = self.enemy

        # Candidate positions adjacent to John
        directions = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0)
        ]

        possible_positions = []

        for dx, dy in directions:
            x = john.x + dx
            y = john.y + dy

            if not environment.is_valid_position(x, y):
                continue

            occupied = False

            for agent in getattr(environment, "agents", []):
                if (
                    agent is not self.guardian
                    and agent.is_alive()
                    and agent.get_position() == (x, y)
                ):
                    occupied = True
                    break

            if not occupied:
                possible_positions.append((x, y))

        if not possible_positions:
            return None

        # Prefer a position close to the threat
        return min(
            possible_positions,
            key=lambda pos: (
                abs(pos[0] - enemy.x)
                + abs(pos[1] - enemy.y)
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
            return self.guardian.move_towards(
                self.enemy.x,
                self.enemy.y,
                environment,
                pathfinder
            )

        elif state == "GUARD":
            target = self.find_guard_position(environment)

            if target is None:
                print("T-800: No available guard position.")
                return False

            if self.guardian.get_position() == target:
                print("T-800: Already guarding position.")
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

    print("=== ADVANCED T-800 AI TESTS ===")

    # Test 1: Enemy far away
    print("\nTest 1: FOLLOW")
    assert controller.decide() == "FOLLOW"
    print("PASS: Guardian follows John")

    # Test 2: Enemy extremely close
    print("\nTest 2: INTERCEPT")
    enemy.x, enemy.y = 3, 3

    assert controller.decide() == "INTERCEPT"
    print("PASS: Guardian intercepts immediate threat")

    # Test 3: Approaching threat
    print("\nTest 3: GUARD")
    enemy.x, enemy.y = 6, 3

    assert controller.decide() == "GUARD"
    print("PASS: Guardian selects protective positioning")

    # Test 4: Low energy
    print("\nTest 4: RECOVER")
    guardian.energy = 10
    enemy.x, enemy.y = 17, 17

    assert controller.decide() == "RECOVER"
    print("PASS: Guardian conserves energy")

    # Test 5: Immediate threat overrides low energy
    print("\nTest 5: Emergency response")
    enemy.x, enemy.y = 3, 3

    assert controller.decide() == "INTERCEPT"
    print("PASS: Guardian prioritises immediate danger")

    # Test 6: Enemy defeated
    print("\nTest 6: Enemy eliminated")
    enemy.health = 0

    assert controller.decide() == "FOLLOW"
    print("PASS: Guardian resumes following John")

    # Test 7: Verify decision logging
    print("\nTest 7: Decision history")

    assert len(controller.decision_history) == 6
    assert all(
        "state" in record
        and "threat_distance" in record
        and "energy" in record
        for record in controller.decision_history
    )

    print("PASS: AI decisions recorded")

    print("\n================================")
    print("ALL 7 ADVANCED AI TESTS PASSED")
    print("================================")
