"""Local shim package 'p4' for tutorial utilities.

This package provides a minimal `p4.tmp.p4config_pb2` module so the
tutorial `p4runtime_lib` code can run without requiring the full P4
protobuf toolchain in the container. It's intentionally small and only
implements the parts used by the scripts (P4DeviceConfig serialization).
"""

__all__ = ["tmp"]
