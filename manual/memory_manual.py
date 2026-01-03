import sys
import os

# Add the root folder to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.memory.memory import Memory

mem = Memory(0x4000, 0xFF)

print("Before write")
addr = 0x4000
print(f"mem[0x{addr:X}] = 0x{mem.read(addr):X}")
addr = 0x4001
print(f"mem[0x{addr:X}] = 0x{mem.read(addr):X}")
print()

addr = 0x4000
data = 0xdeadbeef
mem.write(addr, data)
addr = 0x4001
data = 0x01020304
mem.write(addr, data)

print("After write")
addr = 0x4000
print(f"mem[0x{addr:X})] = 0x{mem.read(addr):X}")
addr = 0x4001
print(f"mem[0x{addr:X})] = 0x{mem.read(addr):X}")
print()


print("Try Reading from undefined address")
addr = 0x3FFF
try:
    print(f"mem[0x{addr:X}] = 0x{mem.read(addr):X}")
except ValueError as ve:
    print(ve)



print("Try Writing to undefined address")
addr = 0x4100
try:
    mem.write(addr, 0xDEADBEEF)
except ValueError as ve:
    print(ve)