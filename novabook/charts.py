from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ChartSpec:
    chart_type: str
    title: str
    labels: list[str]
    values: list[float]

    def to_dict(self) -> dict[str, object]:
        return {
            "type": "chart",
            "chartType": self.chart_type,
            "title": self.title,
            "labels": self.labels,
            "values": self.values,
        }


def parse_chart(source: str) -> ChartSpec:
    lines = [line.strip() for line in source.strip().splitlines() if line.strip()]
    if not lines:
        raise ValueError("chart cell is empty")

    header = lines[0].split()
    if len(header) < 2 or header[0] != "chart":
        raise ValueError("chart cell must start with: chart <bar|line|scatter>")

    chart_type = header[1]
    if chart_type not in {"bar", "line", "scatter"}:
        raise ValueError(f"unsupported chart type '{chart_type}'")

    title = " ".join(header[2:]) or f"{chart_type.title()} Chart"
    labels: list[str] = []
    values: list[float] = []

    for line in lines[1:]:
        if "," not in line:
            raise ValueError(f"expected 'label,value' row, got '{line}'")
        label, value = [part.strip() for part in line.split(",", 1)]
        labels.append(label)
        values.append(float(value))

    if not labels:
        raise ValueError("chart needs at least one data row")

    return ChartSpec(chart_type=chart_type, title=title, labels=labels, values=values)

