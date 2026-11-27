Contact Info
============

Group Members & Email Addresses:

    Ford Cull, ford.cull@uky.edu
    John Ross Baker, jrba304@uky.edu

Versioning
==========

Github Link: https://github.com/Fordywhat/CS371_Fall26_Project/
Report Google Doc Link: https://docs.google.com/document/d/1l6UBhc52srgRcSJcU9rIf8eW6wr9TeU8vZo9KH3yq5g/edit?usp=sharing

Install Instructions
====================

Run the following line to install the required libraries for this project:

`pip3 install -r requirements.txt`

P.O.N.G. Protocol - Paddle Oriented Networked Gameplay Protocol
===============================================================

Communication protocol utilizes JSON packets to fascilitate the client-server communication

Message Types:
 - hello
 - welcome
 - start
 - update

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
  }
}

Known Bugs
==========
- The server doesn't work because the logic isn't yet written.
- The game client doesn't speak to the server.