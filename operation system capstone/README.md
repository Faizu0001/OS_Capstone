# OS Resource Management Simulator

An integrated, menu-driven Python application with a Bash launcher for comparing
CPU scheduling, fixed-partition memory allocation, Banker's deadlock avoidance,
and disk-head scheduling. One JSON input runs all four modules and produces a
human-readable or machine-readable report.

## Requirements

- Python 3.10 or later; no third-party packages are required.
- Bash for `scripts/run.sh` (Linux, macOS, WSL, or Git Bash). On Windows, use
  `py` commands shown below if Bash is unavailable.

## Run

From the project directory, start the interactive student menu:

```bash
python3 main.py
```

The menu can run the complete sample, list the included test cases, execute
the automated tests, or run a custom JSON input file.
Other commands from the project directory:

```bash
bash scripts/run.sh demo
bash scripts/run.sh menu
bash scripts/run.sh test
bash scripts/run.sh --input config/sample.json --output output/report.txt
python3 main.py --input config/sample.json --format json --output output/report.json
```

Windows PowerShell equivalents:

```powershell
py main.py
py main.py --input config/sample.json
py -m unittest discover -s tests -v
py main.py --input config/sample.json --output output\report.txt
```

If VS Code reports a stale Python path, recreate the workspace environment:

```powershell
py -m venv --clear .venv
```

Then select `.venv\Scripts\python.exe` from the VS Code Python interpreter picker.

To run directly without the menu, provide `--input config/sample.json`.
Reports print to the terminal unless `--output` is supplied. JSON output is
available with `--format json`.

## Input format

See [`config/sample.json`](config/sample.json) for a complete working example.
The top-level keys are `processes`, `quantum`, `memory`, `banker`, and `disk`.
Process arrival times may be zero; bursts, quantum, memory block sizes and
requests must be positive. Disk tracks are inclusive from zero to `max_track`.
Banker's matrices use one row per process and one column per resource type.
Invalid values produce a clear error and a non-zero exit status.

## Modules and data flow

```text
config/sample.json
        |
    main.py
        |
  simulation.py (input validation and orchestration)
    |       |       |       |
 scheduling memory deadlock storage
    \       |       |       /
         reporting.py
              |
       text / JSON report
```

- `scheduling.py`: FCFS, non-preemptive SJF and Round Robin; timeline,
  completion, waiting, turnaround and response times.
- `memory.py`: first/best/worst fit over fixed partitions; successes, failures
  and internal fragmentation.
- `deadlock.py`: Banker's safety sequence, remaining needs and unfinished
  processes for unsafe states.
- `storage.py`: FCFS, SSTF and SCAN with a configurable initial direction;
  service order and total head movement.
- `reporting.py`: labelled comparison tables and interpretation notes.
- `scripts/run.sh`: Bash entry point for demo, menu, tests and custom input.
- `main.py`: menu options for full runs, viewing/running tests and custom input.

## Tests and evidence

Run `python -m unittest discover -s tests -v` (or `bash scripts/run.sh test`).
Tests cover algorithm metrics, idle and empty/boundary cases, invalid input,
safe/unsafe states and full-module integration. [`REPORT.md`](REPORT.md)
summarizes the design and sample observations. [`evidence/sample_output.txt`](evidence/sample_output.txt)
is the captured sample report.
