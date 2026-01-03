
class Memory(object):
    def __init__(self, start_addr, addr_size):
        self.mem = {}
        self.start_addr = start_addr
        self.addr_size = addr_size

    def _check_addr(self, addr : int) -> bool:
        return self.start_addr <= addr < self.start_addr + self.addr_size

    def read(self, addr : int) -> int:
        if not self._check_addr(addr):
            raise ValueError(f"Invalid address: 0x{addr:X}")

        return self.mem.get(addr, 0)

    def write(self, addr : int, data : int):
        if not self._check_addr(addr):
            raise ValueError(f"Invalid address: 0x{addr:X}")    

        self.mem[addr] = data