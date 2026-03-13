import config

def read_bytes(data, offset, length):
    if offset + length > len(data):
        raise ValueError("Attempting to read beyond the end of data.")
    return int.from_bytes(data[offset:offset+length], byteorder=config.endianness)

def read_long(data, offset):
    return read_bytes(data, offset, 4)

def read_short(data, offset):
    return read_bytes(data, offset, 2)

def read_ascii(data, offset, length):
    if offset + length > len(data):
        raise ValueError("Attempting to read beyond the end of data.")
    return data[offset:offset+length].decode('ascii')

def read_slice(data, offset, length):
    if offset + length > len(data):
        raise ValueError("Attempting to read beyond the end of data.")
    return data[offset:offset+length]