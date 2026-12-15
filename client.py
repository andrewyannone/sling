import socket
import hashlib
import sys
from pathlib import Path


client_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
host = sys.argv[1]
file_name = sys.argv[2]
port = 5555
client_object.connect((host,port))
print("CLIENT CONNECTED TO SERVER")
print("Server Address: ",sys.argv[1])
print("File: ", sys.argv[2])
while True:
    file_name_sent = Path(file_name).name.encode('utf-8').ljust(100)
    client_object.sendall(file_name_sent)
    file = open(file_name, 'rb')
    data_receive = client_object.recv(1024)
    user_accept = (data_receive.decode('utf-8'))
    if user_accept.lower() == "y":
        data_receive = file.read()
        len_file = str(len(data_receive)).ljust(100).encode('utf-8')
        client_object.sendall(len_file)
        print("Sending...")
        sha_file = hashlib.sha256(data_receive)
        client_object.sendall(sha_file.digest())
        client_object.sendfile(file)
        data = file.read(1024)
        file.close()

    else:
        print("File Denied.")
    more_files = input("Send more files? (y/n)")
    if more_files.lower() == 'n':
        break
    else:
        file_name = input("What file do you want to send next?")
print("Done Sending.")
client_object.close()






