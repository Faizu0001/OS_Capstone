"""CPU scheduling algorithms and execution metrics."""

from __future__ import annotations

from collections import deque
from typing import Any


def _validate_processes(processes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(processes, list) or not processes:
        raise ValueError("processes must be a non-empty list.")
    normalized = []
    seen = set()
    for index, process in enumerate(processes):
        if not isinstance(process, dict):
            raise ValueError("Each process must be a JSON object.")
        pid = str(process.get("pid", "")).strip()
        arrival = process.get("arrival")
        burst = process.get("burst")
        if not pid or pid in seen:
            raise ValueError("Process IDs must be non-empty and unique.")
        if type(arrival) is not int or arrival < 0:
            raise ValueError("Process {} arrival must be a non-negative integer.".format(pid))
        if type(burst) is not int or burst <= 0:
            raise ValueError("Process {} burst must be a positive integer.".format(pid))
        seen.add(pid)
        normalized.append(
            {"pid": pid, "arrival": arrival, "burst": burst, "order": index}
        )
    return normalized


def _schedule_metrics(
    processes: list[dict[str, Any]], timeline: list[dict[str, Any]]
) -> dict[str, Any]:
    completion = {}
    first_start = {}
    for segment in timeline:
        if segment["pid"] == "IDLE":
            continue
        first_start.setdefault(segment["pid"], segment["start"])
        completion[segment["pid"]] = segment["end"]

    details = []
    for process in processes:
        pid = process["pid"]
        turnaround = completion[pid] - process["arrival"]
        waiting = turnaround - process["burst"]
        response = first_start[pid] - process["arrival"]
        details.append(
            {
                "pid": pid,
                "completion": completion[pid],
                "turnaround": turnaround,
                "waiting": waiting,
                "response": response,
            }
        )
    count = len(details)
    return {
        "timeline": timeline,
        "process_metrics": details,
        "averages": {
            metric: round(sum(item[metric] for item in details) / count, 2)
            for metric in ("waiting", "turnaround", "response")
        },
        "makespan": max(segment["end"] for segment in timeline),
    }


def _append_segment(
    timeline: list[dict[str, Any]], pid: str, start: int, end: int
) -> None:
    if timeline and timeline[-1]["pid"] == pid and timeline[-1]["end"] == start:
        timeline[-1]["end"] = end
    else:
        timeline.append({"pid": pid, "start": start, "end": end})


def _non_preemptive(
    processes: list[dict[str, Any]], shortest_job_first: bool
) -> dict[str, Any]:
    pending = list(processes)
    timeline = []
    now = 0
    while pending:
        available = [item for item in pending if item["arrival"] <= now]
        if not available:
            next_arrival = min(item["arrival"] for item in pending)
            _append_segment(timeline, "IDLE", now, next_arrival)
            now = next_arrival
            available = [item for item in pending if item["arrival"] <= now]
        if shortest_job_first:
            chosen = min(
                available,
                key=lambda item: (item["burst"], item["arrival"], item["order"]),
            )
        else:
            chosen = min(available, key=lambda item: (item["arrival"], item["order"]))
        _append_segment(timeline, chosen["pid"], now, now + chosen["burst"])
        now += chosen["burst"]
        pending.remove(chosen)
    return _schedule_metrics(processes, timeline)


def _round_robin(
    processes: list[dict[str, Any]], quantum: int
) -> dict[str, Any]:
    if type(quantum) is not int or quantum <= 0:
        raise ValueError("quantum must be a positive integer.")
    pending = sorted(processes, key=lambda item: (item["arrival"], item["order"]))
    remaining = {item["pid"]: item["burst"] for item in processes}
    timeline = []
    ready = deque()
    now = 0
    next_process = 0

    while next_process < len(pending) or ready:
        if not ready and next_process < len(pending):
            next_arrival = pending[next_process]["arrival"]
            if now < next_arrival:
                _append_segment(timeline, "IDLE", now, next_arrival)
                now = next_arrival
        while next_process < len(pending) and pending[next_process]["arrival"] <= now:
            ready.append(pending[next_process])
            next_process += 1

        process = ready.popleft()
        run_for = min(quantum, remaining[process["pid"]])
        _append_segment(timeline, process["pid"], now, now + run_for)
        now += run_for
        remaining[process["pid"]] -= run_for

        while next_process < len(pending) and pending[next_process]["arrival"] <= now:
            ready.append(pending[next_process])
            next_process += 1
        if remaining[process["pid"]] > 0:
            ready.append(process)

    return _schedule_metrics(processes, timeline)


def compare_schedulers(
    processes: list[dict[str, Any]], quantum: int
) -> dict[str, Any]:
    validated = _validate_processes(processes)
    return {
        "FCFS": _non_preemptive(validated, shortest_job_first=False),
        "SJF (non-preemptive)": _non_preemptive(validated, shortest_job_first=True),
        "Round Robin (q={})".format(quantum): _round_robin(validated, quantum),
    }
