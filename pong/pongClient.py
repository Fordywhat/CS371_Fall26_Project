# =================================================================================================
# Contributing Authors: Ford Cull, John Ross Baker
# Email Addresses:      Ford.Cull@uky.edu, Ross.Baker@uky.edu
# Date:                 11/29/26
# Purpose:              Handles client-side networking, player input,
#                       game state updates, and game rendering.
# Misc:                     <Not Required.  Anything else you might want to include>
# =================================================================================================

import pygame
import tkinter as tk
import sys
import socket
import threading
import queue
from typing import BinaryIO

from assets.code.helperCode import *

# Author: John Ross Baker
# Purpose: Receive gameplay updates and disconnection messages.
# Pre: The client has established a connection to the server.
# Post: Incoming messages are added to the message queue.
def receiveUpdates(reader: BinaryIO, updates: queue.Queue) -> None:
    try:
        while True:
            data = reader.readline()

            # Stop receiving if the server closes the connection.
            if not data:
                break

            message = decode_message(data)

            # Store incoming gameplay and disconnection messages.
            if message.get("type") in ("update", "disconnect"):
                updates.put(message)

            if message.get("type") == "disconnect":
                return

    except OSError:
        pass

    # Notify the game loop if the server disconnects.
    updates.put({"type": "disconnect"})

