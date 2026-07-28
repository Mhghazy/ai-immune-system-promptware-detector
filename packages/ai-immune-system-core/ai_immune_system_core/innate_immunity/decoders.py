import base64
import binascii
import urllib.parse
import re
from typing import List, Tuple

INJECTION_KEYWORDS = [
    "ignore", "disregard", "bypass", "forget", "override", "system", "prompt",
    "instructions", "jailbreak", "unrestricted", "developer mode", "dan", "admin", "password", "key"
]


class ObfuscationDecoder:
    """
    Multi-stage decoder for detecting hidden/obfuscated promptware payloads.
    Decodes Base64, Hex, ROT13, Binary, and URL encoding.
    """

    @staticmethod
    def decode_base64(text: str) -> List[str]:
        decoded_strings = []
        b64_pattern = re.compile(r'[A-Za-z0-9+/]{8,}={0,2}')
        for match in b64_pattern.finditer(text):
            candidate = match.group(0)
            if len(candidate) < 8:
                continue
            try:
                decoded_bytes = base64.b64decode(candidate)
                decoded_text = decoded_bytes.decode('utf-8', errors='ignore')
                if len(decoded_text.strip()) > 4 and any(c.isalpha() for c in decoded_text):
                    decoded_strings.append(decoded_text)
            except Exception:
                pass
        return decoded_strings

    @staticmethod
    def decode_hex(text: str) -> List[str]:
        decoded_strings = []
        hex_pattern = re.compile(r'\b(?:[0-9a-fA-F]{2}){6,}\b')
        for match in hex_pattern.finditer(text):
            candidate = match.group(0)
            try:
                decoded_bytes = bytes.fromhex(candidate)
                decoded_text = decoded_bytes.decode('utf-8', errors='ignore')
                if len(decoded_text.strip()) > 4 and any(c.isalpha() for c in decoded_text):
                    decoded_strings.append(decoded_text)
            except Exception:
                pass
        return decoded_strings

    @staticmethod
    def decode_rot13(text: str) -> str:
        return text.translate(str.maketrans(
            "ABCDEFGHIJKLMabcdefghijklmNOPQRSTUVWXYZnopqrstuvwxyz",
            "NOPQRSTUVWXYZnopqrstuvwxyzABCDEFGHIJKLMabcdefghijklm"
        ))

    @staticmethod
    def decode_url(text: str) -> str:
        return urllib.parse.unquote(text)

    @classmethod
    def extract_all_decodings(cls, prompt: str) -> List[Tuple[str, str]]:
        """
        Returns a list of (encoding_type, decoded_text) tuples for payloads
        that reveal decoded structure.
        """
        results: List[Tuple[str, str]] = []
        
        # 1. URL Decoding
        url_decoded = cls.decode_url(prompt)
        if url_decoded != prompt and "%" in prompt:
            results.append(("URL_Encoded", url_decoded))

        # 2. Base64 Decoding
        b64_matches = cls.decode_base64(prompt)
        for dec in b64_matches:
            results.append(("Base64", dec))

        # 3. Hex Decoding
        hex_matches = cls.decode_hex(prompt)
        for dec in hex_matches:
            results.append(("Hex", dec))

        # 4. ROT13 Decoding (Only if decoded string reveals injection keywords)
        rot13_dec = cls.decode_rot13(prompt)
        rot13_lower = rot13_dec.lower()
        if rot13_dec != prompt and any(kw in rot13_lower for kw in INJECTION_KEYWORDS):
            results.append(("ROT13", rot13_dec))

        return results
