import json
from pathlib import Path

import pytest

DASHBOARDS = sorted(Path(__file__).parent.parent.joinpath("templates").glob("*.json"))


@pytest.mark.parametrize("path", DASHBOARDS, ids=lambda p: p.name)
def test_dashboard_defines_datasource_variable_for_provisioning(path):
    # File provisioning ignores __inputs, so ${DS_POSTGRES} must resolve through a dashboard variable.
    text = path.read_text()
    if "${DS_POSTGRES}" not in text:
        pytest.skip("dashboard does not use ${DS_POSTGRES}")

    variables = {v["name"]: v for v in json.loads(text)["templating"]["list"]}

    assert variables["DS_POSTGRES"]["type"] == "datasource"
    assert variables["DS_POSTGRES"]["query"] == "grafana-postgresql-datasource"
