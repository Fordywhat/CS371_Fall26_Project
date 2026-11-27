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
# Purpose: Connect to the Pong server and exchange test messages
# Pre: The Pong server is running and listening on the specified host and port
# Post: Client disconnects after the test
def test_connection(host: str, port: int) -> None:
    """Connect to the server and send test messages."""

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Establish connection with server
        client.connect((host, port))
        print(f"Connected to server at {host}:{port}")

        # Send messages until the user chooses to disconnect
        while True:
            message = input("Enter message (or 'quit' to disconnect): ")

            if message.lower() == "quit":
                break

            # Encode the message into bytes and send it
            client.sendall(message.encode("utf-8"))

    except ConnectionRefusedError:
        print("Connection refused. Is the server running?")

    except OSError as error:
        print(f"Connection error: {error}")

    finally:
        client.close()
        print("Disconnected from server.")


if __name__ == "__main__":
    test_connection(HOST, PORT)