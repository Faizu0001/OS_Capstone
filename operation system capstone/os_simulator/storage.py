"""Disk head scheduling comparisons."""

from __future__ import annotations

from typing import Any


def compare_disk_schedulers(
    max_track: int, head: int, requests: list[int], direction: str
) -> dict[str, Any]:
    if type(max_track) is not int or max_track < 0:
        raise ValueError("disk.max_track must be a non-negative integer.")
    if type(head) is not int or not 0 <= head <= max_track:
        raise ValueError("disk.head must be between 0 and max_track.")
    if not isinstance(requests, list) or any(
        type(track) is not int or not 0 <= track <= max_track for track in requests
    ):
        raise ValueError("disk.requests must contain track numbers within disk bounds.")
    if direction not in ("left", "right"):
        raise ValueError("disk.direction must be 'left' or 'right'.")

    def result(order: list[int]) -> dict[str, Any]:
        position = head
        movement = 0
        for track in order:
            movement += abs(track - position)
            position = track
        return {"service_order": order, "total_head_movement": movement}

    fcfs_order = list(requests)
    remaining = list(enumerate(requests))
    position = head
    sstf_order = []
    while remaining:
        selected = min(remaining, key=lambda item: (abs(item[1] - position), item[0]))
        remaining.remove(selected)
        position = selected[1]
        sstf_order.append(position)

    left = sorted(track for track in requests if track < head)
    at_head = [track for track in requests if track == head]
    right = sorted(track for track in requests if track > head)
    if direction == "right":
        scan_order = (
            at_head
            + right
            + ([max_track] if left and head != max_track else [])
            + list(reversed(left))
        )
    else:
        scan_order = (
            at_head
            + list(reversed(left))
            + ([0] if right and head != 0 else [])
            + right
        )

    return {
        "FCFS": result(fcfs_order),
        "SSTF": result(sstf_order),
        "SCAN ({})".format(direction): result(scan_order),
    }
