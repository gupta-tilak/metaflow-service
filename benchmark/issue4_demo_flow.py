"""
Demo flow for Issue #4 — used to generate real Run → Steps → Tasks data
on the local dev stack so the MetadataTracer has something to trace.

The flow has multiple steps so that a single run produces a meaningful
object hierarchy:
  1 run  +  N steps  +  N tasks  =  1 + N + N get_object calls
when traversed by the client.

Run against the local dev stack (no S3 needed — uses local datastore):
    METAFLOW_DEFAULT_METADATA=service \
    METAFLOW_SERVICE_URL=http://localhost:8080 \
    python benchmark/issue4_demo_flow.py run
"""
from metaflow import FlowSpec, step


class Issue4DemoFlow(FlowSpec):
    """
    A simple multi-step flow that generates real data to trace against.
    Steps: start → process_a, process_b, process_c → join → end
    """

    @step
    def start(self):
        self.message = "Starting Issue4DemoFlow"
        print(f"[start] {self.message}")
        self.next(self.process_a, self.process_b, self.process_c)

    @step
    def process_a(self):
        self.result = "result from process_a"
        print(f"[process_a] {self.result}")
        self.next(self.join)

    @step
    def process_b(self):
        self.result = "result from process_b"
        print(f"[process_b] {self.result}")
        self.next(self.join)

    @step
    def process_c(self):
        self.result = "result from process_c"
        print(f"[process_c] {self.result}")
        self.next(self.join)

    @step
    def join(self, inputs):
        results = [i.result for i in inputs]
        self.all_results = results
        print(f"[join] collected: {results}")
        self.next(self.end)

    @step
    def end(self):
        print(f"[end] Flow complete. Results: {self.all_results}")


if __name__ == "__main__":
    Issue4DemoFlow()
