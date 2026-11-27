"""Human-readable report generation."""

from __future__ import annotations

from typing import Any


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    rendered = [[str(value) for value in row] for row in [headers] + rows]
    widths = [
        max(len(row[column]) for row in rendered)
        for column in range(len(headers))
    ]
    lines = [
        " | ".join(value.ljust(widths[index]) for index, value in enumerate(row))
        for row in rendered[:1]
    ]
    lines.append("-+-".join("-" * width for width in widths))
    lines.extend(
        " | ".join(value.ljust(widths[index]) for index, value in enumerate(row))
        for row in rendered[1:]
    )
    return "\n".join(lines)


def _render_scheduling(data: dict[str, Any]) -> list[str]:
    schedule_rows = []
    for name, schedule in data.items():
        segments = " ".join(
            "{}[{}-{}]".format(segment["pid"], segment["start"], segment["end"])
            for segment in schedule["timeline"]
        )
        averages = schedule["averages"]
        schedule_rows.append(
            [
                name,
                averages["waiting"],
                averages["turnaround"],
                averages["response"],
                segments,
            ]
        )
    return [
        "1. CPU SCHEDULING (lower average times are better)",
        _table(
            ["Algorithm", "Avg wait", "Avg turnaround", "Avg response", "Timeline"],
            schedule_rows,
        ),
    ]


def _render_memory(data: dict[str, Any]) -> list[str]:
    memory_rows = [
        [
            name,
            allocation["allocated_count"],
            allocation["failed_count"],
            allocation["internal_fragmentation"],
        ]
        for name, allocation in data.items()
    ]
    return [
        "2. FIXED-PARTITION MEMORY (higher allocation count; lower waste)",
        _table(
            ["Strategy", "Allocated", "Failed", "Internal fragmentation"],
            memory_rows,
        ),
    ]


def _render_deadlock(data: dict[str, Any]) -> list[str]:
    state = "SAFE" if data["safe"] else "UNSAFE"
    sequence = (
        " -> ".join(data["safe_sequence"] or [])
        if data["safe"]
        else "none; unfinished: {}".format(", ".join(data["unfinished"]))
    )
    return [
        "3. DEADLOCK AVOIDANCE (Banker's safety check)",
        "State: {} | Safe sequence: {}".format(state, sequence),
    ]


def _render_storage(data: dict[str, Any]) -> list[str]:
    return [
        "4. DISK SCHEDULING (lower head movement is better)",
        _table(
            ["Algorithm", "Service order", "Total movement"],
            [
                [
                    name,
                    " -> ".join(str(track) for track in item["service_order"])
                    or "(no requests)",
                    item["total_head_movement"],
                ]
                for name, item in data.items()
            ],
        ),
    ]


MODULE_RENDERERS = {
    "scheduling": _render_scheduling,
    "memory": _render_memory,
    "deadlock": _render_deadlock,
    "storage": _render_storage,
}


def render_report(result: dict[str, Any]) -> str:
    sections = ("scheduling", "memory", "deadlock", "storage")
    lines = [
        "OS RESOURCE MANAGEMENT SIMULATOR",
        "=" * 34,
        "",
    ]
    for section in sections:
        lines.extend(MODULE_RENDERERS[section](result[section]))
        lines.append("")
    lines.extend(
        [
            "Interpretation: scheduling results depend on arrival/burst patterns; "
            "memory fit policies trade placement against fragmentation; "
            "Banker's safety is a snapshot, and disk movement depends on request order."
        ]
    )
    return "\n".join(lines) + "\n"
