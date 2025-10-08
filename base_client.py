# Client Base

import socket  # Socket
import threading  # Allow to receive and send messages at the same time


HEADER = 64
FORMAT = 'utf-8'

PORT = 5005
IP = socket.gethostbyname(socket.gethostname())
ADDRESS = (IP, PORT)


# Find server
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.connect(ADDRESS)  # Connect to the server instead of binding it to an address


# Send an amount of bytes
def send(msg):
    message = msg.encode(FORMAT)
    msg_length = len(message)
    send_length = str(msg_length).encode(FORMAT)
    send_length += b' ' * (HEADER - len(send_length))
    server.send(send_length)
    server.send(message)


# Receive an amount of bytes
def receive():
    while True:
        print("Server: " + server.recv(2048).decode(FORMAT))


receiving = threading.Thread(target=receive)
receiving.start()


# Main Process
def main():
    while True:
        send(input())


main()