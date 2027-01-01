"""Sends a file to a server.

Sends a request to a server, waits for an approval,
and sends the file to the Server along with a sha-256 fingerprint
to allow the server to verify the file. Then asks the user if they
want to send more files and repeats the steps if yes.
"""

import socket
import ssl
import sys
from pathlib import Path

import questionary

from certificate import certificate_fingerprint
from network import recv_exactly
from paths import existing_file, expand_path
from sender import send_file, send_folder

if __name__ == "__main__":
    MIN_SYS_ARGV_LENGTH = 3
    if len(sys.argv) < MIN_SYS_ARGV_LENGTH:
        print("Usage: python3 client.py <server address> <file>")
        sys.exit(1)
    client_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
    host = sys.argv[1]
    file_name = expand_path(sys.argv[2])
    port = 5555
    saved_certificate = Path("receivers") / f"{host}.pem"
    try:
        if not saved_certificate.exists():
            certificate = ssl.get_server_certificate((host, port))
            print(f"First time connecting to {host}.")
            print(f"Fingerprint: {certificate_fingerprint(certificate)}")
            trusted = questionary.confirm(
                "Does it match the receiver's screen?", default=False,
            ).ask()
            if not trusted:
                print("Receiver not trusted.")
                client_object.close()
                sys.exit(1)
            saved_certificate.parent.mkdir(exist_ok=True)
            saved_certificate.write_text(certificate)
        context = ssl.create_default_context(cafile=saved_certificate)
        client_object.connect((host, port))
        client_object = context.wrap_socket(client_object, server_hostname=host)
    except ConnectionRefusedError:
        print("Connection refused. Check if server is running.")
        client_object.close()
        sys.exit(1)
    except socket.gaierror:
        print("Address not found.")
        client_object.close()
        sys.exit(1)
    except ssl.SSLCertVerificationError:
        print("Certificate does not match receiver. If this is a trusted device,",
              f"delete {saved_certificate} and reconnect.")
        client_object.close()
        sys.exit(1)
    except TimeoutError:
        print("Connection timed out.")
        client_object.close()
        sys.exit(1)
    except OSError:
        print("Could not connect.")
        client_object.close()
        sys.exit(1)
    code = input("Please input the code: ").encode("utf-8").ljust(100)
    try:
        client_object.sendall(code)
        answer = recv_exactly(client_object, 1)
    except ConnectionError:
        print("Receiver disconnected.")
        client_object.close()
        sys.exit(1)
    if answer == b"":
        print("Receiver disconnected.")
        client_object.close()
        sys.exit(1)
    if answer != b"1":
        print("Code not authenticated.")
        client_object.close()
        sys.exit(1)
    print("CLIENT CONNECTED TO SERVER")
    print("Server Address: ", host)
    print("File: ", file_name)
    while True:
        if file_name.is_dir():
            connected = send_folder(client_object, file_name, host)
        else:
            file_name = existing_file(file_name)
            connected = send_file(client_object, file_name, host)
        if not connected:
            break
        more_files = questionary.select(
            "Anything else to send?",
            choices=["Send more files", "Finish"],
        ).ask()
        if more_files == "Finish" or more_files is None:
            break
        else:
            file_name = expand_path(input("What file do you want to send next?"))
    print("Connection closed.")
    client_object.close()
