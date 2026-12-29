from search.evaluator.pareto import Objective, pareto_frontier


def test_simple_frontier():
    results = {
        "a": {"loss": 1.0, "speed": 10.0},
        "b": {"loss": 2.0, "speed": 20.0},
        "c": {"loss": 1.5, "speed": 5.0},
    }
    objs = [Objective("loss", "min"), Objective("speed", "max")]
    frontier = set(pareto_frontier(results, objs))
    assert "a" in frontier
    assert "b" in frontier
    assert "c" not in frontier
