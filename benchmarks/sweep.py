"""Run deterministic parameter sweeps for an illustrative toy system."""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import random
import sys
from collections.abc import Sequence
from pathlib import Path

DEFAULT_PERTURBATIONS = (0.0, 0.25, 0.5, 0.75, 1.0)
RESULT_FIELDS = (
    "perturbation",
    "replicate",
    "seed",
    "steps",
    "grounding",
    "coherence",
    "drift",
)


def _simulate(*, perturbation: float, steps: int, seed: int) -> dict[str, float]:
    """Simulate a bounded state with a reference signal, perturbation, and noise."""
    rng = random.Random(seed)
    reference = 0.5
    state = reference
    start = state
    errors = []
    changes = []

    for _ in range(steps):
        previous = state
        restoring_force = 0.12 * (reference - state)
        perturbation_force = 0.035 * perturbation
        noise = rng.uniform(-0.02, 0.02)
        state = min(1.0, max(0.0, state + restoring_force + perturbation_force + noise))
        errors.append(abs(state - reference))
        changes.append(abs(state - previous))

    return {
        "grounding": 1.0 - sum(errors) / steps,
        "coherence": 1.0 - sum(changes) / steps,
        "drift": abs(state - start),
    }


def run_sweep(
    perturbations: Sequence[float] = DEFAULT_PERTURBATIONS,
    *,
    replicates: int = 3,
    steps: int = 100,
    seed: int = 42,
) -> list[dict[str, int | float]]:
    """Run each perturbation level for each replicate using reproducible seeds."""
    if not perturbations:
        raise ValueError("at least one perturbation level is required")
    if replicates < 1:
        raise ValueError("replicates must be at least 1")
    if steps < 1:
        raise ValueError("steps must be at least 1")
    if seed < 0:
        raise ValueError("seed must be non-negative")
    for level in perturbations:
        if not math.isfinite(level) or not 0.0 <= level <= 1.0:
            raise ValueError("perturbation levels must be finite values from 0 to 1")

    rows = []
    for level in perturbations:
        for replicate in range(replicates):
            run_seed = seed + replicate
            metrics = _simulate(perturbation=level, steps=steps, seed=run_seed)
            rows.append(
                {
                    "perturbation": level,
                    "replicate": replicate,
                    "seed": run_seed,
                    "steps": steps,
                    **metrics,
                }
            )
    return rows


def format_results(rows: Sequence[dict[str, int | float]], output_format: str) -> str:
    """Serialize result rows as CSV or JSON, including a trailing newline."""
    if output_format == "json":
        return json.dumps(rows, indent=2, allow_nan=False) + "\n"
    if output_format == "csv":
        output = io.StringIO(newline="")
        writer = csv.DictWriter(output, fieldnames=RESULT_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue()
    raise ValueError("output format must be 'csv' or 'json'")


def _parse_perturbations(value: str) -> list[float]:
    try:
        levels = [float(item.strip()) for item in value.split(",")]
    except ValueError as error:
        raise argparse.ArgumentTypeError("perturbations must be comma-separated numbers") from error
    if not levels:
        raise argparse.ArgumentTypeError("provide at least one perturbation level")
    if any(not math.isfinite(level) or not 0.0 <= level <= 1.0 for level in levels):
        raise argparse.ArgumentTypeError("perturbation levels must be finite values from 0 to 1")
    return levels


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the illustrative Unus Mundus grounding/coherence/drift sweep."
    )
    parser.add_argument(
        "--perturbations",
        type=_parse_perturbations,
        default=list(DEFAULT_PERTURBATIONS),
        help="comma-separated perturbation levels from 0 to 1",
    )
    parser.add_argument("--replicates", type=int, default=3, help="runs per perturbation level")
    parser.add_argument("--steps", type=int, default=100, help="updates per run")
    parser.add_argument("--seed", type=int, default=42, help="base random seed")
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    parser.add_argument("--output", default="-", help="output path, or '-' for standard output")
    args = parser.parse_args(argv)

    try:
        rows = run_sweep(
            args.perturbations,
            replicates=args.replicates,
            steps=args.steps,
            seed=args.seed,
        )
        output = format_results(rows, args.format)
    except ValueError as error:
        parser.error(str(error))

    if args.output == "-":
        sys.stdout.write(output)
    else:
        try:
            Path(args.output).write_text(output, encoding="utf-8")
        except OSError as error:
            parser.error(f"could not write {args.output}: {error}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
