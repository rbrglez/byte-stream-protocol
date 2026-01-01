from .transport import Transport

class MockTransport(Transport):
    """A mock transport that can be connected to another MockTransport."""
    def __init__(self):
        self.input_buffer = bytearray()
        self.output_buffer = bytearray()
        self.connected_transport = None

    def open(self):
        pass

    def close(self):
        pass

    def write(self, data: bytes):
        """Write data to output buffer and deliver to connected transport if exists."""
        self.output_buffer += data
        if self.connected_transport:
            self.connected_transport.input_buffer += data
        return len(data)

    def read(self, n: int = 1) -> bytes:
        """Read up to n bytes from input buffer."""
        if not self.input_buffer:
            return b''
        data = self.input_buffer[:n]
        self.input_buffer = self.input_buffer[n:]
        return bytes(data)

    def connect(self, other):
        """Connect this transport to another one."""
        self.connected_transport = other