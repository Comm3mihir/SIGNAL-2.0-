from datetime import date, timedelta
import pytest
from backend.observatory.statistics import Study, Price, analyze


def test_walk_forward():
    rows = [
        Price(day=date(2020, 1, 1) + timedelta(days=i), value=100 + i, benchmark=50 + i)
        for i in range(40)
    ]
    body = Study(observations=rows, event=rows[34].day)
    before = analyze(body)
    assert before["validation"]["mae"]["last"] == 1
    rows[37].value = 300
    after = analyze(body)
    assert before["post"] != after["post"]
    assert (
        before["validation"] == after["validation"]
        and before["simulation"] == after["simulation"]
    )
    with pytest.raises(ValueError):
        Study(observations=rows[::-1], event=body.event)
