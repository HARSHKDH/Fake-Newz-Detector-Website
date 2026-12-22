import http.client
import ipaddress
import socket
import ssl
from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup

def fetch_public_article(url):
    for _ in range(4):
        parts = urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username or parts.password:
            raise ValueError('Only public HTTP/HTTPS article URLs are accepted.')
        port = parts.port or (443 if parts.scheme == 'https' else 80)
        if port != (443 if parts.scheme == 'https' else 80):
            raise ValueError('Non-standard ports are not supported.')
        addresses = socket.getaddrinfo(parts.hostname, port, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(x[4][0]).is_global for x in addresses):
            raise ValueError('Private or reserved network addresses are not allowed.')
        address = addresses[0][4][0]
        cls = http.client.HTTPSConnection if parts.scheme == 'https' else http.client.HTTPConnection
        conn = cls(parts.hostname, port, timeout=7)
        def connect():
            sock = socket.create_connection((address, port), timeout=7)
            if parts.scheme == 'https':
                sock = ssl.create_default_context().wrap_socket(sock, server_hostname=parts.hostname)
            conn.sock = sock
        conn.connect = connect
        try:
            path = parts.path or '/'
            if parts.query:
                path += '?' + parts.query
            conn.request('GET', path, headers={'User-Agent': 'Trinetra Article Reader', 'Accept': 'text/html,text/plain'})
            response = conn.getresponse()
            if response.status in (301,302,303,307,308):
                url = urljoin(url, response.getheader('Location', ''))
                continue
            if response.status != 200 or not response.getheader('Content-Type', '').startswith(('text/html','text/plain','application/xhtml+xml')):
                raise ValueError('Article could not be retrieved.')
            data = response.read(1_000_001)
            if len(data) > 1_000_000:
                raise ValueError('Article is too large.')
            soup = BeautifulSoup(data, 'html.parser')
            for tag in soup(['script','style','noscript','nav','footer','header']):
                tag.decompose()
            return ' '.join(soup.stripped_strings)[:8000]
        finally:
            conn.close()
    raise ValueError('Too many redirects.')
