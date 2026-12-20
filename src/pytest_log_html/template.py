# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
from datetime import UTC, datetime, timedelta
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from ._internal.results import TestResults


def format_duration(seconds: float) -> str:
    td = timedelta(seconds=seconds)
    total_seconds = td.total_seconds()

    hours, remainder = divmod(total_seconds, 3600)
    minutes, remainder = divmod(remainder, 60)

    return f"{int(hours)}:{int(minutes):02}:{remainder:06.3f}"


def format_datetime(seconds: float) -> str:
    date_time = datetime.fromtimestamp(seconds, tz=UTC).astimezone()
    return date_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def fill_html_template(results: TestResults, path: Path) -> None:
    env = Environment(
        loader=FileSystemLoader(Path(__file__).parent / "templates"),
        autoescape=select_autoescape(["html"]),
    )
    env.filters["format_duration"] = format_duration
    env.filters["format_datetime"] = format_datetime
    template = env.get_template("log.html")
    path.write_text(template.render(results=results), encoding="utf-8")
