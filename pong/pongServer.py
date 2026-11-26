# =================================================================================================
# Contributing Authors:	    Ford Cull
# Email Addresses:          Ford.Cull@uky.edu
# Date:                     11/26/26
# Purpose:                  This file contains the server-side connection for this implementation of pong
# Misc:                     -
# =================================================================================================

import socket
import threading

# Use this file to write your server logic
# You will need to support at least two clients
# You will need to keep track of where on the screen (x,y coordinates) each paddle is, the score 
# for each player, and where the ball is, and relay that to each client
# I suggest you use the sync variable in pongClient.py to determine how out of sync your two
# clients are and take actions to resync the games

HOST = "0.0.0.0"
PORT = 5555 # Temporarily Hardcoded

# Author: Ford Cull
# Purpose: Start the server, set up a socket to accept connections, and exchange game states between clients
# Pre: Called to initialize the server, taking the host and port as args
# Post: Server continues accepting connections until interrupted
def start_server(host: str, port: int) -> None:
    """Create the server socket and listen for incoming clients."""

    # Create an IPv4 TCP socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Bind the socket to our host address and port
    server.bind((host, port))

    # Begin listening for incoming connections
    server.listen()

    print(f"Server listening on {host}:{port}")

    while True:
        # Wait for a client to connect
        client_socket, client_address = server.accept()

        print(f"Connection received from {client_address}")

        # Close the connection
        client_socket.close()


if __name__ == "__main__":
    start_server(HOST, PORT)