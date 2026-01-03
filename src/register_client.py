from .transport.transport import Transport

from .framer.framer import Framer

from .messages.request_message import RequestMessage
from .messages.response_message import ResponseMessage
from .messages.common_message import Operation
from .messages.common_message import ResponseCode


class RegisterClient(object):
	def __init__(
		self, 
		transport : Transport, 
		addr_bytes : int, 
		data_bytes : int
	):
		self.framer = Framer(transport)
		self.addr_bytes = addr_bytes
		self.data_bytes = data_bytes

		self.msg_id = 0


	def write(self, addr : int, data : int) -> int:
		self._req = RequestMessage(
			operation = Operation.WRITE,
			addr = addr,
			data = data,
			addr_bytes = self.addr_bytes,
			data_bytes = self.data_bytes,
			msg_id = self._get_next_msg_id()
		)

		self._req_payload = self._req.encode()
		self.framer.write(self._req_payload)

		self._resp_payload = self.framer.read(timeout = 1.0)
		# TODO: Check if response has correct id!!!!
		self._resp = ResponseMessage.decode(self._resp_payload)

		return self._resp.resp_code.value

	def read(self, addr : int) -> tuple[int, int]:
		self._req = RequestMessage(
			operation = Operation.READ,
			addr = addr,
			addr_bytes = self.addr_bytes,
			data_bytes = self.data_bytes,
			msg_id = self._get_next_msg_id()
		)

		self._req_payload = self._req.encode()
		self.framer.write(self._req_payload)

		self._resp_payload = self.framer.read(timeout = 1.0)
		# TODO: Check if response has correct id!!!!
		self._resp = ResponseMessage.decode(self._resp_payload)

		return (self._resp.resp_code.value, self._resp.data)

	def _get_next_msg_id(self) -> int:
		msg_id = self.msg_id
		self.msg_id = (self.msg_id + 1) & 0xFF
		return msg_id