from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RegressionResult:
    points: list[dict[str, float]]
    slope: float
    intercept: float
    r2: float

    def to_dict(self) -> dict[str, object]:
        return {
            "type": "ml-regression",
            "title": "Linear Regression",
            "points": self.points,
            "slope": self.slope,
            "intercept": self.intercept,
            "r2": self.r2,
        }


def parse_regression(source: str) -> RegressionResult:
    lines = [line.strip() for line in source.strip().splitlines() if line.strip()]
    if not lines or lines[0] != "ml regression":
        raise ValueError("ML cell must start with: ml regression")

    points: list[dict[str, float]] = []
    for line in lines[1:]:
        if "," not in line:
            raise ValueError(f"expected 'x,y' row, got '{line}'")
        x_text, y_text = [part.strip() for part in line.split(",", 1)]
        points.append({"x": float(x_text), "y": float(y_text)})

    if len(points) < 2:
        raise ValueError("regression needs at least two points")

    xs = [point["x"] for point in points]
    ys = [point["y"] for point in points]
    x_mean = sum(xs) / len(xs)
    y_mean = sum(ys) / len(ys)

    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    denominator = sum((x - x_mean) ** 2 for x in xs)
    if denominator == 0:
        raise ValueError("regression x values must not all be identical")

    slope = numerator / denominator
    intercept = y_mean - slope * x_mean

    total = sum((y - y_mean) ** 2 for y in ys)
    residual = sum((y - (slope * x + intercept)) ** 2 for x, y in zip(xs, ys))
    r2 = 1.0 if total == 0 else 1 - residual / total

    return RegressionResult(points=points, slope=slope, intercept=intercept, r2=r2)

