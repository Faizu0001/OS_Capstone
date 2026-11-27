"""Fixed-partition memory allocation comparisons."""

from __future__ import annotations

from typing import Any


def compare_allocators(
    blocks: list[int], requests: list[dict[str, Any]]
) -> dict[str, Any]:
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("memory.blocks must be a non-empty list.")
    if any(type(size) is not int or size <= 0 for size in blocks):
        raise ValueError("Every memory block size must be a positive integer.")
    if not isinstance(requests, list):
        raise ValueError("memory.requests must be a list.")

    normalized = []
    seen = set()
    for request in requests:
        if not isinstance(request, dict):
            raise ValueError("Each memory request must be a JSON object.")
        pid = str(request.get("pid", "")).strip()
        size = request.get("size")
        if not pid or pid in seen:
            raise ValueError("Memory request IDs must be non-empty and unique.")
        if type(size) is not int or size <= 0:
            raise ValueError("Request {} size must be a positive integer.".format(pid))
        seen.add(pid)
        normalized.append({"pid": pid, "size": size})

    result = {}
    for strategy in ("First Fit", "Best Fit", "Worst Fit"):
        free = list(blocks)
        allocations = []
        for request in normalized:
            candidates = [
                (index, size) for index, size in enumerate(free) if size >= request["size"]
            ]
            if not candidates:
                allocations.append(
                    {"pid": request["pid"], "requested": request["size"], "block": None}
                )
                continue
            if strategy == "First Fit":
                index, block_size = candidates[0]
            elif strategy == "Best Fit":
                index, block_size = min(candidates, key=lambda candidate: candidate[1])
            else:
                index, block_size = max(candidates, key=lambda candidate: candidate[1])
            free[index] = 0
            allocations.append(
                {
                    "pid": request["pid"],
                    "requested": request["size"],
                    "block": index,
                    "block_size": block_size,
                    "internal_fragmentation": block_size - request["size"],
                }
            )
        allocated = [item for item in allocations if item["block"] is not None]
        result[strategy] = {
            "allocations": allocations,
            "allocated_count": len(allocated),
            "failed_count": len(allocations) - len(allocated),
            "internal_fragmentation": sum(
                item["internal_fragmentation"] for item in allocated
            ),
            "free_blocks": free,
        }
    return result
