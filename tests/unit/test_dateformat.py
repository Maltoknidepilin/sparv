"""Exercise date conversion directly, without running a Sparv workflow."""
from sparv.modules.dateformat.dateformat import _formatter


class Attribute:
    annotation_name = "text"

    def __init__(self, values):
        self.values = values

    def read(self):
        return iter(self.values)

    def create_empty_attribute(self):
        return [None] * len(self.values)

    def write(self, values):
        self.values = list(values)


def test_years_and_estimated_periods_cover_whole_years():
    source = Attribute(["1818", "1998/2002", "2020/2026", ""])
    start, end = Attribute([]), Attribute([])
    _formatter(source, None, start, end, "%Y/%Y|%Y", "%Y%m%d", "/", None, None)
    assert start.values == ["18180101", "19980101", "20200101", None]
    assert end.values == ["18181231", "20021231", "20261231", None]
    _formatter(source, None, start, end, "%Y/%Y|%Y", "%H%M%S", "/", None, None)
    assert start.values == ["000000", "000000", "000000", None]
    assert end.values == ["235959", "235959", "235959", None]
