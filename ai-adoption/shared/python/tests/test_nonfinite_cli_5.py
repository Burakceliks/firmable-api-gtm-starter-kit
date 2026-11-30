from pathlib import Path
import pytest

from firmable_client.budget import CreditBudget
from firmable_client.cli import main
from firmable_client.recipe import Recipe


def _dummy_recipe() -> Recipe:
    return Recipe(
        name="dummy",
        title="Dummy",
        description="Dummy recipe for CLI validation tests",
        load_config=lambda raw: raw,
        read_input=lambda path: [],
        plan=lambda rows, cfg: [],
        run=lambda ctx: {},
        csv_columns=lambda: [],
        csv_rows=lambda out: [],
        render=lambda res: "",
    )


@pytest.mark.parametrize("bad_val", [float("nan"), float("inf"), float("-inf")])
def test_credit_budget_rejects_non_finite_limit(bad_val):
    with pytest.raises(ValueError, match="finite"):
        CreditBudget(bad_val)


@pytest.mark.parametrize("flag,val", [
    ("--max-credits", "nan"),
    ("--max-credits", "inf"),
    ("--max-credits", "-inf"),
    ("--timeout", "nan"),
    ("--timeout", "inf"),
    ("--timeout", "-inf"),
])
def test_cli_rejects_non_finite_max_credits_and_timeout(tmp_path: Path, capsys, flag: str, val: str):
    cfg = tmp_path / "cfg.json"
    cfg.write_text("{}", encoding="utf-8")
    inp = tmp_path / "in.csv"
    inp.write_text("domain\nacme.example\n", encoding="utf-8")

    rc = main(_dummy_recipe(), ["--input", str(inp), "--config", str(cfg), "--out", str(tmp_path / "out"), f"{flag}={val}"])
    assert rc == 2
    assert "error:" in capsys.readouterr().err
