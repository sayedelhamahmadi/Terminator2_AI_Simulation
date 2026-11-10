
from environment import Environment
from agents import JohnConnor, T800, T1000
from pathfinding import AStarPathfinder
from ai_controller import T800AIController
from john_ai import JohnAIController
from combat import CombatSystem


def main():
    print("=" * 50)
    print("MID-RANGE THREAT - AI DIAGNOSTIC TEST")
    print("=" * 50)

    environment = Environment()
    pathfinder = AStarPathfinder(environment)
    combat = CombatSystem()

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(9, 8)

    environment.agents = [john, guardian, enemy]

    john_ai = JohnAIController(john, enemy)
    guardian_ai = T800AIController(
        guardian, john, enemy
    )

    for step in range(1, 61):
        print(f"\n========== STEP {step} ==========")

        print("BEFORE MOVEMENT")
        print("John:", john.get_position())
        print("T-800:", guardian.get_position())
        print("T-1000:", enemy.get_position())

        john_ai.act(environment, pathfinder)

        if john.get_position() == (18, 18):
            print("\nMISSION SUCCESS: JOHN ESCAPED")
            break

        if enemy.is_alive():
            enemy.move_towards(
                john.x, john.y,
                environment, pathfinder
            )

        guardian_ai.act(environment, pathfinder)

        print("\nCOMBAT")
        if combat.can_attack(guardian, enemy):
            combat.attack(
                guardian,
                enemy,
                combat.guardian_damage
            )

        if enemy.is_alive() and combat.can_attack(
            enemy, john
        ):
            combat.attack(
                enemy,
                john,
                combat.enemy_damage
            )

        print("\nAFTER MOVEMENT")
        print("John:", john.get_position())
        print("T-800:", guardian.get_position())
        print("T-1000:", enemy.get_position())
        print("John health:", john.health)
        print("T-1000 health:", enemy.health)
        print("John AI:", john.state)
        print("T-800 AI:", guardian.state)

        if not john.is_alive():
            print("\nMISSION FAILED: JOHN ELIMINATED")
            break

        if not enemy.is_alive():
            print("\nMISSION SUCCESS: ENEMY ELIMINATED")
            break

    print("\n========== FINAL RESULTS ==========")
    print("Steps:", step)
    print("John health:", john.health)
    print("Guardian health:", guardian.health)
    print("Enemy health:", enemy.health)

    print("\nT-800 decision history:")
    for index, decision in enumerate(
        guardian_ai.decision_history, 1
    ):
        print(
            f"Step {index}: {decision['state']} "
            f"| Threat distance: "
            f"{decision['threat_distance']} "
            f"| Energy: {decision['energy']}"
        )


if __name__ == "__main__":
    main()
