# sling
sling is an airdrop style cli tool for sending files from  client to server,with the receiver's approval,
 and verifying the transferred file with a sha-256 fingerprint.

## How it works
1. Client connects to server
2. Server asks whether to accept the file
3. Server asks the destination to save the file to or saves to  ~/Downloads if no input is given
4. Client sends sha-256 fingerprint and file to server
5. Server compares the sha-256 fingerprint to its own to verify the file contents.
6. Client asks if user wants to send more files. If yes, repeats steps 2-5, if no, client closes the connection.

## How to run
Create a file to send, type some text
in it and save.

```bash
nano send.txt
```

Open a terminal and start the server.
```bash
python3 main.py
```

Open a second terminal and start the client, and type
'y' in the server terminal.
```bash
python3 client.py <server address> <file>
```
