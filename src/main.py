import struct

ROM_PATH = '../roms/oot.n64'

def detect_endianness(header_bytes):
    """Detect ROM format from first 4 bytes."""
    magic = header_bytes[0:4]
    if magic == b'\x80\x37\x12\x40':
        return 'z64'  # Big-endian (native N64)
    elif magic == b'\x37\x80\x40\x12':
        return 'n64'  # Byte-swapped
    elif magic == b'\x40\x12\x37\x80':
        return 'v64'  # Little-endian
    else:
        return 'unknown'

def byteswap_to_z64(data, format_type):
    """Convert ROM data to big-endian (z64) format."""
    if format_type == 'z64':
        return data
    elif format_type == 'n64':
        # Swap every 2 bytes
        arr = bytearray(data)
        for i in range(0, len(arr), 2):
            arr[i], arr[i+1] = arr[i+1], arr[i]
        return bytes(arr)
    elif format_type == 'v64':
        # Swap every 4 bytes
        arr = bytearray(data)
        for i in range(0, len(arr), 4):
            arr[i], arr[i+1], arr[i+2], arr[i+3] = arr[i+3], arr[i+2], arr[i+1], arr[i]
        return bytes(arr)
    return data

def parse_n64_header(data):
    """Parse the N64 ROM header (first 0x40 bytes)."""
    header = {}
    
    # Basic header fields (big-endian after conversion)
    header['pi_bsd_dom1'] = struct.unpack('>I', data[0x00:0x04])[0]
    header['clock_rate'] = struct.unpack('>I', data[0x04:0x08])[0]
    header['program_counter'] = struct.unpack('>I', data[0x08:0x0C])[0]
    header['release'] = struct.unpack('>I', data[0x0C:0x10])[0]
    header['crc1'] = struct.unpack('>I', data[0x10:0x14])[0]
    header['crc2'] = struct.unpack('>I', data[0x14:0x18])[0]
    
    # Game title (20 bytes at offset 0x20)
    header['title'] = data[0x20:0x34].decode('ascii', errors='ignore').strip('\x00 ')
    
    # Game code (4 bytes at offset 0x3B)
    header['game_code'] = data[0x3B:0x3F].decode('ascii', errors='ignore')
    
    # ROM version
    header['version'] = data[0x3F]
    
    return header

def main():
    print(f"Reading ROM: {ROM_PATH}\n")
    
    with open(ROM_PATH, 'rb') as f:
        data = f.read()
    
    # Detect and normalize format
    format_type = detect_endianness(data)
    print(f"Detected format: {format_type}")
    
    # Convert to big-endian for parsing
    data = byteswap_to_z64(data, format_type)
    
    # Parse header
    header = parse_n64_header(data)
    
    print(f"\n=== N64 ROM Header ===")
    print(f"Title:           {header['title']}")
    print(f"Game Code:       {header['game_code']}")
    print(f"Version:         {header['version']}")
    print(f"CRC1:            0x{header['crc1']:08X}")
    print(f"CRC2:            0x{header['crc2']:08X}")
    print(f"Entry Point:     0x{header['program_counter']:08X}")
    print(f"ROM Size:        {len(data) / (1024*1024):.2f} MB")

if __name__ == '__main__':
    main()