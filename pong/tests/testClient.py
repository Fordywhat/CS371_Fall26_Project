# =================================================================================================
# Contributing Authors:	    Ford Cull
# Email Addresses:          Ford.Cull@uky.edu
# Date:                     11/26/26
# Purpose:                  Test client server connections without the overhead of the game
# Misc:                     -
# =================================================================================================

import socket

HOST = "127.0.0.1"
PORT = 5555

# Author: Ford Cull
# Purpose: Connect to the Pong server and verify the connection
# Pre: The Pong server is running and listening on the specified host and port
# Post: Connection is closed after the test
def test_connection(host: str, port: int) -> None:
    """Attempt to establish a connection with the server."""

    # Create an IPv4 TCP socket
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Attempt to connect to the server
        client.connect((host, port))

        print(f"Successfully connected to {host}:{port}")

    finally:
        client.close()
        print("Connection closed.")


if __name__ == "__main__":
    test_connection(HOST, PORT)