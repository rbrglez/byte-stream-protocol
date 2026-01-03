from .transport.transport import Transport

from .framer.framer import Framer

from .messages.request_message import RequestMessage
from .messages.response_message import ResponseMessage
from .messages.common_message import Operation
from .messages.common_message import ResponseCode

from .memory.memory import Memory

class RegisterServer(object):
    def __init__(
        self,
        transport : Transport,
        memory    : Memory,
    ):
        self.framer = Framer(transport)
        self.memory = memory


    def serve_once(self, timeout : float = 1.0) -> bool:
        """
        Process a single request.
        Returns True if a request was handled, False on timeout.
        """

        req_payload = self.framer.read(timeout)

        if req_payload is None:
            # Request wasn't read
            return False

        # Decode the request
        try:
            req = RequestMessage.decode(req_payload)
        except ValueError as ve:
            print(ve)
            return False


        if req.operation == Operation.WRITE:

            # Write to memory
            try:
                self.memory.write(req.addr, req.data)
                resp_code = ResponseCode.OKAY
            except ValueError as ve:
                print(ve)
                resp_code = ResponseCode.DECERR

            resp = ResponseMessage(
                operation = req.operation,
                resp_code = resp_code,
                data_bytes = req.data_bytes,
                msg_id = req.msg_id,
            )

        elif req.operation == Operation.READ:
            # Read from memory
            try:
                data = 0
                data = self.memory.read(req.addr)
                resp_code = ResponseCode.OKAY
            except ValueError as ve:
                print(ve)
                resp_code = ResponseCode.DECERR

            resp = ResponseMessage(
                operation = req.operation,
                resp_code = resp_code,
                data_bytes = req.data_bytes,
                msg_id = req.msg_id,
                data = data
            )

        self.framer.write(resp.encode())
        return True