
import socket
import ssl
import time
import urllib.parse
import http.client

def measure_https(url):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname
    port = parsed.port or 443

    print(f"\n🌐 Website: {url}")
    print("-" * 50)

    # DNS lookup
    start = time.perf_counter()
    ip = socket.gethostbyname(host)
    dns = (time.perf_counter() - start) * 1000

    # TCP connection
    raw_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    raw_socket.settimeout(15)

    start = time.perf_counter()
    raw_socket.connect((ip, port))
    tcp = (time.perf_counter() - start) * 1000

    # TLS handshake
    context = ssl.create_default_context()

    start = time.perf_counter()
    secure_socket = context.wrap_socket(
        raw_socket, server_hostname=host
    )
    tls = (time.perf_counter() - start) * 1000

    # HTTP request
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query

    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        "Connection: close\r\n"
        "User-Agent: Python-Network-Monitor\r\n"
        "\r\n"
    )

    start = time.perf_counter()
    secure_socket.sendall(request.encode())

    response = http.client.HTTPResponse(secure_socket)
    response.begin()
    headers_time = (time.perf_counter() - start) * 1000

    # Response body
    start = time.perf_counter()
    body = response.read()
    body_time = (time.perf_counter() - start) * 1000

    print(f"IP Address                 : {ip}")
    print(f"DNS Lookup                 : {dns:.2f} ms")
    print(f"TCP Connection             : {tcp:.2f} ms")
    print(f"TLS Handshake              : {tls:.2f} ms")
    print(f"Request to Response Headers: {headers_time:.2f} ms")
    print(f"Response Body Read         : {body_time:.2f} ms")
    print(f"Body Size                  : {len(body)} bytes")
    print("-" * 50)

    secure_socket.close()


while True:
    try:
        url = input("\nEnter website (or 'exit'): ")

        if url.lower() == "exit":
            break

        measure_https(url)

    except Exception as e:
        print("Error:", e)
