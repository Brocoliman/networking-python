# Messenger Client

import socket
import threading

# cd /Users/jinghuang/Desktop/python_spyder/Networking/
# python3.7 messenger_server.py
# python3.7 messenger_client.py

PORT = 5003
HEADER = 64
FORMAT = 'utf-8'
OUTPUT = print

IP = socket.gethostbyname(socket.gethostname())
ADDRESS = (IP, PORT)

DISCONNECT_MSG = '!disconnect'

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.connect(ADDRESS)

CONNECTED = True


def send(msg):
    message = msg.encode(FORMAT)
    msg_length = len(message)
    send_length = str(msg_length).encode(FORMAT)
    send_length += b' ' * (HEADER - len(send_length))
    server.send(send_length)
    server.send(message)


def receive():
    while CONNECTED:
        OUTPUT(server.recv(2048).decode(FORMAT))


receiveThread = threading.Thread(target=receive)
receiveThread.start()

OUTPUT("[SERVER] Send Message by typing: ")
while True:
    msg = input()
    send(msg)

    if msg == DISCONNECT_MSG:
        CONNECTED = False
        break