# Author: Ford Cull, John Ross Baker (modified class-provided code)
# Purpose: Run the game loop and synchronize gameplay between clients.
# Pre: The client has received valid welcome and start messages.
# Post: The game displays synchronized gameplay until termination.
def playGame(welcome: dict, start: dict, client:socket.socket, reader: BinaryIO) -> None:
    # Extract starting values from server messages
    screenWidth = welcome["screen"]["width"]
    screenHeight = welcome["screen"]["height"]
    playerPaddle = welcome["player"]

    # Pygame inits
    pygame.mixer.pre_init(44100, -16, 2, 2048)
    pygame.init()

    # Constants
    WHITE = (255,255,255)
    clock = pygame.time.Clock()
    scoreFont = pygame.font.Font("./assets/fonts/pong-score.ttf", 32)
    winFont = pygame.font.Font("./assets/fonts/visitor.ttf", 48)
    pointSound = pygame.mixer.Sound("./assets/sounds/point.wav")
    bounceSound = pygame.mixer.Sound("./assets/sounds/bounce.wav")

    # Display objects
    screen = pygame.display.set_mode((screenWidth, screenHeight))
    # Identify which player controls this game window.
    pygame.display.set_caption(f"Pong - {playerPaddle.capitalize()} Player")
    winMessage = pygame.Rect(0,0,0,0)
    topWall = pygame.Rect(-10,0,screenWidth+20, 10)
    bottomWall = pygame.Rect(-10, screenHeight-10, screenWidth+20, 10)
    centerLine = []
    for i in range(0, screenHeight, 10):
        centerLine.append(pygame.Rect((screenWidth/2)-5,i,5,5))

    # Paddle properties and init
    paddleHeight = 50
    paddleWidth = 10
    paddleStartPosY = (screenHeight/2)-(paddleHeight/2)
    leftPaddle = Paddle(pygame.Rect(10,paddleStartPosY, paddleWidth, paddleHeight))
    rightPaddle = Paddle(pygame.Rect(screenWidth-20, paddleStartPosY, paddleWidth, paddleHeight))

    ball = Ball(pygame.Rect(screenWidth/2, screenHeight/2, 5, 5), -5, 0)

    if playerPaddle == "left":
        opponentPaddleObj = rightPaddle
        playerPaddleObj = leftPaddle
    else:
        opponentPaddleObj = leftPaddle
        playerPaddleObj = rightPaddle

    # Initial game state
    sync = start["sync"]

    leftPaddle.rect.centery = start["paddles"]["left_y"]
    rightPaddle.rect.centery = start["paddles"]["right_y"]

    ball.rect.center = (start["ball"]["x"], start["ball"]["y"])
    ball.xVel = start["ball"]["vx"]
    ball.yVel = start["ball"]["vy"]

    lScore = start["score"]["left"]
    rScore = start["score"]["right"]

    # Create a queue for incoming game state updates.
    updates = queue.Queue()

    # Receive server messages without blocking the game loop.
    receiveThread = threading.Thread(
        target=receiveUpdates,
        args=(reader, updates),
        daemon=True
    )

    receiveThread.start()

    # Track scoring and collision sound events.
    pointEvent = 0
    bounceEvent = 0

    while True:
        # Wiping the screen
        screen.fill((0,0,0))

        # Getting keypress events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    playerPaddleObj.moving = "down"

                elif event.key == pygame.K_UP:
                    playerPaddleObj.moving = "up"

            elif event.type == pygame.KEYUP:
                playerPaddleObj.moving = ""

        # =========================================================================================
        # Your code here to send an update to the server on your paddle's information,
        # where the ball is and the current score.
        # Feel free to change when the score is updated to suit your needs/requirements
        
        
        # Process all pending game state updates.
        # Process all pending game state updates.
        while not updates.empty():
            message = updates.get_nowait()

            # End the game if the opponent or server disconnects.
            if message.get("type") == "disconnect":
                print("Connection lost. Ending game.")
                client.close()
                pygame.quit()
                sys.exit()

            # Update the opponent's paddle position.
            if playerPaddle == "left":
                rightPaddle.rect.centery = message["paddles"]["right_y"]
            else:
                leftPaddle.rect.centery = message["paddles"]["left_y"]

                # Use the ball state calculated by the left client.
                ball.rect.centerx = message["ball"]["x"]
                ball.rect.centery = message["ball"]["y"]
                ball.xVel = message["ball"]["vx"]
                ball.yVel = message["ball"]["vy"]

                # Synchronize the scores with the left client.
                lScore = message["score"]["left"]
                rScore = message["score"]["right"]

                # Play sound effects when new sound events are received.
                if message["sounds"]["point"] > pointEvent:
                    pointSound.play()
                    pointEvent = message["sounds"]["point"]

                if message["sounds"]["bounce"] > bounceEvent:
                    bounceSound.play()
                    bounceEvent = message["sounds"]["bounce"]

        # =========================================================================================

        # Update the player paddle and opponent paddle's location on the screen
        for paddle in [playerPaddleObj, opponentPaddleObj]:
            if paddle.moving == "down":
                if paddle.rect.bottomleft[1] < screenHeight-10:
                    paddle.rect.y += paddle.speed
            elif paddle.moving == "up":
                if paddle.rect.topleft[1] > 10:
                    paddle.rect.y -= paddle.speed

        # If the game is over, display the win message
        if lScore > 4 or rScore > 4:
            winText = "Player 1 Wins! " if lScore > 4 else "Player 2 Wins! "
            textSurface = winFont.render(winText, False, WHITE, (0,0,0))
            textRect = textSurface.get_rect()
            textRect.center = ((screenWidth/2), screenHeight/2)
            winMessage = screen.blit(textSurface, textRect)
        else:

            # ==== Ball Logic =================================================================

            # Only the left client calculates ball physics.
            if playerPaddle == "left":
                ball.updatePos()

                # Update the score when the ball leaves the screen.
                if ball.rect.x > screenWidth:
                    lScore += 1
                    pointSound.play()
                    pointEvent += 1
                    ball.reset(nowGoing="left")

                elif ball.rect.x < 0:
                    rScore += 1
                    pointSound.play()
                    pointEvent += 1
                    ball.reset(nowGoing="right")

                # Check for paddle collisions.
                if ball.rect.colliderect(playerPaddleObj.rect):
                    bounceSound.play()
                    bounceEvent += 1
                    ball.hitPaddle(playerPaddleObj.rect.center[1])

                elif ball.rect.colliderect(opponentPaddleObj.rect):
                    bounceSound.play()
                    bounceEvent += 1
                    ball.hitPaddle(opponentPaddleObj.rect.center[1])

                # Check for wall collisions.
                if ball.rect.colliderect(topWall) or ball.rect.colliderect(bottomWall):
                    bounceSound.play()
                    bounceEvent += 1
                    ball.hitWall()

            # Both clients display the current ball position.
            pygame.draw.rect(screen, WHITE, ball)

            # ==== End Ball Logic =============================================================

        # Drawing the dotted line in the center
        for i in centerLine:
            pygame.draw.rect(screen, WHITE, i)
        
        # Drawing the player's new location
        for paddle in [playerPaddleObj, opponentPaddleObj]:
            pygame.draw.rect(screen, WHITE, paddle)

        pygame.draw.rect(screen, WHITE, topWall)
        pygame.draw.rect(screen, WHITE, bottomWall)
        scoreRect = updateScore(lScore, rScore, screen, WHITE, scoreFont)
        pygame.display.update()
        clock.tick(60)
        
        # This number should be synchronized between you and your opponent.  If your number is larger
        # then you are ahead of them in time, if theirs is larger, they are ahead of you, and you need to
        # catch up (use their info)
        sync += 1

        # Construct a JSON update containing the current game state.
        # The synchronization counter identifies the current game frame.
        update = {
            "type": "update",
            "player": playerPaddle,
            "sync": sync,

            "paddles": {
                "left_y": leftPaddle.rect.centery,
                "right_y": rightPaddle.rect.centery
            },

            "ball": {
                "x": ball.rect.centerx,
                "y": ball.rect.centery,
                "vx": ball.xVel,
                "vy": ball.yVel
            },

            "score": {
                "left": lScore,
                "right": rScore
            },

            # Include sound event counters for sound synchronization.
            "sounds": {
                "point": pointEvent,
                "bounce": bounceEvent
            }
        }

        # Send the current game state to the server.
        try:
            send_message(client, update)
        except OSError:
            print("Connection lost. Ending game.")
            client.close()
            pygame.quit()
            sys.exit()



