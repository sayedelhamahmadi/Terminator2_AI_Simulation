
class CombatSystem:
    def __init__(self):
        self.attack_range = 1
        self.guardian_damage = 30
        self.enemy_damage = 20

    def calculate_distance(self, agent1, agent2):
        # Manhattan distance between two agents
        return (
            abs(agent1.x - agent2.x)
            + abs(agent1.y - agent2.y)
        )

    def can_attack(self, attacker, target):
        # Both agents must be alive and adjacent
        distance = self.calculate_distance(attacker, target)

        return (
            attacker.is_alive()
            and target.is_alive()
            and distance <= self.attack_range
        )

    def attack(self, attacker, target, damage):
        if not self.can_attack(attacker, target):
            print(
                f"{attacker.name} cannot attack "
                f"{target.name}: out of range or inactive."
            )
            return False

        # Prevent health from becoming negative
        target.health = max(0, target.health - damage)

        print(
            f"{attacker.name} attacked {target.name} "
            f"for {damage} damage!"
        )
        print(f"{target.name} remaining health: {target.health}")

        if not target.is_alive():
            print(f"{target.name} has been eliminated!")

        return True


if __name__ == "__main__":
    from agents import JohnConnor, T800, T1000

    combat = CombatSystem()

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(4, 2)

    print("--- COMBAT SYSTEM TESTS ---")

    # Test 1: Guardian attacks nearby enemy
    print("\nTest 1 - Guardian attacks enemy")
    combat.attack(
        guardian,
        enemy,
        combat.guardian_damage
    )

    # Test 2: Enemy attacks John from a distance
    print("\nTest 2 - Enemy attacks John from a distance")
    combat.attack(
        enemy,
        john,
        combat.enemy_damage
    )

    # Test 3: Enemy moves closer and attacks John
    print("\nTest 3 - Enemy attacks nearby John")
    enemy.x = 2
    enemy.y = 3

    combat.attack(
        enemy,
        john,
        combat.enemy_damage
    )

    print("\n--- FINAL HEALTH ---")
    print("John:", john.health)
    print("T-800:", guardian.health)
    print("T-1000:", enemy.health)
