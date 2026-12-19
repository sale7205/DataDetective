import pytest
from engine import reconcile

SAMPLE = {"left": "id,amount\na,3.20", "right": "id,amount\na,3.10"}


def benchmark():
    left = "id,amount\n" + "".join(f"{i},0.10\n" for i in range(10000))
    right = left.replace("\n5,0.10\n", "\n5,1.10\n")
    result = reconcile(left + "5,0.20\nrefund,-3.00\n", right + "other,2.00\n")
    assert (
        result["delta"] == "-5.80"
        and result["balanced"]
        and len(result["exceptions"]) == 3
    )
    assert result["exceptions"][0]["left_rows"] == 2
    return dict(rows=20003, **result)


def test_precision():
    assert reconcile("id,amount\na,0.1\na,0.2", "id,amount\na,0.3")["delta"] == "0.00"


def test_invalid():
    with pytest.raises(ValueError):
        reconcile("id,amount\na,NaN", SAMPLE["right"])
