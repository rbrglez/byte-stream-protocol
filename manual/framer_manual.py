import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.transport.mock_transport import MockTransport
from src.framer.framer import Framer
from src.framer.framer import SYNC

# Create two mock transports
client_transport = MockTransport()
server_transport = MockTransport()

# Connect them: client output goes to server input, server output goes to client input
client_transport.connect(server_transport)
server_transport.connect(client_transport)

# Create Framer instances
client_framer = Framer(client_transport)
server_framer = Framer(server_transport)

# Example: client sends a payload
payload_to_send = b'\x01\x02\x03'
print(f"Client sending: 0x{payload_to_send.hex()}")
client_framer.write(payload_to_send)

print("# Server reads the payload")
received = server_framer.read(timeout=1.0)
print(f"Server received: 0x{received.hex()}")

response_payload = b'\xAA\xBB'
print(f"# Server sends a response: 0x{response_payload.hex()}")
server_framer.write(response_payload)

# Client reads the response
client_received = client_framer.read(timeout=1.0)
print(f"Client received: 0x{client_received.hex()}")
