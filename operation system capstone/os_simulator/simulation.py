"""Input validation and orchestration for all resource-management modules."""

from __future__ import annotations

from typing import Any

from os_simulator.deadlock import check_safety
from os_simulator.memory import compare_allocators
from os_simulator.scheduling import compare_schedulers
from os_simulator.storage import compare_disk_schedulers


def run_simulation(config: dict[str, Any]) -> dict[str, Any]:
    required = {"processes", "quantum", "memory", "banker", "disk"}
    missing = required.difference(config)
    if missing:
        raise ValueError("Missing input sections: {}.".format(", ".join(sorted(missing))))
    for section in ("memory", "banker", "disk"):
        if not isinstance(config[section], dict):
            raise ValueError("{} must be a JSON object.".format(section))

    memory = config["memory"]
    banker = config["banker"]
    disk = config["disk"]
    return {
        "scheduling": compare_schedulers(config["processes"], config["quantum"]),
        "memory": compare_allocators(memory.get("blocks"), memory.get("requests")),
        "deadlock": check_safety(
            banker.get("available"), banker.get("allocation"), banker.get("maximum")
        ),
        "storage": compare_disk_schedulers(
            disk.get("max_track"),
            disk.get("head"),
            disk.get("requests"),
            disk.get("direction"),
        ),
    }
