from helper import read_ascii, read_bytes, read_long, read_short, read_slice
from lut import exif_tags_lut, exif_data_format_size, exif_data_format_name, POINTER_TAGS
import config
import logging

logger = logging.getLogger(__name__)

def parse_entries(metadata, entries):
    '''
    number of components can be used to calculate the total size of the data, 
    which may help determine if the value_or_offset is a direct value or an offset to the actual data
    i.e. data format = 5 (uRATIONAL) means each component is 8 bytes, and 8 is bigger than 4 bytes, 
    so value_or_offset is an offset to the actual data
    '''
    results = {}
    for entry in entries:
        tag_name = exif_tags_lut.get(entry["tag"], f"Unknown Tag {hex(entry['tag'])}")
        data_format_name = exif_data_format_name.get(entry["data_format"], f"Unknown Format {entry['data_format']}")
        data_size = entry["num_components"] * exif_data_format_size.get(entry["data_format"], 0)
        value = None
        logger.debug(f"Data size for this entry: {data_size} bytes")
        if data_size > 4:

            # TODO: handle other dataformats and multiple components

            # value_or_offset is an offset to the actual data
            # offset starts from the beginning of the TIFF header, which is at metadata[8:]
            logger.debug(f"Value/Offset is an offset to the actual data at: {entry['value_or_offset']}")
            address = entry["value_or_offset"]
            if entry["data_format"] == 2:
                # size = components*1byte, 1 byte per char, so address + data_size gives the end of the string
                value = metadata[address:address+data_size].decode("ascii")
                
            elif entry["data_format"] == 5:
                #  size=8bytes, 
                # first 4 bytes are the numerator, next 4 bytes are the denominator
                numerator = read_long(metadata, address)
                denominator = read_long(metadata, address + 4)
                value = numerator / denominator if denominator != 0 else None
                logger.debug(f"Rational value: {numerator}/{denominator} = {value}")
            elif entry["data_format"] == 7:
                    # undefined, probably handled differently based on the tag, but for now just add tags I come along
                    if tag_name == "ExifVersion":
                        value = read_slice(metadata, address, data_size).decode("ascii")
        else:
            if entry["data_format"] == 7:
                    # undefined, probably handled differently based on the tag, but for now just add tags I come along
                    if tag_name == "ExifVersion":
                        value = read_slice(metadata, entry["entry_offset"]+8, data_size).decode("ascii")
                        logger.debug(f"Parsed ExifVersion: {value}")
            else:
                value = entry["value_or_offset"]

        logger.debug(f"Tag: {tag_name} ({hex(entry['tag'])}), Data Format: {data_format_name}, Value: {value}")
        results[tag_name] = value
        logger.debug(f"Added {results}")
    return results

def parse_ifd(metadata, offset):
    # IFD structure: 2 bytes for number of entries, then 12 bytes per entry, 
    # then 4 bytes for the offset to the next IFD (or 0 if no more IFDs)
    num_entries = read_short(metadata,offset)
    logger.debug(f"Number of entries in the first IFD: {num_entries}")

    # IFD entry structure: 2 bytes for tag, 2 bytes data format, 4 bytes number of components, 4 bytes value or offset to data
    entries = []
    for i in range(num_entries):
        logger.debug(f"Parsing entry {i} of {num_entries}...")
        entry_offset = offset +2 + i*12
        tag = read_short(metadata, entry_offset)
        data_format = read_short(metadata, entry_offset + 2)
        num_components = read_long(metadata, entry_offset + 4)
        value_or_offset = read_long(metadata, entry_offset + 8)
        logger.debug(f"Entry {i}: Tag={hex(tag)}, Data Format={data_format}, Num Components={num_components}, Value/Offset={hex(value_or_offset)}")
        
        entries.append({ "tag": tag, "data_format": data_format, "num_components": num_components, "value_or_offset": value_or_offset, "entry_offset": entry_offset })
    # after all entries there is the offset to the next IFD
    next_ifd_offset = read_long(metadata, offset + 2 + num_entries * 12)
    logger.debug(f"Offset to next IFD: {next_ifd_offset}")
    return parse_entries(metadata, entries), next_ifd_offset

