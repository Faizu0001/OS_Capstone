"""Banker's algorithm safety check."""

from __future__ import annotations

from typing import Any


def check_safety(
    available: list[int],
    allocation: list[list[int]],
    maximum: list[list[int]],
) -> dict[str, Any]:
    if not isinstance(available, list) or not available:
        raise ValueError("banker.available must be a non-empty list.")
    if any(type(value) is not int or value < 0 for value in available):
        raise ValueError("Available resource counts must be non-negative integers.")
    if not isinstance(allocation, list) or not allocation:
        raise ValueError("banker.allocation must contain at least one process.")
    if not isinstance(maximum, list) or len(maximum) != len(allocation):
        raise ValueError("banker.maximum must have one row per allocated process.")
    resource_count = len(available)
    for name, matrix in (("allocation", allocation), ("maximum", maximum)):
        for row in matrix:
            if (
                not isinstance(row, list)
                or len(row) != resource_count
                or any(type(value) is not int or value < 0 for value in row)
            ):
                raise ValueError(
                    "banker.{} must be a rectangular matrix of non-negative integers.".format(
                        name
                    )
                )
    for process_index, (allocated, maximum_row) in enumerate(zip(allocation, maximum)):
        if any(allocated[i] > maximum_row[i] for i in range(resource_count)):
            raise ValueError(
                "Allocation exceeds declared maximum for process P{}.".format(process_index)
            )

    need = [
        [maximum[p][r] - allocation[p][r] for r in range(resource_count)]
        for p in range(len(allocation))
    ]
    work = list(available)
    finished = [False] * len(allocation)
    sequence = []
    progress = True
    while progress:
        progress = False
        for process_index, required in enumerate(need):
            if not finished[process_index] and all(
                required[r] <= work[r] for r in range(resource_count)
            ):
                work = [
                    work[r] + allocation[process_index][r]
                    for r in range(resource_count)
                ]
                finished[process_index] = True
                sequence.append("P{}".format(process_index))
                progress = True
    return {
        "safe": all(finished),
        "safe_sequence": sequence if all(finished) else None,
        "unfinished": [
            "P{}".format(index)
            for index, is_finished in enumerate(finished)
            if not is_finished
        ],
        "need": need,
        "available": available,
    }
