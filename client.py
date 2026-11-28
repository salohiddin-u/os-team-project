 
import socket
import threading


def receive_messages(sock):
    while True:
        try:
           data = sock.recv(1024).decode('utf-8')
           if not data:
              break
           print(data)
        except:
           print("\nConnection to the server was lost.")
           break

        


client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(("localhost", 1111))

print("Connected to server!")
print("Commands: LOGIN name | ADD item price | LIST | BID item amount | REMOVE item | QUIT")

threading.Thread(target=receive_messages, args=(client_socket,), daemon=True).start()

while True:
    message = input("> ").strip()
    if message == "":
        continue
    if message.upper() == "QUIT":
        break
    client_socket.send((message + "\n").encode())

client_socket.close()