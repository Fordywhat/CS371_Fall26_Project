Contact Info
============

Group Members & Email Addresses:

    Ford Cull, Ford.Cull@uky.edu
    John Ross Baker, Ross.Baker@uky.edu

Versioning
==========

Github Link: https://github.com/Fordywhat/CS371_Fall26_Project/
Report Google Doc Link: https://docs.google.com/document/d/1l6UBhc52srgRcSJcU9rIf8eW6wr9TeU8vZo9KH3yq5g/edit?usp=sharing

Install Instructions
====================

Python 3.12 is recommended for compatibility with Pygame 2.5.2.

Run the following line to install the required libraries for this project:

`pip3 install -r requirements.txt`
or
'py -3.12 -m pip install -r requirements.txt' if multiple python versions are installed.

Run Instructions
====================

SERVER:
Navigate to the pong directory:
cd pong

Start the server:
py -3.12 pongServer.py

The server listens on port 5555.

CLIENT(s):
Navigate to the pong directory:
cd pong

Start the client:
py -3.12 pongClient.py

Repeat in a second local or remote terminal

For a local game, use the IPV4 loopback address (127.0.0.1) when prompted.

===============================================================
P.O.N.G. Protocol - Paddle Oriented Networked Gameplay Protocol
===============================================================

Communication protocol utilizes JSON packets to fascilitate the client-server communication

Message Types:
 - hello
 - welcome
 - start
 - update
 - disconnect

Hello:
 - Initial message from client after connection, acknowledging the connection
 - contains nothing but the message type

 {
    "type": "hello"
 }

Welcome:
 - Server response to client Hello
 - Contains which side the player will be representing (left or right) 

{
  "type": "welcome",
  "player": "left",
  "screen": {
    "width": 640,
    "height": 480
  }
}

Start:
 - Sent from server to client when two players connect
 - Contains the initial game state

{
  "type": "start",
  "player": "left",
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

Update:
 - Sent by client to server, and server to client
 - Contains paddle positions, ball position and velocity, scores,
   synchronization counter, and sound event counters.
 - The left client determines ball movement, collisions, and scores.
 - The right client synchronizes its game state with the left client.

{
  "type": "update",
  "player": "right",
  "sync": 3597,
  "paddles": {
    "left_y": 371,
    "right_y": 136
  },
  "ball": {
    "x": 107,
    "y": 473,
    "vx": -5,
    "vy": -5
  },
  "score": {
    "left": 2,
    "right": 2
  },
  "sounds": {
    "point": 4,
    "bounce": 27
  }
}

Disconnect:
 - Sent from the server when a player disconnects.
 - Notifies the remaining client to end the game.

{
    "type": "disconnect",
    "player": "left"
}

Client Responsibilities
========================
Left Client: Calculate ball physics, calculate scores, left paddle
Right Client: Display ball, display scores, right paddle
Server: Relay game-state between clients