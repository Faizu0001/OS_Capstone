# Project Report: Integrated OS Resource Management Simulator

## Objective and design

The application demonstrates four related resource-management concerns in a
single run. A shared JSON scenario is loaded once, validated by the relevant
module, passed through the orchestrator, and converted into text or JSON by a
common reporting layer. Python keeps the algorithms reusable and testable;
the Bash launcher provides a single entry point for demos, the interactive
menu and tests. The sample dataset and execution trace are included.

## Algorithms and measures

CPU scheduling compares FCFS, non-preemptive SJF and Round Robin. It reports
per-process completion, waiting, turnaround and response times, averages and
the Gantt-style timeline. Memory compares first, best and worst fit using
fixed partitions; it reports the number of allocated/failed requests and
internal fragmentation. Banker's algorithm reports whether the snapshot is
safe, a safe sequence when one exists, and processes left unfinished otherwise.
Disk scheduling compares FCFS, SSTF and directional SCAN using total track
movement.

## Sample observations

For the included process workload, non-preemptive SJF gives the lowest average
waiting time among the three compared schedulers; Round Robin shares CPU time
in short quanta, but has a different waiting/response trade-off. Best Fit
allocates all four sample requests with less internal fragmentation than the
other two policies. Banker's algorithm finds a safe ordering for the sample
resource snapshot. SSTF produces the least movement for the sample disk queue,
while SCAN demonstrates directional servicing and endpoint travel. These
results are workload-dependent, not universal claims about the algorithms.

## Testing and reliability

The standard-library unit suite covers scheduling metrics and idle gaps,
allocator placement and failed requests, safe and unsafe Banker states,
empty disk queues and invalid tracks, missing sections, and an end-to-end
simulation. Inputs are explicitly validated and errors are reported to stderr
with a non-zero command status.

## Limitations

Memory uses fixed-size partitions and measures internal rather than external
fragmentation. SJF is non-preemptive. The Banker input represents an
allocation/maximum snapshot rather than a sequence of live resource requests.
SCAN movement counts requests and direction-relevant endpoint travel; when
there are no requests, movement is zero.
