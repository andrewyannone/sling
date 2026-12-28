# sling
sling is an airdrop style cli tool for sending files or folders from  client to server,with the receiver's approval,
 and verifying the transferred file with a sha-256 fingerprint.

## How it works
1. Client connects to server over an encrypted connection (TLS) and signs in with the code shown on the server.
2. Server asks whether to accept the file or folder, once for a whole folder.
3. Server asks the destination to save the file to or saves to  ~/Downloads if no input is given
4. Client sends sha-256 fingerprint and file to server
5. Server compares the sha-256 fingerprint to its own to verify the file contents.
6. If the connection drops, the server keeps what it got as a .part file. If the same file is sent again, it resumes from where it left off.
7. Client asks if user wants to send more files or folders. If yes, repeats steps 2-5, if no, client closes the connection.

## Setup
Requires Python 3.14 or newer and openssl.
1. Make a virtual environment

```bash
python3 -m venv .venv
```

2. Turn on virtual environment

```bash
source .venv/bin/activate
```

3. Install dependencies

```bash
pip install questionary rich
```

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

The first time it runs, the server makes two files in the sling folder:
- `cert.pem ` lets the client check it's talking to the right server. If the client
is on another computer, copy this file to its sling folder.
- `key.pem` is private. Never share it.

Open a second terminal and start the client and type in the code from the server terminal.

 In the server terminal, use the arrow keys to choose **Accept**, **Decline** or **Quit**, then press Enter.
```bash
python3 client.py <server address> <file or folder>
```

For the server address, use the server computer's name. Run `hostname` on the server to see it. An IP address won't work, because the certificate is made for the name.

## Running the tests
Install the test tools. 

```bash
pip install pytest hypothesis
```

Run the tests from the sling folder.

```bash
python3 -m pytest
```

## Limitations
- Only use it on a trusted local network.

- The server handles one client at a time. 

- Filenames max out at 100 bytes. 