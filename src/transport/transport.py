from abc import ABC, abstractmethod

class Transport(ABC):
    """Abstract Transport class for raw byte I/O."""

    @abstractmethod
    def open(self) -> None:
        """Open the transport connection."""
        pass

    @abstractmethod
    def close(self) -> None:
        """Close the transport connection."""
        pass

    @abstractmethod
    def read(self, size: int = 1) -> bytes:
        """
        Read up to `size` bytes from the transport.
        Blocking or with timeout depending on implementation.
        """
        pass

    @abstractmethod
    def write(self, data: bytes) -> int:
        """
        Write bytes to the transport.
        Returns number of bytes written.
        """
        pass