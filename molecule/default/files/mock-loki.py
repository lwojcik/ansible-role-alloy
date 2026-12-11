"""A stand-in for Loki that writes what it is sent to /var/log/mock-loki.log, readable."""
import http.server


def snappy_decompress(data):
    """Loki pushes are snappy-compressed protobuf; the strings in it are plain text once unpacked."""
    pos = 0
    while data[pos] & 0x80:
        pos += 1
    pos += 1
    out = bytearray()
    while pos < len(data):
        tag = data[pos]
        pos += 1
        kind = tag & 3
        if kind == 0:
            length = tag >> 2
            if length < 60:
                length += 1
            else:
                count = length - 59
                length = int.from_bytes(data[pos:pos + count], "little") + 1
                pos += count
            out += data[pos:pos + length]
            pos += length
            continue
        if kind == 1:
            length = ((tag >> 2) & 7) + 4
            offset = ((tag >> 5) << 8) | data[pos]
            pos += 1
        elif kind == 2:
            length = (tag >> 2) + 1
            offset = int.from_bytes(data[pos:pos + 2], "little")
            pos += 2
        else:
            length = (tag >> 2) + 1
            offset = int.from_bytes(data[pos:pos + 4], "little")
            pos += 4
        for _ in range(length):
            out.append(out[-offset])
    return bytes(out)


class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        text = snappy_decompress(body).decode("utf-8", "replace")
        with open("/var/log/mock-loki.log", "a", encoding="utf-8") as log:
            log.write(f"POST {self.path} Authorization: {self.headers.get('Authorization')}\n{text}\n")
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args):
        pass


http.server.HTTPServer(("127.0.0.1", 3100), Handler).serve_forever()
