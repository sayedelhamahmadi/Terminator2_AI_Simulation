
class JohnAIController:
    def __init__(self, john, enemy, safe_zone=(18, 18)):
        self.john = john
        self.enemy = enemy
        self.safe_zone = safe_zone

        self.danger_distance = 5
        self.low_energy_threshold = 20
        self.max_energy = 100

        self.decision_history = []

    def distance(self, position1, position2):
        return (
            abs(position1[0] - position2[0])
            + abs(position1[1] - position2[1])
        )

    def decide(self):
        john_pos = self.john.get_position()
        enemy_pos = self.enemy.get_position()

        threat_distance = self.distance(
            john_pos, enemy_pos
        )

        if self.enemy.is_alive() and (
            threat_distance <= self.danger_distance
        ):
            state = "EVADE"

        elif self.john.energy <= self.low_energy_threshold:
            state = "RECOVER"

        else:
            state = "ESCAPE"

        self.john.state = state

        self.decision_history.append({
            "state": state,
            "threat_distance": threat_distance,
            "energy": self.john.energy
        })

        return state

    def choose_escape_position(self, environment, pathfinder):
        john_pos = self.john.get_position()
        enemy_pos = self.enemy.get_position()

        occupied = pathfinder.get_occupied_positions(
            john_pos
        )

        neighbours = pathfinder.get_neighbours(
            john_pos, occupied
        )

        if not neighbours:
            return None

        # Prefer positions farther from the enemy
        # while still considering distance to safety.
        def score(position):
            distance_from_enemy = self.distance(
                position, enemy_pos
            )

            path_to_safety = pathfinder.find_path(
                position, self.safe_zone
            )

            if path_to_safety:
                safety_cost = len(path_to_safety) - 1
            else:
                safety_cost = 1000

            return (
                distance_from_enemy * 3
                - safety_cost
            )

        return max(neighbours, key=score)

    def act(self, environment, pathfinder):
        if not self.john.is_alive():
            return False

        state = self.decide()

        print(f"John AI Decision: {state}")

        if state == "ESCAPE":
            return self.john.move_towards(
                self.safe_zone[0],
                self.safe_zone[1],
                environment,
                pathfinder
            )

        elif state == "EVADE":
            target = self.choose_escape_position(
                environment, pathfinder
            )

            if target is None:
                print("John cannot find an escape position.")
                return False

            dx = target[0] - self.john.x
            dy = target[1] - self.john.y

            return self.john.move(
                dx, dy, environment
            )

        elif state == "RECOVER":
            self.john.energy = min(
                self.max_energy,
                self.john.energy + 5
            )

            print(
                f"John recovering energy: "
                f"{self.john.energy}"
            )

            return True

        return False


if __name__ == "__main__":
    from agents import JohnConnor, T800, T1000
    from environment import Environment
    from pathfinding import AStarPathfinder

    environment = Environment()
    pathfinder = AStarPathfinder(environment)

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(17, 17)

    environment.agents = [john, guardian, enemy]

    controller = JohnAIController(john, enemy)

    print("=== JOHN CONNOR SURVIVAL AI TESTS ===")

    # Test 1: Enemy far away
    print("\nTest 1: ESCAPE")
    assert controller.decide() == "ESCAPE"
    print("PASS: John chooses safety")

    # Test 2: Enemy nearby
    print("\nTest 2: EVADE")
    enemy.x, enemy.y = 4, 3

    assert controller.decide() == "EVADE"
    print("PASS: John detects danger")

    # Test 3: Low energy, enemy far away
    print("\nTest 3: RECOVER")
    enemy.x, enemy.y = 17, 17
    john.energy = 10

    assert controller.decide() == "RECOVER"
    print("PASS: John conserves energy")

    # Test 4: Immediate danger overrides recovery
    print("\nTest 4: Emergency evasion")
    enemy.x, enemy.y = 2, 4

    assert controller.decide() == "EVADE"
    print("PASS: Danger takes priority")

    # Test 5: Recovery action
    print("\nTest 5: Energy recovery")
    enemy.x, enemy.y = 17, 17

    old_energy = john.energy
    controller.act(environment, pathfinder)

    assert john.energy == old_energy + 5
    print("PASS: Energy successfully restored")

    # Test 6: Choose a valid evasion position
    print("\nTest 6: Evasion movement")

    john.energy = 100
    enemy.x, enemy.y = 2, 4

    old_position = john.get_position()
    old_distance = controller.distance(
        old_position, enemy.get_position()
    )

    result = controller.act(environment, pathfinder)

    new_position = john.get_position()
    new_distance = controller.distance(
        new_position, enemy.get_position()
    )

    assert result is True
    assert new_position != old_position
    assert new_distance > old_distance
    assert environment.is_valid_position(*new_position)

    print("PASS: John moved away from danger")

    # Test 7: Verify decision history
    print("\nTest 7: Decision logging")

    assert len(controller.decision_history) == 6
    assert all(
        "state" in record
        and "threat_distance" in record
        and "energy" in record
        for record in controller.decision_history
    )

    print("PASS: Decisions recorded")

    print("\n================================")
    print("ALL 7 JOHN AI TESTS PASSED")
    print("================================")
