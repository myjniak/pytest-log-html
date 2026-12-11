import pytest

from pytest_log_html._internal.report import generate_html_report


def test_report_capture_is_limited_to_each_phase(tmp_path):
    reports = [
        pytest.TestReport(
            nodeid="test_example",
            location=("test_example.py", 0, "test_example"),
            keywords={},
            outcome="passed",
            longrepr=None,
            when="setup",
            sections=[
                ("Captured stdout setup", "setup stdout\n"),
                ("Captured stderr setup", "setup stderr\n"),
                ("Captured log setup", "setup log"),
            ],
            duration=0,
            start=0,
            stop=0,
        ),
        pytest.TestReport(
            nodeid="test_example",
            location=("test_example.py", 0, "test_example"),
            keywords={},
            outcome="passed",
            longrepr=None,
            when="call",
            sections=[
                ("Captured stdout setup", "setup stdout\n"),
                ("Captured stderr setup", "setup stderr\n"),
                ("Captured log setup", "setup log"),
                ("Captured stdout call", "call stdout\n"),
                ("Captured stderr call", "call stderr\n"),
                ("Captured log call", "call log"),
            ],
            duration=0,
            start=0,
            stop=0,
        ),
    ]
    report_path = tmp_path / "report.html"

    generate_html_report(reports, report_path)

    html = report_path.read_text(encoding="utf-8")
    call_section = html.split("<h2>Test (passed)</h2>", maxsplit=1)[1].split(
        "</section>", maxsplit=1
    )[0]
    assert "call stdout" in call_section
    assert "call stderr" in call_section
    assert "call log" in call_section
    assert "setup stdout" not in call_section
    assert "setup stderr" not in call_section
    assert "setup log" not in call_section
