from PIL import Image
import hashlib

def _keystream(password: str, length: int):
    if password is None:
        yield from (0 for _ in range(length))
        return
    counter = 0
    produced = 0
    while produced < length:
        h = hashlib.sha256()
        h.update(password.encode("utf-8"))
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

def encode_image(in_path: str, out_path: str, message: bytes, password: str = None):
    img = Image.open(in_path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    pixels = img.load()
    w, h = img.size
    capacity = w * h * 3  # bits
    msg_len = len(message)
    header = msg_len.to_bytes(4, "big")
    if password:
        ks = _keystream(password, msg_len)
        message = bytes([mb ^ next(ks) for mb in message])
    payload = header + message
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
                    return
                px[c] = (px[c] & ~1) | bit
            pixels[x, y] = tuple(px)
    img.save(out_path, "PNG")

def decode_image(in_path: str, password: str = None) -> bytes:
    img = Image.open(in_path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    pixels = img.load()
    w, h = img.size

    # read first 32 bits for length
    bits = []
    collected = 0
    for y in range(h):
        for x in range(w):
            px = pixels[x, y]
            for c in range(3):
                bits.append(px[c] & 1)
                collected += 1
                if collected >= 32:
                    break
            if collected >= 32:
                break
        if collected >= 32:
            break
    length_bytes = _bits_to_bytes(bits[:32])
    msg_len = int.from_bytes(length_bytes, "big")
    total_bits = (4 + msg_len) * 8

    # collect total_bits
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
    message = payload[4:4+msg_len]
    if password:
        ks = _keystream(password, msg_len)
        message = bytes([mb ^ next(ks) for mb in message])
    return message