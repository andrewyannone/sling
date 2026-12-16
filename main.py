"""Receives a file from a client.

Receives a request to send a file from a client, allows the user to approve
or deny the request, and if approved, receives the file and verifies it with a
sha-256 fingerprint.
"""
import hashlib
import socket
from pathlib import Path

# Fixed sizes, matching what client.py sends: the file name and the file size
# are each padded to 100 bytes, and a SHA-256 fingerprint is always 32 bytes.
# Without fixed sizes the server couldn't tell where one part ends and the
# next begins, because TCP delivers one continuous stream.

server_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)

# Using this computer's name lets another computer on the network reach it.
host = socket.gethostname()
port = 5555  # the client must use the same number
server_object.bind((host, port))
server_object.listen(1)
# accept() waits here, then returns a second socket just for this client.
conn, addr = server_object.accept()

print("Got connection from", addr)
while True:
    file_received_path = None
    try:
        received_file_name = conn.recv(100)
        # An empty result means the client closed the connection.
        if received_file_name == b"":
            break
        received_file_name = received_file_name.decode("utf-8")
        received_file = received_file_name.strip()  # remove the padding
        file_accept = input(f"Accept {received_file}? (y/n)")
        conn.sendall(file_accept.encode("utf-8"))
        if file_accept.lower() == "y":
            destination = input("Where do you want to save?")
            if not destination:
                destination = str(Path.home()) + "/Downloads"
            received_file = Path(destination).expanduser()/received_file
            with Path(received_file).open("wb") as file:
                file_received_path = received_file
                print("Receiving...")
                file_size = conn.recv(100)
                if file_size == b"":
                    print(f"Client {addr} disconnected.")
                    Path(file_received_path).unlink()
                    break
                else:
                    file_size = int(file_size.decode("utf-8").strip())
                bytes_left = file_size
                fingerprint = conn.recv(32)
                # Count down so we stop exactly at the end of this file and don't
                # read into the next one.
                while bytes_left != 0:
                    data = conn.recv(min(1024, bytes_left))
                    file.write(data)
                    if not data:
                        break
                    bytes_left -= len(data)
                # Bytes are still missing: cut off, so don't keep half a file.
                if bytes_left:
                    print(f"Client {addr} disconnected.")
                    Path(file_received_path).unlink()
                    break

            # Checked only after the writing block ends, so the whole file is on disk.
            print("Done Receiving.")
            with Path(received_file).open("rb") as file_received:
                expected_file = hashlib.sha256(file_received.read()).digest()
                if fingerprint == expected_file:
                    print("Verified.")
                else:
                    print("Corrupted File.")

        else:
            print("Done.")

    except ConnectionResetError:
        print(f"Client {addr} disconnected before the transfer finished.")
        if file_received_path:
            Path(file_received_path).unlink()
        break

conn.close()
server_object.close()
