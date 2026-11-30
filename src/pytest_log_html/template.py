from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from pytest_log_html.results import TestResults


def fill_html_template(results: TestResults, path: Path) -> None:
    template = Environment(
        loader=FileSystemLoader(Path(__file__).parent / "templates"),
        autoescape=select_autoescape(["html"]),
    ).get_template("log.html")
    path.write_text(template.render(results=results), encoding="utf-8")
