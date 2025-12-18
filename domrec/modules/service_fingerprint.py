import socket
import ssl


def grab_banner(host, port, timeout=3):
    try:
        sock = socket.socket()
        sock.settimeout(timeout)
        sock.connect((host, port))

        # Kirim payload sederhana
        sock.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
        banner = sock.recv(1024).decode(errors="ignore")
        sock.close()

        return banner.strip()
    except:
        return None


def fingerprint_service(host, port):
    # HTTPS
    if port == 443:
        try:
            context = ssl.create_default_context()
            with socket.create_connection((host, port), timeout=3) as sock:
                with context.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    return f"TLS enabled | Cert CN: {cert.get('subject', '')}"
        except:
            return "TLS service (unknown)"

    banner = grab_banner(host, port)

    if banner:
        first_line = banner.splitlines()[0]
        return first_line

    return "Service detected (no banner)"
