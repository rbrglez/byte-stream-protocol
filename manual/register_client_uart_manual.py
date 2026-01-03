import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.messages.response_message import ResponseMessage
from src.messages.request_message import RequestMessage
from src.messages.common_message import Operation
from src.messages.common_message import ResponseCode

from src.transport.uart_transport import UartTransport
from src.framer.framer import Framer

from src.register_client import RegisterClient

client_transport = UartTransport(port='/tmp/uart_client')
client_transport.open()

server_transport = UartTransport(port='/tmp/uart_server')
server_transport.open()

client = RegisterClient(client_transport, addr_bytes = 1, data_bytes = 2)

try:
	client.write(0x50, 0x1234)
finally:

	print(server_transport.read(100).hex())
	client_transport.close()
	server_transport.close()