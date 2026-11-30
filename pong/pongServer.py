# =================================================================================================
# Contributing Authors:	    Ford Cull, John Ross Baker
# Email Addresses:          Ford.Cull@uky.edu, Ross.Baker@uky.edu
# Date:                     11/29/26
# Purpose:                  File contains server-side connection for this implementation of pong
# Misc:                     Uses TCP sockets and JSON
# =================================================================================================

import socket
import threading

from assets.code.helperCode import *

# Use this file to write your server logic
# You will need to support at least two clients
# You will need to keep track of where on the screen (x,y coordinates) each paddle is, the score 
# for each player, and where the ball is, and relay that to each client
# I suggest you use the sync variable in pongClient.py to determine how out of sync your two
# clients are and take actions to resync the games


# Author: Ford Cull, John Ross Baker
# Purpose: Manage an individual client connection and relay game updates.
# Pre: A client has connected and has been assigned a paddle.
# Post: The connection is closed, the opponent is notified,
#       and the server state is reset when both clients disconnect.
def handle_client(
    client_socket: socket.socket,
    client_address: tuple[str, int],
    player: str,
    connected_clients: dict[str, socket.socket],
    ready_clients: set[str],
    clients_lock: threading.Lock,
    start_event: threading.Event,
    start_state: dict[str, bool]
) -> None:
    """Handle communication with an individual client."""

    print(f"Handling client {client_address} representing the {player} paddle.")

    reader = client_socket.makefile("rb")

    try:
        # Wait for the client's initial message.
        data = reader.readline()

        message = decode_message(data)

        # Make sure the client sent a hello.
        if message.get("type") != "hello":
            print(f"{client_address} sent something that was not a hello")
            return
        
        print(f"Received hello from {player} player.")

        # Send the welcome message.
        welcome_message = {
            "type": "welcome",
            "player": player,
            "screen": {
                "width": SCREEN_WIDTH,
                "height": SCREEN_HEIGHT
            }
        }

        send_message(client_socket, welcome_message)

        print(f"Sent welcome to {player} player.")

        # Register this client as ready.
        start_recipients = None

        with clients_lock:
            ready_clients.add(player)

            # If both players are ready, prepare the start messages.
            if len(ready_clients) == 2 and not start_state["sent"]:
                start_state["sent"] = True
                start_recipients = list(connected_clients.items())
                start_event.set()

        # Wait for the other player to finish connecting.
        if start_recipients is None:
            start_event.wait()

            with clients_lock:
                game_started = (start_state["sent"] and len(ready_clients) == 2)

            if not game_started:
                return

        else:
            # Send each player their own start message.
            for recipient_player, recipient_socket in start_recipients:
                start_message = {
                    "type": "start",
                    "player": recipient_player,
                    "sync": 0,
                    "paddles": {
                        "left_y": 240,
                        "right_y": 240
                    },
                    "ball": {
                        "x": 320,
                        "y": 240,
                        "vx": -5,
                        "vy": 0
                    },
                    "score": {
                        "left": 0,
                        "right": 0
                    }
                }

                send_message(recipient_socket, start_message)

                print(f"Sent start message to {recipient_player} player.")

        # Receive and process game state updates from the client.
        while True:
            data = reader.readline()

            # Stop receiving messages if the client disconnects.
            if not data:
                break

            message = decode_message(data)

            if message.get("type") == "update":

                # Determine which player should receive the update.
                if player == "left":
                    opponent = "right"
                else:
                    opponent = "left"

                # Safely access the opponent's socket.
                with clients_lock:
                    opponent_socket = connected_clients.get(opponent)

                # Forward the game state to the connected opponent.
                if opponent_socket is not None:
                    send_message(opponent_socket, message)

    except OSError:
        # Handle unexpected client disconnections.
        print(f"Connection lost: {client_address}")

    finally:
        reader.close()
        client_socket.close()

        # Remove the disconnected player and locate their opponent.
        with clients_lock:
            if connected_clients.get(player) is client_socket:
                del connected_clients[player]

            # Reset the game state when both players have disconnected.
            if not connected_clients:
                ready_clients.clear()
                start_state["sent"] = False
                start_event.clear()

            if player == "left":
                opponent = "right"
            else:
                opponent = "left"

            opponent_socket = connected_clients.get(opponent)

        # Notify the remaining player that their opponent disconnected.
        if opponent_socket is not None:
            try:
                send_message(opponent_socket, {
                    "type": "disconnect",
                    "player": player
                })
            except OSError:
                pass

        print(f"Connection closed: {client_address}")


# Author: Ford Cull
# Purpose: Start the server, set up a socket to accept connections, and exchange game states between clients
# Pre: Called to initialize the server, taking the host and port as args
# Post: Server continues accepting connections until interrupted
def start_server(host: str, port: int) -> None:
    """Create the server socket and listen for incoming clients."""

    # Create an IPv4 TCP socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Allow the server to reuse its address after a restart.
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # Bind the socket to our host address and port
    server.bind((host, port))

    # Begin listening for incoming connections
    server.listen()

    print(f"Server listening on {host}:{port}")

    # Track connected clients and ready clients across threads
    connected_clients: dict[str, socket.socket] = {}
    ready_clients: set[str] = set()

    # Create a thread lock to avoid race conditions
    clients_lock = threading.Lock()

    # Create an event to signal when the game can start
    start_event = threading.Event()
    start_state = {"sent": False}

    while True:
        # Wait for a client to connect
        client_socket, client_address = server.accept()

        print(f"Connection received from {client_address}")

        # Assign a player side based on connection order.
        with clients_lock:
            if "left" not in connected_clients:
                player = "left"
            elif "right" not in connected_clients:
                player = "right"
            else:
                player = None

            if player is not None:
                connected_clients[player] = client_socket

        # Reject connections when both player slots are occupied.
        if player is None:
            print("Server full. Rejecting connection.")
            client_socket.close()
            continue

        print(f"{client_address} Connected and Assigned {player} paddle.")

        # Create a new thread to handle this client
        client_thread = threading.Thread(
            target=handle_client,
            args=(
                client_socket,
                client_address,
                player,
                connected_clients,
                ready_clients,
                clients_lock,
                start_event,
                start_state
            )
        )

        client_thread.start()

# Hard Coded Constants

HOST = "0.0.0.0"
PORT = 5555

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480

if __name__ == "__main__":
    start_server(HOST, PORT)