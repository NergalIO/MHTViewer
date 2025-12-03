"""
Constants and configuration
"""
from enum import IntEnum


class ParseState(IntEnum):
    """Parser state machine states"""
    PARSE_BOUNDARY = 0
    GET_BOUNDARY = 1
    GET_FILEINFO = 2
    GET_FILECONTENT = 3

