"""
trace_demo.py — Demonstrate MetadataTracer on a real run from the local dev stack.

Usage
-----
After running the demo flow at least once:

    METAFLOW_DEFAULT_METADATA=service \
    METAFLOW_SERVICE_URL=http://localhost:8080 \
    python benchmark/trace_demo.py [<FlowName/RunId>]

If no run ID is given, the latest run of Issue4DemoFlow is used.

This script verifies that MetadataTracer captures all requests for a
complete Run → Steps → Tasks traversal, as specified in Issue #4.
"""
import os
import sys

# Ensure the tracer sees requests going to the configured service
os.environ.setdefault("METAFLOW_DEFAULT_METADATA", "service")
os.environ.setdefault("METAFLOW_SERVICE_URL", "http://localhost:8080")

from metaflow import Flow, Run
from metaflow.metadata_provider.tracer import MetadataTracer


def trace_run(pathspec: str):
    print(f"\n{'='*60}")
    print(f"  Tracing Run → Steps → Tasks for: {pathspec}")
    print(f"{'='*60}\n")

    with MetadataTracer() as tracer:
        run = Run(pathspec)

        # Full traversal: run → steps → tasks (mirrors what an AI agent would do)
        task_count = 0
        successful = 0
        failed = 0

        for step in run:
            for task in step:
                task_count += 1
                if task.successful:
                    successful += 1
                else:
                    failed += 1

    # ------------------------------------------------------------------
    # Print raw call log
    print("  Call log (in order):")
    print(f"  {'#':<4} {'obj_type':<12} {'sub_type':<12} {'depth':>5}  path")
    print("  " + "-" * 54)
    for i, c in enumerate(tracer.calls, 1):
        print(f"  {i:<4} {c['obj_type']:<12} {c['sub_type']:<12} {c['depth']:>5}  {c['path']}")

    print()

    # ------------------------------------------------------------------
    # Summary
    s = tracer.summary()
    print(f"  Summary")
    print(f"  {'─'*40}")
    print(f"  Total get_object() calls : {s['total']}")
    print(f"  Calls by type:")
    for typ, cnt in sorted(s["by_type"].items(), key=lambda x: -x[1]):
        print(f"    {typ:<16} {cnt}")
    print()
    print(f"  Tasks traversed : {task_count}  (successful={successful}, failed={failed})")
    print()

    # ------------------------------------------------------------------
    # Expected call count explanation
    steps_in_run = list(run)
    n_steps = len(steps_in_run)
    print(f"  Call-count breakdown:")
    print(f"    1  (fetch the run itself via run → self)")
    print(f"    1  (fetch all steps via run → step)")
    print(f"    {n_steps}  (fetch tasks for each of the {n_steps} steps)")
    print(f"    ──")
    print(f"    {2 + n_steps}  expected minimum for Run→Steps→Tasks traversal")
    print(f"    {s['total']}  actually recorded")
    print()


def main():
    if len(sys.argv) > 1:
        pathspec = sys.argv[1]
    else:
        # Pick the latest run of the demo flow
        flow = Flow("Issue4DemoFlow")
        latest_run = next(iter(flow))
        pathspec = f"Issue4DemoFlow/{latest_run.id}"
        print(f"No run specified — using latest: {pathspec}")

    trace_run(pathspec)


if __name__ == "__main__":
    main()
