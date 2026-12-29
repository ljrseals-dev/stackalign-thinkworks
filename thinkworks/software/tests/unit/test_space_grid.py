from search.space.grid import enumerate_grid


def test_grid_has_cells():
    g = enumerate_grid()
    assert g.n_total > 0
    assert g.n_realizable > 0
    assert g.n_realizable <= g.n_total
