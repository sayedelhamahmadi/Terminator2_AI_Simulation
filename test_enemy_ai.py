
from agents import JohnConnor, T800, T1000
from environment import Environment
from pathfinding import AStarPathfinder


def setup_agents():
    environment = Environment()
    pathfinder = AStarPathfinder(environment)

    john = JohnConnor(2, 2)
    guardian = T800(3, 2)
    enemy = T1000(17, 17)

    environment.agents = [john, guardian, enemy]

    return environment, pathfinder, john, guardian, enemy


def test_search():
    environment, pathfinder, john, guardian, enemy = setup_agents()

    enemy.act(john, guardian, environment, pathfinder)

    assert enemy.state == "SEARCH"
    assert len(enemy.decision_history) == 1

    print("PASS: T-1000 searches when John is far away")


def test_pursuit():
    environment, pathfinder, john, guardian, enemy = setup_agents()

    enemy.x, enemy.y = 7, 2
    guardian.x, guardian.y = 3, 4

    enemy.act(john, guardian, environment, pathfinder)

    assert enemy.state == "PURSUIT"
    assert len(enemy.decision_history) == 1

    print("PASS: T-1000 pursues John when detected")


def test_flank():
    environment, pathfinder, john, guardian, enemy = setup_agents()

    enemy.x, enemy.y = 4, 2
    guardian.x, guardian.y = 3, 2

    enemy.act(john, guardian, environment, pathfinder)

    assert enemy.state == "FLANK"
    assert len(enemy.decision_history) == 1

    print("PASS: T-1000 flanks near the guardian")


def test_no_energy():
    environment, pathfinder, john, guardian, enemy = setup_agents()

    enemy.energy = 0

    result = enemy.act(john, guardian, environment, pathfinder)

    assert result is False
    assert len(enemy.decision_history) == 0

    print("PASS: T-1000 respects energy restrictions")


def test_eliminated():
    environment, pathfinder, john, guardian, enemy = setup_agents()

    enemy.health = 0

    result = enemy.act(john, guardian, environment, pathfinder)

    assert result is False
    assert len(enemy.decision_history) == 0

    print("PASS: Eliminated T-1000 cannot act")


if __name__ == "__main__":
    print("=== T-1000 AI TESTS ===")

    test_search()
    test_pursuit()
    test_flank()
    test_no_energy()
    test_eliminated()

    print("\nALL 5 T-1000 AI TESTS PASSED")
