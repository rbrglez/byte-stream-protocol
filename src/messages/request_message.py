from enum import Enum
from typing import Optional

class Operation(Enum):
    READ = 1
    WRITE = 0

class RequestMessage():
    VALID_ADDR_BYTES = (1, 2, 4, 8)
    VALID_DATA_BYTES = (1, 2, 4, 8)
    def __init__(
        self,
        operation : Operation,
        addr : int,
        data : Optional[int],
        addr_bytes : int, 
        data_bytes : int,
        msg_id : int
    ):  
        if addr_bytes not in self.VALID_ADDR_BYTES:
            raise ValueError("addr_bytes doesn't have a valid value")
        if data_bytes not in self.VALID_DATA_BYTES:
            raise ValueError("data_bytes doesn't have a valid value")
        if not(0 <= msg_id <= 255):
            raise ValueError("msg_id must fit in 1 byte")
        if addr.bit_length() > addr_bytes * 8:
            raise ValueError("Address does not fit in addr_bytes")
        if operation == Operation.WRITE:
            if data is None:
                raise ValueError("WRITE requires data")
            if data.bit_length() > data_bytes * 8:
                raise ValueError("Data does not fit in data_bytes")
        else:
            if data is not None:
                raise ValueError("READ must not include data")

        self.operation = operation
        self.msg_id = msg_id
        self.addr = addr
        self.data = data
        self.addr_bytes = addr_bytes
        self.data_bytes = data_bytes

    def encode(self) -> bytes:
        cmd = self._gen_cmd_byte()
        message = \
            cmd + \
            self.msg_id.to_bytes(1, byteorder='little') + \
            self.addr.to_bytes(self.addr_bytes, byteorder = 'little')
        if self.operation == Operation.WRITE:
            message += self.data.to_bytes(self.data_bytes, byteorder = 'little')

        return message

    @classmethod
    def decode(cls, payload: bytes) -> "RequestMessage":
        if len(payload) < 2:
            raise ValueError("Payload too short")

        cmd = payload[0]
        op = (cmd >> 7) & 0x1
        addr_exp = (cmd >> 4) & 0x3
        data_exp = cmd & 0x3

        operation = Operation(op)
        addr_bytes = 1 << addr_exp
        data_bytes = 1 << data_exp

        expected_len = 1 + 1 + addr_bytes + (data_bytes if operation == Operation.WRITE else 0)

        if len(payload) != expected_len:
            raise ValueError("Invalid payload length")

        msg_id = int(payload[1])

        idx = 2
        addr = int.from_bytes(payload[idx:idx+addr_bytes], byteorder='little')
        idx = idx + addr_bytes
        data = None
        if operation == Operation.WRITE:
            data = int.from_bytes(payload[idx:idx+data_bytes], byteorder='little')

        return cls(
            operation = operation,
            addr = addr,
            data = data,
            addr_bytes = addr_bytes,
            data_bytes = data_bytes,
            msg_id = msg_id
        )

    def _gen_cmd_byte(self) -> bytes:
        addr_exp = self.addr_bytes.bit_length() - 1
        data_exp = self.data_bytes.bit_length() - 1
        op = self.operation.value

        cmd_byte = ((op & 0x1) << 7) | ((addr_exp & 0x3) << 4) | (data_exp & 0x3)
        return cmd_byte.to_bytes(1, byteorder='little')