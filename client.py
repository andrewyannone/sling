"""Sends a file to a server.

Sends a request to a server, waits for an approval,
and sends the file to the Server along with a sha-256 fingerprint
to allow the server to verify the file. Then asks the user if they
want to send more files and repeats the steps if yes.
"""

import hashlib
import socket
import sys
from pathlib import Path

client_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
host = sys.argv[1]
file_name = Path(sys.argv[2]).expanduser()
port = 5555
client_object.connect((host, port))
print("CLIENT CONNECTED TO SERVER")
print("Server Address: ", host)
print("File: ", file_name)
while True:
    if not file_name.is_file():
        file_name = Path(
            input("File does not exist. Enter a new file name. "),
        ).expanduser()
        continue
    # Basename only, space-padded to 100 bytes.
    file_name_sent = file_name.name.encode("utf-8").ljust(100)
    client_object.sendall(file_name_sent)
    with file_name.open("rb") as file:
        data_receive = client_object.recv(1024)
        if data_receive == b"":
            print("Server disconnected.")
            break
        user_accept = data_receive.decode("utf-8")
        if user_accept.lower() == "y":
            # Read into memory to get the size and digest.
            data_receive = file.read()
            len_file = str(len(data_receive)).ljust(100).encode("utf-8")
            client_object.sendall(len_file)
            print("Sending...")
            sha_file = hashlib.sha256(data_receive)
            client_object.sendall(sha_file.digest())
            # sendfile() starts at offset 0, regardless of the read() above.
            client_object.sendfile(file)

        else:
            print("File Denied.")
    more_files = input("Send more files? (y/n)")
    if more_files.lower() == "n":
        break
    else:
        file_name = Path(input("What file do you want to send next?")).expanduser()
print("Done Sending.")
client_object.close()
