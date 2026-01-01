import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import pytest

from src.transport.mock_transport import MockTransport

def test_write_stores_data_in_output_buffer():
    """Check that write() stores data in the output buffer."""
    mock = MockTransport()
    data = b'hello'
    
    bytes_written = mock.write(data)
    
    assert bytes_written == len(data)
    assert mock.output_buffer == data

def test_read_returns_data_from_input_buffer():
    """Check that read() returns data from input buffer and removes it."""
    input_data = b'abcdef'
    mock = MockTransport()
    mock.input_buffer = input_data
    
    # Read 3 bytes
    result = mock.read(3)
    assert result == b'abc'
    assert mock.input_buffer == b'def'
    
    # Read remaining bytes
    result2 = mock.read(3)
    assert result2 == b'def'
    assert mock.input_buffer == b''
    
    # Reading more returns empty bytes
    result3 = mock.read(5)
    assert result3 == b''

def test_open_and_close_do_nothing():
    """MockTransport open() and close() are no-ops."""
    mock = MockTransport()
    # Should not raise any exceptions
    mock.open()
    mock.close()

def test_write_then_read_independent_buffers():
    """Ensure write() and read() buffers are independent."""
    mock = MockTransport()
    mock.input_buffer = b'123'
    mock.write(b'abc')
    
    # Input buffer unchanged
    assert mock.read(3) == b'123'
    # Output buffer still stores written data
    assert mock.output_buffer == b'abc'