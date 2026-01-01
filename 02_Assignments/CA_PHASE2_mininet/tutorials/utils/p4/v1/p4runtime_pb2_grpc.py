"""Minimal shim for p4.v1.p4runtime_pb2_grpc used by tutorial scripts.

This implements a stub class for P4RuntimeStub used by switch.py.
"""


class P4RuntimeStub:
    """Stub for gRPC P4Runtime service."""

    def __init__(self, channel):
        self.channel = channel

    def StreamChannel(self, request_iterator):
        """Returns an iterator that yields nothing (placeholder)."""
        return iter([])

    def SetForwardingPipelineConfig(self, request):
        """Placeholder for setting pipeline config."""
        pass

    def Write(self, request):
        """Placeholder for write requests."""
        pass

    def Read(self, request):
        """Placeholder for read requests; yields nothing."""
        return iter([])
