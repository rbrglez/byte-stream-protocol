from serial import Serial

from .transport import Transport

class UARTTransport(Transport):
    """UART transport implementation using pyserial."""

    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 1.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self._ser = None

    def open(self):
        self._ser = serial.Serial(
            port=self.port,
            baudrate=self.baudrate,
            timeout=self.timeout
        )

    def close(self):
        if self._ser:
            self._ser.close()
            self._ser = None

    def read(self, size: int = 1) -> bytes:
        return self._ser.read(size)

    def write(self, data: bytes) -> int:
        return self._ser.write(data)