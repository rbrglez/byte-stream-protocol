from enum import Enum

class Operation(Enum):
    READ = 1
    WRITE = 0

class ResponseCode(Enum):
    DECERR = 3
    SLVERR = 2
    EXOKAY = 1
    OKAY = 0