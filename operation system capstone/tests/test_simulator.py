import unittest

from os_simulator.deadlock import check_safety
from os_simulator.memory import compare_allocators
from os_simulator.scheduling import compare_schedulers
from os_simulator.simulation import run_simulation
from os_simulator.storage import compare_disk_schedulers


class SchedulingTests(unittest.TestCase):
    def test_metrics_and_idle_gap(self):
        result = compare_schedulers(
            [{"pid": "A", "arrival": 2, "burst": 3}], quantum=1
        )
        fcfs = result["FCFS"]
        self.assertEqual(fcfs["timeline"], [
            {"pid": "IDLE", "start": 0, "end": 2},
            {"pid": "A", "start": 2, "end": 5},
        ])
        self.assertEqual(fcfs["averages"], {
            "waiting": 0.0, "turnaround": 3.0, "response": 0.0
        })

    def test_invalid_burst_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "burst"):
            compare_schedulers([{"pid": "A", "arrival": 0, "burst": 0}], 1)


class MemoryTests(unittest.TestCase):
    def test_fit_strategies_choose_expected_partitions(self):
        result = compare_allocators(
            [100, 500, 200], [{"pid": "A", "size": 90}, {"pid": "B", "size": 190}]
        )
        self.assertEqual(
            [item["block"] for item in result["First Fit"]["allocations"]], [0, 1]
        )
        self.assertEqual(
            [item["block"] for item in result["Best Fit"]["allocations"]], [0, 2]
        )

    def test_oversized_request_fails_cleanly(self):
        result = compare_allocators([10], [{"pid": "A", "size": 11}])
        self.assertEqual(result["First Fit"]["failed_count"], 1)


class DeadlockTests(unittest.TestCase):
    def test_safe_and_unsafe_states(self):
        safe = check_safety([1], [[0], [1]], [[1], [1]])
        unsafe = check_safety([0], [[0], [0]], [[1], [1]])
        self.assertTrue(safe["safe"])
        self.assertEqual(safe["safe_sequence"], ["P0", "P1"])
        self.assertFalse(unsafe["safe"])
        self.assertEqual(unsafe["unfinished"], ["P0", "P1"])


class StorageTests(unittest.TestCase):
    def test_empty_request_list_has_zero_movement(self):
        result = compare_disk_schedulers(199, 53, [], "right")
        self.assertTrue(
            all(item["total_head_movement"] == 0 for item in result.values())
        )

    def test_scan_services_request_at_initial_head_first(self):
        result = compare_disk_schedulers(10, 5, [5, 2, 8], "left")
        self.assertEqual(result["SCAN (left)"]["service_order"], [5, 2, 0, 8])

    def test_invalid_track_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "within disk bounds"):
            compare_disk_schedulers(10, 5, [11], "left")


class IntegrationTests(unittest.TestCase):
    def test_complete_configuration_runs_all_modules(self):
        config = {
            "processes": [{"pid": "A", "arrival": 0, "burst": 2}],
            "quantum": 1,
            "memory": {"blocks": [4], "requests": [{"pid": "A", "size": 3}]},
            "banker": {
                "available": [1], "allocation": [[0]], "maximum": [[1]]
            },
            "disk": {
                "max_track": 9, "head": 5, "direction": "left", "requests": [2]
            },
        }
        result = run_simulation(config)
        self.assertEqual(
            set(result), {"scheduling", "memory", "deadlock", "storage"}
        )
        self.assertTrue(result["deadlock"]["safe"])

    def test_missing_section_is_reported(self):
        with self.assertRaisesRegex(ValueError, "Missing input sections"):
            run_simulation({})

if __name__ == "__main__":
    unittest.main()
