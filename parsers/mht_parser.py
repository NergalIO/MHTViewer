"""
MHT (MHTML) file parser
"""
import base64
import quopri
import re
from typing import List, Dict, Optional

from utils.constants import ParseState


BOUNDARY_PATTERN = re.compile(r'boundary="(.*)"', re.I)
FILE_NAME_PATTERN = re.compile(r'^Content-Location:(.*)', re.I)
FILE_ENCODING_PATTERN = re.compile(r'^Content-Transfer-Encoding:(.*)', re.I)


class MHTParser:
    """State-machine parser for MHT (MHTML) files"""

    def __init__(self):
        self.reset()

    def reset(self):
        """Reset parser state"""
        self.state = ParseState.PARSE_BOUNDARY
        self.boundary: Optional[str] = None
        self.parts: List[Dict] = []
        self._current_part: Optional[Dict] = None
        self._content_buffer: List[str] = []

    def parse(self, raw_data: str | bytes) -> List[Dict]:
        """
        Parse MHT file data
        
        Args:
            raw_data: Raw file content as string or bytes
            
        Returns:
            List of parsed parts
        """
        self.reset()
        if isinstance(raw_data, bytes):
            raw_data = raw_data.decode("utf-8", errors="ignore")

        for line in raw_data.splitlines():
            self._dispatch(line.rstrip("\r\n"))
        self._finalize_part()
        return self.parts

    def _dispatch(self, line: str):
        """Dispatch line to appropriate state handler"""
        if self.state == ParseState.PARSE_BOUNDARY:
            self._handle_parse_boundary(line)
        elif self.state == ParseState.GET_BOUNDARY:
            self._handle_get_boundary(line)
        elif self.state == ParseState.GET_FILEINFO:
            self._handle_get_fileinfo(line)
        elif self.state == ParseState.GET_FILECONTENT:
            self._handle_get_filecontent(line)

    def _handle_parse_boundary(self, line: str):
        """Handle boundary parsing state"""
        match = BOUNDARY_PATTERN.search(line)
        if match:
            self.boundary = f"--{match.group(1).strip()}"
            self.state = ParseState.GET_BOUNDARY

    def _handle_get_boundary(self, line: str):
        """Handle boundary detection state"""
        if self.boundary and line.startswith(self.boundary):
            self._start_part()
            self.state = ParseState.GET_FILEINFO

    def _handle_get_fileinfo(self, line: str):
        """Handle file info parsing state"""
        if not line:
            self.state = ParseState.GET_FILECONTENT
            return

        name_match = FILE_NAME_PATTERN.match(line)
        if name_match:
            self._current_part["name"] = name_match.group(1).strip()
            return

        encoding_match = FILE_ENCODING_PATTERN.match(line)
        if encoding_match:
            self._current_part["encoding"] = encoding_match.group(1).strip().lower()
            return

        if line.lower().startswith("content-type:"):
            self._current_part["content_type"] = line.split(":", 1)[1].strip()

    def _handle_get_filecontent(self, line: str):
        """Handle file content parsing state"""
        if self.boundary and line.startswith(self.boundary):
            self._finalize_part()
            if line.endswith("--"):
                self.state = ParseState.PARSE_BOUNDARY
            else:
                self._start_part()
                self.state = ParseState.GET_FILEINFO
        else:
            self._content_buffer.append(line)

    def _start_part(self):
        """Initialize new part"""
        self._current_part = {
            "name": None,
            "encoding": "7bit",
            "content_type": "application/octet-stream",
            "content_bytes": b""
        }
        self._content_buffer = []

    def _finalize_part(self):
        """Finalize current part and add to parts list"""
        if not self._current_part:
            return

        raw_body = "\n".join(self._content_buffer).strip("\n")
        self._current_part["content_bytes"] = self._decode_body(
            raw_body, self._current_part["encoding"]
        )
        self.parts.append(self._current_part)
        self._current_part = None
        self._content_buffer = []

    @staticmethod
    def _decode_body(body: str, encoding: str) -> bytes:
        """Decode body content based on encoding"""
        if not body:
            return b""
        if encoding == "base64":
            try:
                return base64.b64decode(body, validate=False)
            except Exception:
                return base64.b64decode(body + "===")
        if encoding in {"quoted-printable", "qp"}:
            return quopri.decodestring(body)
        return body.encode("utf-8", errors="ignore")

