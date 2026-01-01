"""Minimal shim for p4.config.v1.p4info_pb2 used by tutorial scripts.

This implements MatchField constants used by simple_controller.py.
"""

class MatchField:
    """Match field type constants."""
    UNSPECIFIED = 0
    EXACT = 2
    LPM = 3
    TERNARY = 4
    RANGE = 5
    OPTIONAL = 6
