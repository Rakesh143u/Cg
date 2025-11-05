import hashlib
import logging
import unicodedata
from PIL import Image

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def _keystream(password: str, length: int):
    if password is None:
        yield from (0 for _ in range(length))
        return
    # normalize password to NFC to avoid unicode mismatch between encode/decode
    pwd = unicodedata.normalize("NFC", password)
    counter = 0
    produced = 0
    while produced < length:
        h = hashlib.sha256()
        h.update(pwd.encode("utf-8"))
        h.update(counter.to_bytes(4, "big"))
        block = h.digest()
        for b in block:
            if produced >= length:
                break
            yield b
            produced += 1
        counter += 1

def _bytes_to_bits(data: bytes):
    for b in data:
        for i in range(7, -1, -1):
            yield (b >> i) & 1

def _bits_to_bytes(bits):
    b = 0
    out = bytearray()
    count = 0
    for bit in bits:
        b = (b << 1) | (bit & 1)
        count += 1
        if count == 8:
            out.append(b)
            b = 0
            count = 0
    return bytes(out)

def _sig_of(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()[:4]

def encode_image(in_path: str, out_path: str, message: bytes, password: str = None):
    img = Image.open(in_path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    pixels = img.load()
    w, h = img.size
    capacity = w * h * 3
    msg_len = len(message)
    pw_flag = 1 if password else 0
    sig = _sig_of(message)
    logger.debug("ENCODE -> pw_flag=%s msg_len=%d sig=%s password_present=%s", pw_flag, msg_len, sig.hex(), bool(password))

    # apply optional XOR keystream to message
    if password:
        ks = _keystream(password, msg_len)
        message = bytes([mb ^ next(ks) for mb in message])

    payload = bytes([pw_flag]) + msg_len.to_bytes(4, "big") + sig + message
    total_bits = len(payload) * 8
    if total_bits > capacity:
        raise ValueError(f"Message too large for image capacity ({capacity} bits).")

    bit_iter = _bytes_to_bits(payload)
    for y in range(h):
        for x in range(w):
            px = list(pixels[x, y])
            for c in range(3):
                try:
                    bit = next(bit_iter)
                except StopIteration:
                    pixels[x, y] = tuple(px)
                    img.save(out_path, "PNG")
                    logger.debug("Saved stego image: %s", out_path)
                    return
                px[c] = (px[c] & ~1) | bit
            pixels[x, y] = tuple(px)
    img.save(out_path, "PNG")
    logger.debug("Saved stego image (end): %s", out_path)

def decode_image(in_path: str, password: str = None) -> bytes:
    img = Image.open(in_path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    pixels = img.load()
    w, h = img.size

    needed_for_header_bits = 9 * 8  # 1 + 4 + 4 bytes
    bits = []
    collected = 0
    for y in range(h):
        for x in range(w):
            px = pixels[x, y]
            for c in range(3):
                bits.append(px[c] & 1)
                collected += 1
                if collected >= needed_for_header_bits:
                    break
            if collected >= needed_for_header_bits:
                break
        if collected >= needed_for_header_bits:
            break

    header_bytes = _bits_to_bytes(bits[:needed_for_header_bits])
    if len(header_bytes) < 9:
        raise ValueError("Image does not contain a valid stego header.")
    pw_flag = header_bytes[0]
    msg_len = int.from_bytes(header_bytes[1:5], "big")
    sig = header_bytes[5:9]

    logger.debug("DECODE header -> pw_flag=%s msg_len=%d sig=%s password_provided=%s", pw_flag, msg_len, sig.hex(), bool(password))

    if pw_flag == 1 and not password:
        raise ValueError("Password required")

    total_bits = (9 + msg_len) * 8
    bits = []
    collected = 0
    for y in range(h):
        for x in range(w):
            px = pixels[x, y]
            for c in range(3):
                bits.append(px[c] & 1)
                collected += 1
                if collected >= total_bits:
                    break
            if collected >= total_bits:
                break
        if collected >= total_bits:
            break

    payload = _bits_to_bytes(bits)
    message = payload[9:9+msg_len]

    if pw_flag == 1 and password:
        ks = _keystream(password, msg_len)
        message = bytes([mb ^ next(ks) for mb in message])

    real_sig = _sig_of(message)
    logger.debug("DECODE computed sig -> %s", real_sig.hex())

    if real_sig != sig:
        raise ValueError("Incorrect password or corrupted payload")

    return message