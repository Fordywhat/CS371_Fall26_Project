# =================================================================================================
# Contributing Authors:	    Ford Cull
# Email Addresses:          Ford.Cull@uky.edu
# Date:                     11/26/26
# Purpose:                  Test client server connections without the overhead of the game
# Misc:                     Can connect to the server and exchange hello/welcome/start messages
# =================================================================================================

import socket
import json


def receive_message(reader) -> dict | None:
    """Receive and decode one newline-delimited JSON message."""

    data = reader.readline()

    if not data:
        return None

    return json.loads(data.decode("utf-8"))


# Author: Ford Cull
# Purpose: Connect to the Pong server and exchange test messages
# Pre: The Pong server is running and listening on the specified host and port
# Post: Client disconnects after the test
def test_connection(host: str, port: int) -> None:
    """Connect to the server and test the PONG handshake."""

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((host, port))
        print(f"Connected to server at {host}:{port}")

        reader = client.makefile("rb")

        # Initiate the PONG handshake.
        hello = {"type": "hello"}
        client.sendall((json.dumps(hello) + "\n").encode("utf-8"))

        # Receive welcome.
        welcome = receive_message(reader)
        print(f"Received: {welcome}")

        if welcome is None or welcome.get("type") != "welcome":
            print("Invalid welcome message.")
            return

        print(f"Assigned player: {welcome['player']}")

        # Wait for the second player and receive start.
        print("Waiting for another player...")

        start = receive_message(reader)
        print(f"Received: {start}")

        if start is None or start.get("type") != "start":
            print("Invalid start message.")
            return

        print("Game is ready!")

        reader.close()

    finally:
        client.close()
        print("Disconnected from server.")


HOST = "127.0.0.1"
PORT = 5555

if __name__ == "__main__":
    test_connection(HOST, PORT)