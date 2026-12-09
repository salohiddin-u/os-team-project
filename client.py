import socket
import threading


client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("localhost", 1111))

def receive():
    while True:
        try:
            message = client.recv(1024).decode()
        except:
            break
        if not message:
            print("\n[Disconnected from server]")
            break
        print(message, end=" ", flush=True)

print("Enter your username: ", end="", flush=True)
receive_thread = threading.Thread(target=receive)
receive_thread.start()

while True:
    try:
        message = input()
    except:
        message = "/exit"

    if not message:
        continue

    try:
        client.send(message.encode())
    except:
        break

    if message == "/exit":
        break

client.close()