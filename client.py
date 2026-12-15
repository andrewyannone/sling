import socket
import hashlib

client_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
host = socket.gethostname()
port = 5555
client_object.connect((host,port))
print("CLIENT CONNECTED TO SERVER")
file = open('send.txt', 'rb')
data_receive = client_object.recv(1024)
user_accept = (data_receive.decode('utf-8'))
if user_accept.lower() == "y":
    data_receive = file.read()
    print(data_receive.decode('utf-8'))
    print("Sending...")
    sha_file = hashlib.sha256(data_receive)
    client_object.sendall(sha_file.digest())
    client_object.sendfile(file)
    data = file.read(1024)
    file.close()
    print("Done Sending.")
    client_object.close()
else:
    print("File Denied.")



    # client_object.send(b"DONE")

    # print(client_object.recv(1024))
    # client_object.shutdown()


