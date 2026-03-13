
exif_tags_lut = {
    # IFD0
    0x000b: "ProcessingSoftware",
    0x00fe: "NewSubfileType",
    0x00ff: "SubfileType",
    0x0100: "ImageWidth",
    0x0101: "ImageLength",
    0x0102: "BitsPerSample",
    0x0103: "Compression",
    0x0106: "PhotometricInterpretation",
    0x0107: "Thresholding",
    0x0108: "CellWidth",
    0x0109: "CellLength",
    0x010a: "FillOrder",
    0x010d: "DocumentName",
    0x010e: "ImageDescription",
    0x010f: "Make",
    0x0110: "Model",
    0x0111: "StripOffsets",
    0x0112: "Orientation",
    0x0115: "SamplesPerPixel",
    0x0116: "RowsPerStrip",
    0x0117: "StripByteCounts",
    0x011a: "XResolution",
    0x011b: "YResolution",
    0x0128: "ResolutionUnit",
    0x0131: "Software",
    0x0132: "DateTime",
    0x013b: "Artist",
    0x0201: "JPEGInterchangeFormatOffset",
    0x0202: "JPEGInterchangeFormatLength",
    0x0211: "YCbCrCoefficients",
    0x0212: "YCbCrSubSampling",
    0x0213: "YCbCrPositioning",
    0x0220: "",
    0x8298: "Copyright",
    0x8769: "ExifOffsetToSubIFD",
    0x8825: "GPSInfoOffsetToSubIFD",
    # SubIFD
    0x829a: "ExposureTime",
    0x829d: "FNumber",
    0x8822: "ExposureProgram",
    0x8827: "ISOSpeedRatings",
    0x9000: "ExifVersion",
    0x9003: "DateTimeOriginal",
    0x9004: "DateTimeDigitized",
    0x9201: "ShutterSpeedValue",
    0x9202: "ApertureValue",
    0x9203: "BrightnessValue",
    0x9204: "ExposureBiasValue",
    0x9205: "MaxApertureValue",
    0x9206: "SubjectDistance",
    0x9207: "MeteringMode",
    0x9208: "LightSource",
    0x9209: "Flash",
    0x920a: "FocalLength",
    0xa000: "FlashPixVersion",
    0xa001: "ColorSpace",
    0xa002: "ExifImageWidth",
    0xa003: "ExifImageHeight",
    0xa005: "InteroperabilityTag",
    0xa217: "SensingMethod",
    0xa402: "ExposureMode",
    0xa403: "WhiteBalance:",
    0xa404: "DigitalZoomRatio",
    0xa405: "FocalLengthIn35mmFilm",
    0xa406: "SceneCaptureType",
    # IFD1 (thumbnail)
    0x0001: "InteroperabilityIndex",
    0x0002: "InteroperabilityVersion",
}

POINTER_TAGS = {
    "ExifOffsetToSubIFD", 
    "GPSInfoOffsetToSubIFD"
}

exif_data_format_name = {
    1: "uBYTE",
    2: "ASCII",
    3: "uSHORT",
    4: "uLONG",
    5: "uRATIONAL",
    6: "sBYTE",
    7: "UNDEFINED",
    8: "sSHORT",
    9: "sLONG",
    10: "sRATIONAL",
    11: "FLOAT",
    12: "DOUBLE",
}

exif_data_format_size = {
    1: 1,  # uBYTE
    2: 1,  # ASCII (each character is 1 byte)
    3: 2,  # uSHORT
    4: 4,  # uLONG
    5: 8,  # uRATIONAL (two LONGs)
    6: 1,  # sBYTE
    7: 1,  # UNDEFINED (treat as bytes)
    8: 2,  # sSHORT
    9: 4,  # sLONG
    10: 8, # sRATIONAL (two LONGs)
    11: 4, # FLOAT
    12: 8, # DOUBLE
}