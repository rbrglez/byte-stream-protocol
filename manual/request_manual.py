import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.messages.request import Request
from src.messages.request import Operation

req = Request(addr_bytes = 1, data_bytes = 2)

message = req.encode(Operation.WRITE, msg_id = 127, addr = 10, data = 2020)

print(f"msg: {message.hex()}")