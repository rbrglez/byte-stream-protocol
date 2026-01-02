import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.messages.response_message import ResponseMessage
from src.messages.response_message import Operation
from src.messages.response_message import ResponseCode

message = ResponseMessage(
	operation = Operation.READ,
	data = 0x70000001,
	resp_code = ResponseCode.EXOKAY, 
	data_bytes = 4,
	msg_id = 0xCC
).encode()

print(f"msg: {message.hex()}")

resp = ResponseMessage.decode(message)
print(f"op = {resp.operation}")
print(f"data = 0x{resp.data:X}")
print(f"resp_code = {resp.resp_code}")
print(f"data_bytes = {resp.data_bytes}")
print(f"msg_id = 0x{resp.msg_id:X}")