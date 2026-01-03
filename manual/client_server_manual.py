import sys
import os
import threading
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.messages.response_message import ResponseMessage
from src.messages.request_message import RequestMessage
from src.messages.common_message import Operation
from src.messages.common_message import ResponseCode

from src.transport.mock_transport import MockTransport
from src.framer.framer import Framer

from src.register_client import RegisterClient
from src.register_server import RegisterServer

from src.memory.memory import Memory

# -----------------------------
# Setup Mock Transport
# -----------------------------
client_transport = MockTransport()
server_transport = MockTransport()

# Connect them: client output -> server input and vice versa
client_transport.connect(server_transport)
server_transport.connect(client_transport)

# Add memory for server
memory = Memory(0x4000, 0xFF)

client = RegisterClient(client_transport, addr_bytes = 2, data_bytes = 4)
server = RegisterServer(server_transport, memory)

# -----------------------------
# Server thread
# -----------------------------
running = True

def server_loop():
    print("[SERVER] Server loop started")
    while running:
        handled = server.serve_once(timeout=0.1)
        if handled:
            print("[SERVER] Request handled")

    print("[SERVER] Server loop stopped")

server_thread = threading.Thread(target=server_loop, daemon=True)
server_thread.start()


# -----------------------------
# Client actions
# -----------------------------
addr = 0x4000
wr_data = 0x01020304

print("\n=== CLIENT READ ===")
resp_code, rd_data = client.read(addr)
print(f"resp_code = {resp_code}, rd_data = 0x{rd_data:X}")

print("\n=== CLIENT WRITE ===")
print(f"addr = 0x{addr:X}, wr_data = 0x{wr_data:X}")
client.write(addr, wr_data)

time.sleep(0.2)

print("\n=== CLIENT READ ===")
resp_code, rd_data = client.read(addr)
print(f"resp_code = {resp_code}, rd_data = 0x{rd_data:X}")

print("\n=== CLIENT READ ILLEGAL ADDRESS ===")
addr = 0x3FFF
print(f"addr = 0x{addr:X}")
try:
	client.read(addr)
except ValueError as ve:
	print(ve)

print("\n=== CLIENT WRITE ILLEGAL ADDRESS ===")
addr = 0x4100
print(f"addr = 0x{addr:X}")
try:
	client.write(addr,0)
except ValueError as ve:
	print(ve)


# -----------------------------
# Shutdown
# -----------------------------
time.sleep(0.2)
running = False
server_thread.join(timeout=1.0)

print("\n=== TEST COMPLETE ===")