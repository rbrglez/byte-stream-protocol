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

# -----------------------------
# Setup Mock Transport
# -----------------------------
client_transport = MockTransport()
server_transport = MockTransport()

# Connect them: client output -> server input and vice versa
client_transport.connect(server_transport)
server_transport.connect(client_transport)


client = RegisterClient(client_transport, addr_bytes = 2, data_bytes = 4)
server = RegisterServer(server_transport)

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
print("\n=== CLIENT WRITE ===")
addr = 0x1002
value = 0x01020304
client.write(addr, value)

time.sleep(0.2)

print("\n=== CLIENT READ ===")
resp_code, read_value = client.read(addr)
print(f"[CLIENT] Read value: 0x{read_value:X}")
print(f"[CLIENT] Resp Code:  0x{resp_code:X}")

# -----------------------------
# Shutdown
# -----------------------------
time.sleep(0.2)
running = False
server_thread.join(timeout=1.0)

print("\n=== TEST COMPLETE ===")