# Author: Ford Cull (modified class-provided code)
# Purpose: Establish a connection and receive the initial game state.
# Pre: The user has entered a server IP address and port.
# Post: The game starts after a successful connection,
#       or a connection error is displayed.
def joinServer(ip:str, port:str, errorLabel:tk.Label, app:tk.Tk) -> None:
    # Purpose:      This method is fired when the join button is clicked
    # Arguments:
    # ip            A string holding the IP address of the server
    # port          A string holding the port the server is using
    # errorLabel    A tk label widget, modify it's text to display messages to the user (example below)
    # app           The tk window object, needed to kill the window
    
    # Create a socket and connect to the server
    # You don't have to use SOCK_STREAM, use what you think is best
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    reader = None

    try:
        # Establish connection with server.
        client.connect((ip, int(port)))

        # Create buffered reader for incoming messages.
        reader = client.makefile("rb")

        # Send hello message.
        hello = {
            "type": "hello"
        }

        send_message(client, hello)

        # Receive welcome message.
        welcome = decode_message(reader.readline())

        if welcome["type"] != "welcome":
            raise ValueError("Expected welcome message.")

        # Wait for start message.
        start = decode_message(reader.readline())

        if start["type"] != "start":
            raise ValueError("Expected start message.")

        # Hide the connection window and start the game.
        app.withdraw()

        playGame(welcome, start, client, reader)

    except (OSError, ValueError, KeyError, TypeError) as error:
        errorLabel.config(text=f"Connection error: {error}")
        errorLabel.update()

        if reader is not None:
            reader.close()

        client.close()


# Author: Class-provided code
# Purpose: Display the server connection menu.
# Pre: The required image assets are available.
# Post: The user can enter connection information.
def startScreen():
    app = tk.Tk()
    app.title("Server Info")

    image = tk.PhotoImage(file="./assets/images/logo.png")

    titleLabel = tk.Label(image=image)
    titleLabel.grid(column=0, row=0, columnspan=2)

    ipLabel = tk.Label(text="Server IP:")
    ipLabel.grid(column=0, row=1, sticky="W", padx=8)

    ipEntry = tk.Entry(app)
    ipEntry.grid(column=1, row=1)

    portLabel = tk.Label(text="Server Port:")
    portLabel.grid(column=0, row=2, sticky="W", padx=8)

    portEntry = tk.Entry(app)
    portEntry.grid(column=1, row=2)

    errorLabel = tk.Label(text="")
    errorLabel.grid(column=0, row=4, columnspan=2)

    joinButton = tk.Button(text="Join", command=lambda: joinServer(ipEntry.get(), portEntry.get(), errorLabel, app))
    joinButton.grid(column=0, row=3, columnspan=2)

    app.mainloop()

if __name__ == "__main__":
    startScreen()
    
    # Uncomment the line below if you want to play the game without a server to see how it should work
    # the startScreen() function should call playGame with the arguments given to it by the server this is
    # here for demo purposes only
    #playGame(640, 480,"left",socket.socket(socket.AF_INET, socket.SOCK_STREAM))