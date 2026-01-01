"""Minimal shim for p4.tmp.p4config_pb2 used by tutorial scripts.

This implements a tiny `P4DeviceConfig` message-like class with the
fields and `SerializeToString()` used by `p4runtime_lib`.
"""

class P4DeviceConfig(object):
    def __init__(self):
        # device_data should be bytes
        self.device_data = b''
        # provide the reassign flag used by some utilities
        self.reassign = False

    def SerializeToString(self):
        # Return device_data bytes; this mirrors the behaviour expected
        # by SetForwardingPipelineConfig which stores the serialized
        # device config in p4_device_config field.
        if isinstance(self.device_data, str):
            return self.device_data.encode('utf-8')
        return self.device_data

    # Allow assignment of device_data as in the original code
    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)
