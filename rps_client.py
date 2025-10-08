# Rock Paper Scissors Client

import socket
import threading


HEADER = 64
FORMAT = 'utf-8'

PORT = 5007
IP = socket.gethostbyname(socket.gethostname())
ADDRESS = (IP, PORT)


# Find server
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.connect(ADDRESS)  # Connect to the server instead of binding it to an address


# IO

def send(msg):
    message = msg.encode(FORMAT)
    msg_length = len(message)
    send_length = str(msg_length).encode(FORMAT)
    send_length += b' ' * (HEADER - len(send_length))
    server.send(send_length)
    server.sendall(message)


def broadcast(msg):
    print(msg)
    server.send(msg.encode(FORMAT))


def receive():
    while True:
        msg = server.recv(2048).decode(FORMAT)

        if msg == '[SERVER] Your Turn\n':
            send(input(msg))
        else:
            print(msg)


# Main Process
def main():
    receiving = threading.Thread(target=receive)
    receiving.start()


main()
