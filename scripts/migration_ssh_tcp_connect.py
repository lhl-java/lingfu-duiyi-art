"""One-process raw TCP bridge for SSH; never records the encrypted stream."""
import ipaddress
import os
import socket
import sys
import threading
import struct
import subprocess
import json

if os.name == 'nt':
    import msvcrt
    msvcrt.setmode(sys.stdin.fileno(), os.O_BINARY)
    msvcrt.setmode(sys.stdout.fileno(), os.O_BINARY)

host, port = sys.argv[1], int(sys.argv[2])
assert ipaddress.ip_address(host).is_global and port == 443
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(15)
index = os.environ.get('LINGFU_MIGRATION_IFINDEX')
source = os.environ.get('LINGFU_MIGRATION_BIND_IPV4')
if os.name == 'nt' and os.environ.get('LINGFU_MIGRATION_AUTO_PHYSICAL') == '1':
    command = ("Get-CimInstance Win32_NetworkAdapterConfiguration -Filter 'IPEnabled=True' | "
               "Where-Object {$_.DefaultIPGateway -and $_.IPAddress} | Select-Object -First 1 "
               "InterfaceIndex,@{Name='IPv4';Expression={($_.IPAddress | Where-Object {$_ -notlike '*:*'} | Select-Object -First 1)}} | ConvertTo-Json -Compress")
    route = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', command],
                           stdin=subprocess.DEVNULL, capture_output=True, check=True,
                           timeout=12, creationflags=subprocess.CREATE_NO_WINDOW)
    data = json.loads(route.stdout.decode('utf-8-sig'))
    index, source = str(data['InterfaceIndex']), data['IPv4']
if os.name == 'nt' and index:
    # Windows ws2ipdef.h IP_UNICAST_IF=31, DWORD in network byte order.
    sock.setsockopt(socket.IPPROTO_IP, 31,
                    struct.pack('!I', int(index)))
if source:
    sock.bind((source, 0))
sock.connect((host, port))
sock.settimeout(None)


def outgoing():
    try:
        while True:
            block = os.read(sys.stdin.fileno(), 65536)
            if not block:
                break
            sock.sendall(block)
        sock.shutdown(socket.SHUT_WR)
    except OSError:
        pass


threading.Thread(target=outgoing, daemon=True).start()
try:
    while True:
        block = sock.recv(65536)
        if not block:
            break
        view = memoryview(block)
        while view:
            sent = os.write(sys.stdout.fileno(), view)
            view = view[sent:]
finally:
    sock.close()
