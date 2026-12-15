import socket
import pathlib
import hashlib
import sys

# Create a host object
server_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)

host = socket.gethostname() # Get local machine name
port = 5555 # Reserve a port
server_object.bind((host, port)) # Bind to the port
server_object.listen(1) # Wait for client connection
conn, addr = server_object.accept() # Establish connection with client

print("Got connection from", addr)
received_file_name = conn.recv(100)
received_file_name = received_file_name.decode('utf-8')
received_file = received_file_name.strip()
file_accept = input(f"Accept {received_file}? (y/n)")
conn.sendall(file_accept.encode('utf-8'))
if file_accept.lower() == "y":
    destination = input("Where do you want to save?")
    if not destination:
        destination = str(pathlib.Path.home())+"/Downloads"
    received_file = destination+"/"+received_file
    file = open(received_file, "wb")
    print("Receiving...")
    fingerprint = conn.recv(32)
    while True:
        data = conn.recv(1024)
        file.write(data)
        if not data:
            print("Done Receiving.")
            file.close()
            break
    file_received = open(received_file, "rb").read()
    expected_file = hashlib.sha256(file_received).digest()
    if fingerprint == expected_file:
        print("Verified.")
    else:
        print("Corrupted File.")

else:
    print("Done.")
conn.send(b"Thank you for connecting.")
# conn.shutdown(2)
conn.close()
server_object.close()




#     print("SERVER CONNECTED TO CLIENT")
#
#     connection_object.send(b"type the message")
#
#     data_receive = connection_object.recv(1024)
#
#     while data_receive != b'stop' and data_receive != b'':
#         print("{}: {}".format("CLIENT MESSAGE: ", data_receive.decode('utf-8')))
#         server_input = random.choice(string.ascii_letters)
#         connection_object.send(server_input.encode('utf-8'))
#         data_receive = connection_object.recv(1024)
#         print(data_receive)




