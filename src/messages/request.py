from enum import Enum
from typing import Optional

class Operation(Enum):
    READ = 1
    WRITE = 0

class Request():
    def __init__(
        self, 
        addr_bytes : int, 
        data_bytes : int, 
    ):  
        valid_values = [1, 2, 4, 8]
        if not(addr_bytes in valid_values):
            raise ValueError("addr_bytes doesn't have a valid value")
        self.addr_bytes = addr_bytes
        if not(data_bytes in valid_values):
            raise ValueError("data_bytes doesn't have a valid value")
        self.data_bytes = data_bytes

    def encode(self, operation : Operation, msg_id : int, addr : int, data : Optional[int] = None) -> bytes:
        if operation == Operation.WRITE:
            if data is None:
                raise ValueError("Write request must contain data")
            if data.bit_length() > self.data_bytes * 8:
                raise ValueError("Data does not fit in data_bytes")

        if operation == Operation.READ and data is not None:
            raise ValueError("Read request must not contain data")

        if addr.bit_length() > self.addr_bytes * 8:
            raise ValueError("Address does not fit in addr_bytes")

        if msg_id > 255:
            raise ValueError("msg_id must fit in 1 byte")

        cmd = self._gen_cmd_byte(operation)
        #cmd = b'\xFF'
        message = \
            cmd + \
            msg_id.to_bytes(1, byteorder='little') + \
            addr.to_bytes(self.addr_bytes, byteorder = 'little')
        if operation == Operation.WRITE:
            message += data.to_bytes(self.data_bytes, byteorder = 'little')

        return message


    def decode(self, payload: bytes):
        ...

    def _gen_cmd_byte(self, operation : Operation) -> bytes:
        addr_exp = self.addr_bytes.bit_length() - 1
        data_exp = self.data_bytes.bit_length() - 1
        op = operation.value

        cmd_byte = ((op & 0x1) << 7) | ((addr_exp & 0x3) << 4) | (data_exp & 0x3)
        return cmd_byte.to_bytes(1, byteorder='little')