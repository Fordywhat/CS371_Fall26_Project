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


# Author: Ford Cull
# Purpose: Handle an individual client's connection
# Pre: A client has connected to the server and its socket is provided
# Post: Client connection is closed and removed from the connected clients
def handle_client(
    client_socket: socket.socket,
    client_address: tuple[str, int],
    connected_clients: set[socket.socket],
    clients_lock: threading.Lock
) -> None:
    """Handle communication with an individual client."""

    print(f"Handling client {client_address}")

    try:
        while True:
            # Wait for data from this client
            data = client_socket.recv(1024)

            # An empty message indicates that the client disconnected
            if not data:
                break

            print(f"Received from {client_address}: {data}")

    except ConnectionResetError:
        print(f"Client {client_address} disconnected unexpectedly")

    finally:
        # Close the client socket
        client_socket.close()

        # Remove the client from the connected clients
        with clients_lock:
            connected_clients.remove(client_socket)

        print(f"Connection closed: {client_address}")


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

    # Track connected clients across threads
    connected_clients: set[socket.socket] = set()

    # Create a thread lock to avoid race conditions
    clients_lock = threading.Lock()

    while True:
        # Wait for a client to connect
        client_socket, client_address = server.accept()

        print(f"Connection received from {client_address}")

        # Enforce two-player limit
        with clients_lock:
            if len(connected_clients) >= 2:
                print("Server full. Rejecting connection.")
                client_socket.close()
                continue

            connected_clients.add(client_socket)
            print("Server has room. Accepting connection.")

        # Create a new thread to handle this client
        client_thread = threading.Thread(
            target=handle_client,
            args=(client_socket, client_address, connected_clients, clients_lock)
        )

        client_thread.start()


HOST = "0.0.0.0"
PORT = 5555

if __name__ == "__main__":
    start_server(HOST, PORT)