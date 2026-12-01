import socket
import threading

HOST = "localhost"
PORT = 1111


def receive(sock):
    buffer = ""
    while True:
        try:
            data = sock.recv(1024).decode()
        except OSError:
            break
        if not data:
            print("\n[Disconnected from server]")
            break
        buffer += data
        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            print(line, flush=True)
        # Print any trailing prompt that doesn't end with '\n'
        if buffer:
            print(buffer, end="", flush=True)
            buffer = ""


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))

    username = input("Username: ")
    sock.send(username.encode())

    thread = threading.Thread(target=receive, args=(sock,), daemon=True)
    thread.start()

    try:
        while thread.is_alive():
            message = input()
            sock.send(message.encode())
            if message == "/exit":
                break
    except (KeyboardInterrupt, EOFError, OSError):
        pass
    finally:
        sock.close()


if __name__ == "__main__":
    main()