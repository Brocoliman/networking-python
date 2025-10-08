# Rock Paper Scissors Server

import socket
import time  # time.sleep used after each msg sent to client; this is used to avoid overloading cache


HEADER = 64
FORMAT = 'utf-8'

PORT = 5007
IP = socket.gethostbyname(socket.gethostname())
ADDRESS = (IP, PORT)


# Server Class
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(ADDRESS)  # Bind the server to an address, opposed to connecting to one


"""
Player A is operated by this program
Player B is operated by the client program
The server (which operates the rps engine) is also operated by this program
"""


a_score = 0
b_score = 0


# Rock Paper Scissors Engine
def extract_res(msg):
    if 'rock' in msg.lower():
        return 'rock'
    elif 'paper' in msg.lower():
        return 'paper'
    elif 'scissors' in msg.lower():
        return 'scissors'
    elif 'quit' in msg.lower() or 'exit' in msg.lower():
        return 'quit'
    elif 'r' in msg.lower():
        return 'rock'
    elif 'p' in msg.lower():
        return 'paper'
    elif 's' in msg.lower():
        return 'scissors'
    else:
        return 'invalid'


def rps_conditional(a, b):
    a, b = extract_res(a), extract_res(b)

    if a == 'invalid':
        return 'Invalid: a'

    if b == 'invalid':
        return 'Invalid: b'

    if a == 'rock' and b == 'scissors':
        return 'Winner: a'
    elif a == 'rock' and b == 'paper':
        return 'Winner: b'
    elif a == 'paper' and b == 'rock':
        return 'Winner: a'
    elif a == 'paper' and b == 'scissors':
        return 'Winner: b'
    elif a == 'scissors' and b == 'paper':
        return 'Winner: a'
    elif a == 'scissors' and b == 'rock':
        return 'Winner: b'
    elif a == b:
        return 'Tie'


# Main Function
def broadcast(msg, client):
    print(msg)
    client.sendall(msg.encode(FORMAT))
    time.sleep(0.1)


def handle_client(conn, addr):
    global a_score
    global b_score

    while True:
        a_msg = input('[SERVER] Your Turn\n')

        conn.sendall('[SERVER] Your Turn\n'.encode(FORMAT))
        time.sleep(0.1)

        b_msg_len = int(conn.recv(HEADER).decode(FORMAT))  # BLOCKING
        b_msg = conn.recv(b_msg_len).decode(FORMAT)

        broadcast(f"[CLIENT] Player A: {extract_res(a_msg)} - {a_msg}", conn)
        broadcast(f"[CLIENT] Player B: {extract_res(b_msg)} - {b_msg}", conn)

        res = rps_conditional(a_msg, b_msg)

        a_res = ''
        b_res = ''

        if res == 'Winner: a':
            a_score += 1
            a_res = f'You won!'
            b_res = f'You lost...'
        elif res == 'Winner: b':
            b_score += 1
            a_res = 'You lost...'
            b_res = 'You won!'
        elif res == 'Invalid: a':
            a_score -= 1
            a_res = 'Invalid move...'
            b_res = 'Other player entered invalid move.'
        elif res == 'Invalid: b':
            b_score -= 1
            a_res = 'Other player entered invalid move.'
            b_res = 'Invalid move...'
        elif res == 'Tie':
            a_res = 'Tie.'
            b_res = 'Tie.'

        print(f'[SERVER] {a_res}')
        conn.sendall(f'[SERVER] {b_res}'.encode(FORMAT))
        time.sleep(0.1)

        broadcast(f'Player A Score: {a_score}\nPlayer B Score: {b_score}', conn)


# Main Process
def main():
    server.listen()  # Start listening to connections

    print('[SERVER] Waiting for client to join')
    client, address = server.accept()
    broadcast('[SERVER] Game has started', client)

    print('[SERVER] You are player A')
    client.sendall('[SERVER] You are player B'.encode(FORMAT))

    handle_client(client, address)

    server.close()


try:
    main()
except Exception:
    server.close()

