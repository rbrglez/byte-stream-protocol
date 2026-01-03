import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.messages.response_message import ResponseMessage
from src.messages.request_message import RequestMessage
from src.messages.common_message import Operation
from src.messages.common_message import ResponseCode

from src.transport.mock_transport import MockTransport
from src.framer.framer import Framer

from src.register_client import RegisterClient

# -----------------------------
# Setup Mock Transport
# -----------------------------
client_transport = MockTransport()
server_transport = MockTransport()

# Connect them: client output -> server input and vice versa
client_transport.connect(server_transport)
server_transport.connect(client_transport)

server_framer = Framer(server_transport)

client = RegisterClient(client_transport, addr_bytes = 1, data_bytes = 2)

# Mock response before calling the write method
# -----------------------------
# Server prepares a Response
# -----------------------------
server_resp = ResponseMessage(
	operation = Operation.WRITE,
	msg_id = 0,
	data_bytes = 2,
	resp_code = ResponseCode.SLVERR,
)
server_resp_payload = server_resp.encode()
server_framer.write(server_resp_payload)

client_resp_code = client.write(0x50, 0x1234)
print("WRITE")
print(client_resp_code)


# Mock response before calling the write method
# -----------------------------
# Server prepares a Response
# -----------------------------
server_resp = ResponseMessage(
	operation = Operation.READ,
	msg_id = 1,
	data_bytes = 2,
	data = 0xDEAD,
	resp_code = ResponseCode.DECERR,
)
server_resp_payload = server_resp.encode()
server_framer.write(server_resp_payload)

client_resp_code, client_data = client.read(0x50)
print("READ")
print(client_resp_code)
print(f"{client_data:X}")

