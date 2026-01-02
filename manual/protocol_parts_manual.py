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

# -----------------------------
# Setup Mock Transports and Framer
# -----------------------------
client_transport = MockTransport()
server_transport = MockTransport()

# Connect them: client output -> server input and vice versa
client_transport.connect(server_transport)
server_transport.connect(client_transport)

client_framer = Framer(client_transport)
server_framer = Framer(server_transport)

# -----------------------------
# Client prepares a Request
# -----------------------------
client_req = RequestMessage(
    operation=Operation.WRITE,
    addr=0x3040,
    data=0x70000001,
    addr_bytes=2,
    data_bytes=4,
    msg_id=0xCC
)
client_req_payload = client_req.encode()

print("=== CLIENT REQUEST (Payload Only) ===")
print(
    f"  Operation : {client_req.operation.name}\n"
    f"  Addr      : 0x{client_req.addr:0{client_req.addr_bytes*2}X}\n"
    f"  Data      : 0x{client_req.data:0{client_req.data_bytes*2}X}\n"
    f"  AddrBytes : {client_req.addr_bytes}\n"
    f"  DataBytes : {client_req.data_bytes}\n"
    f"  MsgID     : 0x{client_req.msg_id:02X}\n"
    f"  Encoded Payload (hex): 0x{client_req_payload.hex()}"
)
print()

# Write payload through Framer
client_framer.write(client_req_payload)

# -----------------------------
# Show Transport Buffers
# -----------------------------
print("=== Client and Server Transport Buffers ===")
print("Client -> Server:")

print("Client output buffer:")
print(' '.join(f'{b:02X}' for b in client_framer.transport.output_buffer))
print("Server input buffer:")
print(' '.join(f'{b:02X}' for b in server_framer.transport.input_buffer))
print()

# -----------------------------
# Server reads the payload
# -----------------------------
print("=== SERVER RECEIVE ===")
server_req_payload = server_framer.read(timeout=1.0)
if server_req_payload is None:
    print("Server did not receive any payload (timeout).")
else:
    print("--- Payload Only ---")
    print(f"Raw payload (hex): 0x{server_req_payload.hex()}")

    server_req = RequestMessage.decode(server_req_payload)
    print(
        f"Decoded Request:\n"
        f"  Operation : {server_req.operation.name}\n"
        f"  Addr      : 0x{server_req.addr:0{server_req.addr_bytes*2}X}\n"
        f"  Data      : 0x{server_req.data:0{server_req.data_bytes*2}X}\n"
        f"  AddrBytes : {server_req.addr_bytes}\n"
        f"  DataBytes : {server_req.data_bytes}\n"
        f"  MsgID     : 0x{server_req.msg_id:02X}"
    )
print()

# -----------------------------
# Server prepares a Response
# -----------------------------
server_resp = ResponseMessage(
	operation = server_req.operation,
	msg_id = server_req.msg_id,
	data_bytes = server_req.data_bytes,
	resp_code = ResponseCode.SLVERR,
)
server_resp_payload = server_resp.encode()

print("=== SERVER RESPONSE (Payload Only) ===")
print(
    f"  Operation : {server_resp.operation.name}\n"
    f"  RespCode  : {server_resp.resp_code.name}\n"
    f"  DataBytes : {server_resp.data_bytes}\n"
    f"  MsgID     : 0x{server_resp.msg_id:02X}\n"
    f"  Encoded Payload (hex): 0x{server_resp_payload.hex()}"
)
print()

# Write payload through Framer
server_framer.write(server_resp_payload)

# -----------------------------
# Show Transport Buffers
# -----------------------------
print("=== Client and Server Transport Buffers ===")
print("Server -> Client:")

print("Server output buffer:")
print(' '.join(f'{b:02X}' for b in server_framer.transport.output_buffer))
print("Client input buffer:")
print(' '.join(f'{b:02X}' for b in client_framer.transport.input_buffer))
print()

# -----------------------------
# Client reads the payload
# -----------------------------
print("=== CLIENT RECEIVE ===")
client_resp_payload = client_framer.read(timeout=1.0)
if client_resp_payload is None:
    print("Server did not receive any payload (timeout).")
else:
    print("--- Payload Only ---")
    print(f"Raw payload (hex): 0x{client_resp_payload.hex()}")

    client_resp = ResponseMessage.decode(client_resp_payload)
    print(
        f"Decoded Response:\n"
        f"  Operation : {client_resp.operation.name}\n"
        f"  RespCode  : {client_resp.resp_code.name}\n"
        f"  DataBytes : {client_resp.data_bytes}\n"
        f"  MsgID     : 0x{client_resp.msg_id:02X}"
    )
print()
