import time

# Define constants
SYNC = b'\x5A\x7A'
CRC_SIZE = 2

class Framer:
    """Handles framing over a generic Transport layer."""

    def __init__(self, transport):
        """
        transport: an instance of Transport
        """
        self.transport = transport
        self.rx_buffer = bytearray()

    def write(self, payload: bytes, byteorder = 'little'):
        """Send a payload wrapped in a frame (SYNC, LEN, CRC)."""
        if len(payload) > 255 - 1 - 2:
            raise ValueError("Payload too long")
        length = len(payload)
        length = length + 2
        length = length.to_bytes(1, byteorder=byteorder)
        crc = self._crc16_dect_x(length + payload)
        frame = SYNC + length + payload + crc
        self.transport.write(frame)

    def read(self, timeout: float = 1.0) -> bytes | None:
        """
        Blocking receive with timeout. Returns payload if a valid frame
        is received, or None if timeout expires.

        timeout: seconds to wait for a valid frame.
        """
        start_time = time.time()

        while True:
            # Check timeout
            if timeout is not None and (time.time() - start_time) > timeout:
                return None

            # Read 1 byte from transport
            b = self.transport.read(1)
            if not b:
                # No data received, small sleep to avoid busy loop
                time.sleep(0.001)
                continue

            self.rx_buffer += b

            # Look for SYNC
            sync_index = self.rx_buffer.find(SYNC)

            # Remove bytes before SYNC
            if sync_index >= 0:
                del self.rx_buffer[:sync_index]

            # Minimum frame length check: SYNC + LEN + CRC
            if len(self.rx_buffer) < len(SYNC) + 1 + 2:  # 2 = CRC_SIZE
                continue

            # Read LEN byte
            length = self.rx_buffer[len(SYNC)]
            frame_len = len(SYNC) + 1 + length  # total frame length

            # Wait until full frame is received
            if len(self.rx_buffer) < frame_len:
                continue

            # Extract full frame
            frame = self.rx_buffer[:frame_len]
            del self.rx_buffer[:frame_len]

            # Extract payload and CRC
            payload = frame[len(SYNC)+1:-2]
            recv_crc_bytes = frame[-2:]
            recv_crc = int.from_bytes(recv_crc_bytes, 'little')

            # Verify CRC (includes LEN + payload)
            calc_crc = self._crc16_dect_x(frame[len(SYNC): -2])
            if int.from_bytes(calc_crc, 'little') != recv_crc:
                # CRC mismatch, discard and continue
                continue

            # Valid frame
            return payload

    # CRC16 calculation (CRC16/DECT-X: 0x0000 initial, poly=0x0589)
    def _crc16_dect_x(self, data: bytes, byteorder : str = 'little') -> bytes:
        crc = 0x0000
        for b in data:
            crc ^= b << 8
            for _ in range(8):
                if crc & 0x8000:
                    crc = (crc << 1) ^ 0x0589
                else:
                    crc <<= 1
                crc &= 0xFFFF
        return crc.to_bytes(2, byteorder)