# Messenger Server

import socket
import threading
"""
cd /Users/jinghuang/Desktop/python_spyder/Networking/
python3.7 messenger_server.py
python3.7 messenger_client.py
"""

"""
[EVENT] - Events that are shown to the server administrator
[SERVER] - Server messages sent to the client
[CLIENT] - Messages from the client sent to the server
"""

####################
# SETTINGS
####################

PORT = 5003
HEADER = 64
FORMAT = 'utf-8'
OUTPUT = print


####################
# COMMANDS
####################

client_commands = []


# Provides information about the command invocation
class Context:
    def __init__(self, client, server, address, *args):
        self.client = client
        self.server = server
        self.address = address
        self.args = args


# Command
def client_command(func):
    client_commands.append(func)
    return func


@client_command
def disconnect(ctx):
    # Broadcasting and displaying
    OUTPUT(f'[EVENT] Client {ctx.address} has disconnected. {threading.activeCount() - 2} client(s) are still connected')
    ctx.client.send('[SERVER] You have successfully disconnected from the server!'.encode(ctx.server.format))
    ctx.server.broadcast(
        f"[SERVER] Client '{ctx.server.get_client_info(ctx.client)['NICK']}' has disconnected from the server!",
        ctx.client
    )
    ctx.client.close()

    # Removing the address from the list of clients
    for address in ctx.server.activeClients:
        client = ctx.server.get_client_info(ctx.client)['CLIENT']
        if client == ctx.client:
            ctx.server.activeClients.pop(address)
            break

    return "BREAK"


@client_command
def nick(ctx):
    # Make sure nickname is valid
    if len(ctx.args) != 0 and all(ctx.args):
        new_nick = ' '.join(ctx.args)
        OUTPUT(
            f"[SERVER] Client '{ctx.server.get_client_info(ctx.client)['NICK']}' has changed their nickname to '{new_nick}'"
        )
        ctx.client.send(f"[SERVER] Your nickname has been set to '{new_nick}'".encode(ctx.server.format))
        ctx.server.broadcast(
            f"[SERVER] Client '{ctx.server.get_client_info(ctx.client)['NICK']}' has changed their nickname to '{new_nick}'",
            ctx.client
        )
        ctx.server.get_client_info(ctx.client)['NICK'] = new_nick
    else:
        ctx.client.send('[SERVER] ❌ | Please enter a nickname to set to'.encode(ctx.server.format))


# untested
@client_command
def dm(ctx):
    if not ctx.args:
        ctx.client.send('[SERVER] ❌ | Please enter a user to DM or set DM to'.encode(ctx.server.format))
        return

    client_info = ctx.server.get_client_info(ctx.client)

    receiver = ctx.args[0]
    for client in ctx.server.activeClients.values():  # each 'client' is the dictionary entry with the info for the actual client
        if receiver == client['NICK']:
            if client['CLIENT'] == ctx.client:
                ctx.client.send('[SERVER] ❌ | You cannot DM yourself'.encode(ctx.server.format))
                return
            if len(ctx.args) == 1:
                client_info['CURR_DM'] = client
                ctx.client.send(f'[SERVER] Set DM to \'{receiver}\''.encode(ctx.server.format))
                return
            else:
                client.send(f'[DM] {client_info["NICK"]}: {ctx.args[1:]}')
                return

    ctx.client.send(f'[SERVER] ❌ | Could not find user \'{receiver}\''.encode(ctx.server.format))



####################
# SERVER
####################


class Server:
    def __init__(self, *, port, format=FORMAT, header=HEADER, ip=socket.gethostbyname(socket.gethostname())):
        self.port = port
        self.format = format
        self.header = header
        self.ip = ip
        self.address = (ip, port)

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(self.address)

        self.activeClients = {}

    # Broadcast function #
    # Basically sends a message to all clients in the server #
    def broadcast(self, content, sender_client=None):
        for client_info in self.activeClients.values():
            client = client_info['CLIENT']
            if client != sender_client:
                # Technically it's the server sending the message, but it's put as CLIENT to avoid confusion
                client.send(str(content).encode(self.format))

    def get_client_info(self, client):
        for c in self.activeClients.values():
            if c['CLIENT'] == client:
                return c

    def handle_commands(self, content, client, address):   # message is command content
        for command in client_commands:
            if command.__name__ == content.split(' ')[0]:
                return command(
                    Context(
                        client, self, address, *tuple(content.split(' ')[1:])
                        )
                    )
        client.send(f"[SERVER] ❌ | Command '{content.split(' ')[0]}' was not found".encode(self.format))

    def handle_client(self, client, address):
        OUTPUT(f'[EVENT]: Client {address} has connected. {threading.activeCount() - 1} client(s) are connected')

        connected = True
        while connected:
            msg_len = client.recv(self.header).decode(self.format)  # BLOCKING
            if msg_len:
                msg_len = int(msg_len)
                try:
                    msg = client.recv(msg_len).decode(self.format)
                except BrokenPipeError:
                    disconnect(Context(client, self, address, None))
                    return
                if msg.startswith('!'):
                    action = msg[1:]
                    if self.handle_commands(action, client, address) == "BREAK":
                        return
                    continue

                nickname = self.activeClients[address]['NICK']
                if self.activeClients[address]['CURR_DM'] is not None:
                    OUTPUT(self.activeClients[address]['CURR_DM'])
                    OUTPUT(f"[DM] {nickname} -> {self.get_client_info(self.activeClients[address]['CURR_DM'])['NICK']}: {msg}")
                    self.get_client_info(client)['CURR_DM'].send(f'[DM] {nickname}: {msg}'.encode(self.format))
                else:
                    OUTPUT(f"[CLIENT] {nickname}: {msg}")
                    self.broadcast(f"[CLIENT] {nickname}: {msg}")

    def start(self):
        OUTPUT('[EVENT]: Server is starting')
        self.server.listen()
        OUTPUT(f'[EVENT]: Server is now listening on {self.ip}')
        while True:
            client, address = self.server.accept()  # BLOCKING
            self.broadcast(f'[SERVER] Client {address} has connected to the server')
            thread = threading.Thread(target=self.handle_client, args=(client, address))
            self.activeClients.update({address: {'CLIENT': client, 'NICK': f'{address}', 'CURR_DM': None}})
            thread.start()

    def __del__(self):
        self.server.close()

    def __enter__(self):
        self.start()

    def __exit__(self, exc_type, exc_value, traceback):
        self.server.close()
        return exc_type(exc_value)


with Server(port=PORT) as server:
    pass


