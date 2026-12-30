"""Helpers for transferring folders and files."""


from network import Connection, recv_exactly

FILE_MARKER = b"F"
FOLDER_MARKER = b"D"
FOLDER_END = b"E"
MAX_FILENAME_LENGTH = 1024

def parse_bytes_to_int(raw_size: bytes) -> int:
    """Convert raw file size bytes to an integer.

    Raises:
        ValueError: If file_size is not a number or is negative.

    """
    file_size = int(raw_size.decode("utf-8").strip())
    if file_size < 0:
        raise ValueError
    return file_size

def send_name_and_name_length(client_object: Connection, name: str) -> None:
    """Send the file name and size to the receiver."""
    encoded_name = name.encode("utf-8")
    len_name = str(len(encoded_name)).ljust(100).encode("utf-8")
    client_object.sendall(len_name)
    client_object.sendall(encoded_name)

def receive_name_and_name_length(conn: Connection) -> str:
    """Receive the file name and size from the client."""
    len_name = recv_exactly(conn, 100)
    if len_name == b"":
            msg = "Client disconnected."
            raise ConnectionError(msg)
    len_name = parse_bytes_to_int(len_name)
    if len_name > MAX_FILENAME_LENGTH:
          msg = "Filename too long."
          raise ValueError(msg)
    file_name = recv_exactly(conn, len_name)
    if file_name == b"":
                msg = "Client disconnected."
                raise ConnectionError(msg)
    return file_name.decode("utf-8")
