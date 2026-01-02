from enum import Enum
from typing import Optional

class Operation(Enum):
    READ = 1
    WRITE = 0

class ResponseCode(Enum):
    DECERR = 3
    SLVERR = 2
    EXOKAY = 1
    OKAY = 0

class ResponseMessage():
    VALID_DATA_BYTES = (1, 2, 4, 8)
    def __init__(
        self,
        operation : Operation,
        data : Optional[int],
        resp_code : ResponseCode, 
        data_bytes : int,
        msg_id : int
    ):  
        if data_bytes not in self.VALID_DATA_BYTES:
            raise ValueError("data_bytes doesn't have a valid value")
        if not(0 <= msg_id <= 255):
            raise ValueError("msg_id must fit in 1 byte")
        if operation == Operation.READ:
            if data is None:
                raise ValueError("READ requires data")
            if data.bit_length() > data_bytes * 8:
                raise ValueError("Data does not fit in data_bytes")
        else:
            if data is not None:
                raise ValueError("WRITE must not include data")

        self.operation = operation
        self.msg_id = msg_id
        self.data = data
        self.resp_code = resp_code
        self.data_bytes = data_bytes

    def encode(self) -> bytes:
        stat = self._gen_stat_byte()
        payload = \
            stat + \
            self.msg_id.to_bytes(1, byteorder='little')
        if self.operation == Operation.READ:
            payload += self.data.to_bytes(self.data_bytes, byteorder = 'little')

        return payload

    @classmethod
    def decode(cls, payload: bytes) -> "ResponseMessage":
        if len(payload) < 1:
            raise ValueError("Payload too short")

        stat = payload[0]
        op = (stat >> 7) & 0x1
        resp_code_raw = (stat >> 4) & 0x3
        data_exp = stat & 0x3

        operation = Operation(op)
        resp_code = ResponseCode(resp_code_raw)
        data_bytes = 1 << data_exp

        expected_len = 1 + 1 + (data_bytes if operation == Operation.READ else 0)

        if len(payload) != expected_len:
            raise ValueError("Invalid payload length")

        msg_id = int(payload[1])

        idx = 2
        data = None
        if operation == Operation.READ:
            data = int.from_bytes(payload[idx:idx+data_bytes], byteorder='little')

        return cls(
            operation = operation,
            data = data,
            resp_code = resp_code,
            data_bytes = data_bytes,
            msg_id = msg_id
        )

    def _gen_stat_byte(self) -> bytes:
        data_exp = self.data_bytes.bit_length() - 1

        cmd_byte = ((self.operation.value & 0x1) << 7) | ((self.resp_code.value & 0x3) << 4) | (data_exp & 0x3)
        return cmd_byte.to_bytes(1, byteorder='little')