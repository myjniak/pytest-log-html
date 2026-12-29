# Changelog

## 0.4.0
- Add Log Level slider to filter out logs based on level
- Fix Start/End timestamps for Test Cases and Test Suites
- Hide Test Case phase if it contains 0 logs

## 0.3.0
- Refactored code to reduce file count
- Tighten CICD checks (ruff, uv lock check)
- FIX: crashing when parent steps do not have logs, but child steps do
- Simplified test case status evaluation
- Massive performance boost

## 0.2.1
- Remove redundant "Logs" block
- Fix README.md to work with PyPi
- Animate toggling ℹ️ button
- Change Setup / Call / Teardown icons

## 0.2.0
- Store section metadata in report (Start, End, Status)
- Metadata togglable with ℹ️ button
- Animate icons to indicate toggled state

## 0.1.0
- Use `pytest --html log.html` to generate html report
- Use `@pytest_log_html.report.step` decorator to nest logs in html subsections