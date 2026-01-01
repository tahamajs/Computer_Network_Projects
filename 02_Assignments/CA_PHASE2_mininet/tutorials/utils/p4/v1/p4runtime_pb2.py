"""Minimal shim for p4.v1.p4runtime_pb2 used by tutorial scripts.

This implements the protobuf message classes used by switch.py.
"""


class _ElectionId:
    def __init__(self):
        self.high = 0
        self.low = 0


class _Arbitration:
    def __init__(self):
        self.device_id = 0
        self.election_id = _ElectionId()


class StreamMessageRequest:
    def __init__(self):
        self.arbitration = _Arbitration()


class _Index:
    def __init__(self):
        self.index = 0


class _CounterEntry:
    def __init__(self):
        self.counter_id = 0
        self.index = _Index()


class _TableEntry:
    def __init__(self):
        self.table_id = 0
        self.is_default_action = False

    def CopyFrom(self, other):
        self.__dict__.update(other.__dict__)


class _Entity:
    def __init__(self):
        self.table_entry = _TableEntry()
        self.counter_entry = _CounterEntry()
        self.packet_replication_engine_entry = None

    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)


class ReadRequest:
    def __init__(self):
        self.device_id = 0
        self.entities = []

    class _EntityList(list):
        def add(self):
            e = _Entity()
            self.append(e)
            return e

    def __init__(self):
        self.device_id = 0
        self.entities = ReadRequest._EntityList()


class _Update:
    INSERT = 1
    MODIFY = 2
    DELETE = 3

    def __init__(self):
        self.type = 0
        self.entity = _Entity()


class Update:
    INSERT = 1
    MODIFY = 2
    DELETE = 3


class WriteRequest:
    def __init__(self):
        self.device_id = 0
        self.election_id = _ElectionId()
        self._updates = []

    @property
    def updates(self):
        return self

    def add(self):
        u = _Update()
        self._updates.append(u)
        return u


class _Config:
    def __init__(self):
        self.p4info = None
        self.p4_device_config = b''

    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)


class SetForwardingPipelineConfigRequest:
    VERIFY_AND_COMMIT = 1

    def __init__(self):
        self.election_id = _ElectionId()
        self.device_id = 0
        self.config = _Config()
        self.action = 0


class PacketOut:
    def __init__(self):
        self.payload = b''
        self.metadata = []
