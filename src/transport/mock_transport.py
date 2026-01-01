from .transport import Transport

class MockTransport(Transport):
    def __init__(self, input_bytes: bytes = b''):
        self.input_buffer = bytearray(input_bytes)
        self.output_buffer = bytearray()

    def open(self):
        pass

    def close(self):
        pass

    def read(self, size: int = 1) -> bytes:
        if not self.input_buffer:
            return b''
        data = self.input_buffer[:size]
        self.input_buffer = self.input_buffer[size:]
        return bytes(data)

    def write(self, data: bytes) -> int:
        self.output_buffer += data
        return len(data)