from unittest import mock

import pytest
from click.testing import CliRunner
from iam_sarif_report.domain import definitions
from iam_sarif_report.entrypoints import cli


@pytest.fixture(name="bus")
def _bus():
    with mock.patch.object(cli.bootstrap, "bootstrap") as bootstrap:
        yield bootstrap.return_value


def invoke(*args):
    runner = CliRunner()
    return runner.invoke(cli.generate_findings_and_report_sarif, [*args, "policy.json"])


def test_defaults(bus):
    result = invoke()
    assert result.exit_code == 0, result.output
    command = bus.put.call_args.args[0]
    assert command.policy_type is definitions.POLICY_TYPES.identity
    assert command.locale is definitions.LOCALES.en


@pytest.mark.parametrize(
    ("option", "value", "attribute", "expected"),
    [
        *[
            ("--policy-type", m.value, "policy_type", m)
            for m in definitions.POLICY_TYPES
        ],
        *[("--locale", m.value, "locale", m) for m in definitions.LOCALES],
        *[
            ("--resource-type", m.value, "resource_type", m)
            for m in definitions.RESOURCE_TYPES
        ],
    ],
)
def test_options_accept_documented_values(bus, option, value, attribute, expected):
    result = invoke(option, value)
    assert result.exit_code == 0, result.output
    command = bus.put.call_args.args[0]
    assert getattr(command, attribute) is expected
