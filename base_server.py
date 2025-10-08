# Server Base

import socket  # Socket
import threading  # Handle multiple clients


HEADER = 64
FORMAT = 'utf-8'

PORT = 5005
IP = socket.gethostbyname(socket.gethostname())
ADDRESS = (IP, PORT)


# Server Class
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(ADDRESS)  # Bind the server to an address, opposed to connecting to one

server.listen()  # Start listening to connections


def handle_client(conn, addr):
    while True:
        msg_len = conn.recv(HEADER).decode(FORMAT)  # BLOCKING
        if msg_len:
            # Demo: Receives the size of message and the the content, and then prints it
            msg_len = int(msg_len)
            msg = conn.recv(msg_len).decode(FORMAT)
            print(f"Client {addr}: " + msg)

            # Demo: Send back message to client
            conn.send(f'You said \'{msg}\''.encode(FORMAT))


# Main Process
while True:  # Listen and handle a client
    client, address = server.accept()  # BLOCKING
    handler = threading.Thread(target=handle_client, args=(client, address))
    handler.start()