def parse_all_ifd(metadata, offset):
    all_results = []
    logger.info(f"hexdump for debugging: {metadata[:300].hex()}")
    while True:

        results, next_ifd_offset = parse_ifd(metadata, offset)
        # other ifds that have a special offset tag and not the official offset at the end of the ifds
        for key in POINTER_TAGS:
            logger.debug("Parsing SubIFD...")
            if key in results:
                sub_ifd_offset = results[key]
                logger.debug(f"SubIFD offset: {sub_ifd_offset}")
                results_subifd,_ = parse_ifd(metadata, sub_ifd_offset)
                results.update(results_subifd)
            
        all_results.append(results)
        if next_ifd_offset == 0:
            break
        offset = next_ifd_offset
    return all_results

def parse_tiff_data(metadata):
    offset = 0
    tiff_header = read_ascii(metadata, 0, 2)
    offset += 2
    
    logger.debug(f"TIFF header (ASCII): {tiff_header}")
    if tiff_header == 'II':
        config.endianness = "little"
    elif tiff_header == 'MM':
        config.endianness = "big"
    
    else:
        logger.error(f"Invalid TIFF header in EXIF data: {tiff_header}")
        raise ValueError("Invalid TIFF header in EXIF data.")
    logger.debug(f"Endianness: {config.endianness}")
    # next 2 bytes should be 0x2a00 (Intel) or 0x002a (Motorola)
    tiff_magic_number = read_bytes(metadata, offset, 2)
    offset+=2
    logger.debug(f"TIFF magic number: {hex(tiff_magic_number)}")
    if config.endianness == "little" and tiff_magic_number != 0x2a:
        logger.error("Invalid TIFF magic number for little-endian byte alignment.")
        raise ValueError("Invalid TIFF magic number for little-endian byte alignment.")
    elif config.endianness == "big" and tiff_magic_number != 0x002a:
        logger.error("Invalid TIFF magic number for big-endian byte alignment.")
        raise ValueError("Invalid TIFF magic number for big-endian byte alignment.")
    logger.debug("Valid TIFF header found in EXIF data.")

    # last 4 bytes of the TIFF header should be the offset to the first IFD (Image File Directory)
    ifd_offset = read_long(metadata, offset)
    offset += 4
    logger.debug(f"Offset to first IFD: {ifd_offset}")
    return ifd_offset

    

def check_exif_data(metadata):
    
    # next 6 bytes should be "Exif\0\0"
    exif_header = read_ascii(metadata, 0, 6)
    logger.debug(f"EXIF header: {exif_header}")
    if exif_header != "Exif\0\0":
        logger.error("APP1 does not contain valid EXIF data.")
        return False
    logger.debug("Valid EXIF header found in APP1 metadata.")
    return True


def extract_metadata_part(data):
    '''
    REMINDER: apparently some jpegs that were email attached or malformed dont start immeadiately with the SOI (Start of Image) marker
    TODO: add support for that
    '''
    offset = 0

    if read_short(data, offset) != 0xffd8:
        logger.error("File does not start with valid JPEG SOI marker.")
        raise ValueError("Invalid JPEG file: missing SOI marker.")
    
    offset += 2
    all_results = []
    while offset < len(data):
        logger.debug(f"offset: {offset}/{len(data)}")
        marker = read_short(data, offset)
        offset +=2
        if marker == 0xffe1: 
            length = read_short(data, offset)
            offset += 2
            if check_exif_data(read_slice(data, offset, length - 2)):
                logger.debug(f"offset now: {offset}")
                metadata = read_slice(data, offset + 6, length - 2)
                ifd_offset= parse_tiff_data(metadata)
                
                results = parse_all_ifd(metadata, ifd_offset)
                all_results.extend(results)
                return all_results
            else:
                continue
        elif marker == 0xffda: # Start of Scan, image data starts, no more metadata after this
            logger.debug("Reached Start of Scan (SOS) marker")
            break
        else:
            length = read_short(data, offset)
            offset += (length-2)
    logger.debug("broke out of loop")
    return all_results

def extract_from_jpeg(filename):
    with open(filename, "rb") as f:
        data = f.read()
        logger.debug(f"Reading {len(data)} bytes from the image {filename}.")
    
    if len(data) == 0:
        logger.error("No data read from the image.")
        raise ValueError("Empty image file.")

    results = extract_metadata_part(data)

    # OUTPUT
    logger.info("\nExtracted EXIF Data:")
    for dict in results:
        for tag, value in dict.items():
             logger.info(f"{tag}: {value}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format='[%(levelname)s] %(message)s')
    filename = "tiramisu.jpg"
    extract_from_jpeg(filename)

    # biggest TODO: add command line parser + add more data formats
    