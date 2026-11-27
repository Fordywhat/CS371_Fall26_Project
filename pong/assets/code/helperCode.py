# You don't need to edit this file at all unless you really want to
import pygame

# Required for network communication and JSON messages.
import socket
import json

# This draws the score to the screen
def updateScore(lScore:int, rScore:int, screen:pygame.surface.Surface, color, scoreFont:pygame.font.Font) -> pygame.Rect:
    textSurface = scoreFont.render(f"{lScore}   {rScore}", False, color)
    textRect = textSurface.get_rect()
    screenWidth = screen.get_width()
    textRect.center = ((screenWidth/2)+5, 50)
    return screen.blit(textSurface, textRect)

class Paddle:
    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = rect
        self.moving = ""
        self.speed = 5

class Ball:
    def __init__(self, rect:pygame.Rect, startXvel:int, startYvel:int) -> None:
        self.rect = rect
        self.xVel = startXvel
        self.yVel = startYvel
        self.startXpos = rect.x
        self.startYpos = rect.y
    
    def updatePos(self) -> None:
        self.rect.x += self.xVel
        self.rect.y += self.yVel
    
    def hitPaddle(self, paddleCenter:int) -> None:
        self.xVel *= -1
        self.yVel = (self.rect.center[1] - paddleCenter)//2
    
    def hitWall(self) -> None:
        self.yVel *= -1
    
    def reset(self, nowGoing:str) -> None:
        # nowGoing  The direction the ball should be going after the reset
        self.rect.x = self.startXpos
        self.rect.y = self.startYpos
        self.xVel = -5 if nowGoing == "left" else 5
        self.yVel = 0


# Author: Ford Cull
# Purpose: Send a JSON message through a socket.
# Pre: A conection exists.
# Post: The JSON is sent, ending with a newline.
def send_message(client_socket: socket.socket, message: dict) -> None:
    """Serialize and send a newline-delimited JSON message."""

    data = json.dumps(message) + "\n"
    client_socket.sendall(data.encode("utf-8"))


# Author: Ford Cull
# Purpose: Decode a received JSON message into a dictionary.
# Pre: A JSON message has been recieved.
# Post: Returns the decoded JSON message as a dictionary.
def decode_message(data: bytes) -> dict:
    """Decode a JSON message received over the network."""

    message = json.loads(data.decode("utf-8"))
    return message