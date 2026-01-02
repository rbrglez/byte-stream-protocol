import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.messages.request_message import RequestMessage
from src.messages.request_message import Operation

message = RequestMessage(
	operation = Operation.WRITE,
	addr = 0x3040,
	data = 0x70000001,
	addr_bytes = 2, 
	data_bytes = 4,
	msg_id = 0xCC
).encode()

print(f"msg: {message.hex()}")

req = RequestMessage.decode(message)
print(f"op = {req.operation}")
print(f"addr = 0x{req.addr:X}")
print(f"data = 0x{req.data:X}")
print(f"addr_bytes = {req.addr_bytes}")
print(f"data_bytes = {req.data_bytes}")
print(f"msg_id = 0x{req.msg_id:X}")