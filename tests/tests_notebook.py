from tqdm.notebook import tqdm as tqdm_notebook


def test_notebook_disabled_description():
    """Test that set_description works for disabled tqdm_notebook"""
    with tqdm_notebook(1, disable=True) as t:
        t.set_description("description")


def test_notebook_total_update():
    """Test that the widget's `max` follows `total` changes (#688)"""
    with tqdm_notebook(total=10, display=False) as t:
        _, pbar, _ = t.container.children
        assert pbar.max == 10
        t.total = 20
        t.refresh()
        assert pbar.max == 20
        t.reset(total=30)
        assert pbar.max == 30


def test_notebook_total_later_known():
    """Test that an unknown-total widget becomes a regular bar when `total` is set"""
    with tqdm_notebook(display=False) as t:
        _, pbar, _ = t.container.children
        assert pbar.bar_style == 'info'
        assert pbar.layout.width == "20px"
        t.total = 5
        t.refresh()
        assert pbar.max == 5
        assert pbar.bar_style == ''
        assert pbar.layout.width is None
