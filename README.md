# Byte Stream Protocol

The Byte Stream Protocol is composed of two logical layers:
- Framing Layer,
- Message layer

Each Layer has a clearly defined responsibility.

---

## Framing Layer

The Framing Layer defines how the messages are delimited and validated.

**Frame Format:**

```
[SYNC][LEN][PAYLOAD][CRC]
```

### Fields

**byte[1:0] - SYNC**

- Request Synchronization Bytes: **0x7A5A**

These two synchronization bytes indicate the potential start of a frame and are
used to re-establish frame alignment if it is lost due to transmission errors.

A two-byte synchronization pattern is used to reduce the probability of false
detection to 1/65,536, compared to 1/256 for a single-byte pattern. This
significantly improves resynchronization robustness after bit errors.

**byte[2] - LEN**

Specifies the length of the frame content following the LEN field.
The value represents the total number of bytes occupied by the PAYLOAD and CRC fields.

This field allows the receiver to determine how many subsequent bytes must be read to fully receive
and validate the frame.

**byte[3:N-1] - PAYLOAD**

Contains the payload data delivered to the Message Layer.
The Framing Layer treats this field as opaque and does not interpret its contents.
Its sole responsibility is to ensure frame integrity by validating the frame using the CRC field.

**byte[N:N+1] - CRC**

A 16-bit CC appended to the end of the frame to detect transmission errors. The CRC is calculated
over the frame contents excluding the SYNC field and is verified by the Framing Layer upon
reception.

The CRC algorithm used is CRC-16/DECT-X.

---

## Message Layer

The Message Layer defines the semantic structure of the PAYLOAD carried by the Framing Layer.

Two message types are currently defined:

- Request
- Response

### Request Message

A Request message is used to perform read or write operations.

**Request Message Format**

```
[CMD][ID][ADDR][(DATA)]
```

#### Request Message Fields

**byte[0] - CMD**

| Bits  | Description                                                                                                               |
| :---- | ------------------------------------------------------------------------------------------------------------------------- |
| [7]   | **Type**: <br /> '1' = Read, <br /> '0' = Write                                                                           |
| [6]   | **RESERVED**                                                                                                              |
| [5:4] | **Address Bytes** encoded as `2^N` <br /> "00" = 1 Byte <br /> "01" = 2 Bytes <br /> "10" = 4 Bytes <br /> "11" = 8 Bytes |
| [3:2] | **RESERVED**                                                                                                              |
| [1:0] | **Data Bytes** encoded as `2^N` <br /> "00" = 1 Byte <br /> "01" = 2 Bytes <br /> "10" = 4 Bytes <br /> "11" = 8 Bytes    |

Reserved bits may be used in future revisions to extend data length encoding or to support AXI4 burst transactions.

**byte[1] - ID**

A monotonically increasing ID assigned by the requester.

The ID is echoed in the response and allows the requester to match responses to
requests, enabling detection of lost or out-of-order frames.

**byte[2:M-1] - Address and Data Bytes**

- **Read request**:  Contains address bytes only
- **Write request**: Contains address bytes followed by data bytes

The number of address and data bytes is determined by the command byte.

### Response Message

A Response Message indicates the outcome of a read or write operation initiated by a requester.
For write operations, it reports whether the operation completed successfully or resulted in an error.
For read operations, it additionally carries the data returned by the read request.

**Response Message Format**

```
[STAT][ID][(DATA)]
```

#### Response Message Fields

**byte[0] - Status Byte**

| Bits  | Description                                                                                                            |
| :---- | ---------------------------------------------------------------------------------------------------------------------- |
| [7]   | **Type**: <br /> '1' = Read, <br /> '0' = Write                                                                        |
| [6]   | **RESERVED**                                                                                                           |
| [5:4] | **AXI Response code** <br /> "00" - OKAY, <br /> "01" - EXOKAY, <br /> "10" - SLVERR, <br /> "11" - DECERR             |
| [3:2] | **RESERVED**                                                                                                           |
| [1:0] | **Data Bytes** encoded as `2^N` <br /> "00" = 1 Byte <br /> "01" = 2 Bytes <br /> "10" = 4 Bytes <br /> "11" = 8 Bytes |

**byte[1] - ID**

The ID of the corresponding request frame.

**byte[2:M-1] - Data Bytes**

- **Read response** : Contains data bytes returned from the AXI-Lite read
- **Write response**: These Bytes are not present
