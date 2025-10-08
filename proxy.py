# Proxy

import socket
import sys
import threading


"""
Basic Idea: Handles HTTP traffic
"""


port = 8001
ip = ''

max_conn = 5
buffer_size = 8196


class ProxyServer:
    def __init__(self, banned):
        self.banned = banned

    def connect(self, site):
        if '.' in site:
            for char in site:
                if char == '.':
                    pass