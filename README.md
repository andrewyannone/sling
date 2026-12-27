# sling
sling is an airdrop style cli tool for sending files or folders from  client to server,with the receiver's approval,
 and verifying the transferred file with a sha-256 fingerprint.

## How it works
1. Client connects to server
2. Server asks whether to accept the file or folder, once for a whole folder.
3. Server asks the destination to save the file to or saves to  ~/Downloads if no input is given
4. Client sends sha-256 fingerprint and file to server
5. Server compares the sha-256 fingerprint to its own to verify the file contents.
6. If the connection drops, the server keeps what it got as a .part file. If the same file is sent again, it resumes from where it left off.
7. Client asks if user wants to send more files or folders. If yes, repeats steps 2-5, if no, client closes the connection.

## Setup
Requires Python 3.14 or newer.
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

Open a second terminal and start the client. In the server terminal, use the arrow keys to choose **Accept**, **Decline** or **Quit**, then press Enter.
```bash
python3 client.py <server address> <file or folder>
```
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
- Only use it on a trusted local network. Nothing is encrypted and the sender isn't authenticated.

- The server handles one client at a time. 

- Filenames max out at 100 bytes. 