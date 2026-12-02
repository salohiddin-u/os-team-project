import socket
import threading
from datetime import datetime
import time

class Auction:
    def __init__(self, auction_id, name, max_price, start_price, highest_bid, highest_bidder, status, is_sold, start_time, end_time, participants):
        self.auction_id = auction_id
        self.name = name
        self.max_price = max_price
        self.start_price = start_price
        self.highest_bid = highest_bid
        self.highest_bidder = highest_bidder
        self.status = status
        self.is_sold = is_sold
        self.start_time = start_time
        self.end_time = end_time
        self.participants = participants

class Bid:
    def __init__(self, client, auction, bid_amount):
        self.client = client
        self.auction = auction
        self.bid_amount = bid_amount
    

class Client:
    def __init__(self, username, conn, addr):
        self.username = username
        self.conn = conn
        self.addr = addr
    def __str__(self):
        return self.username

auctions = {
    1: Auction(1, "Laptop", 3000, 1000, 0, None, "active", False, "11:00:00 01-12-2026", "00:30:00 02-12-2026", []),
    2: Auction(2, "PC", 3500, 1200, 0, None, "active", False, "11:00:00 01-12-2026", "00:30:00 02-12-2026", []),
}

clients = {}
bids = {}

date_time_format = "%H:%M:%S %d-%m-%Y"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("localhost", 1111))

server.listen()

def send_message(message, client):
    client.conn.send(("\n"+message).encode())

def recv_message(conn):
    message = conn.recv(1024).decode()
    if not message or message == "/exit":
        raise Exception
    return message

def announce(message):
    for client in clients.values():
        try:
            send_message("==============\n" + message+"\n==============\n", client)
        except:
            print(f"ERROR: Couldn't send to {client.username}")

def announce_participants(message, auction):
    for client in auction.participants:
        try:
            send_message("==============\n" + message+"\n==============\n", client)
        except:
            print(f"ERROR: Couldn't send to {client.username}")

def close_auction(auction, is_sold):
    auction.is_sold = is_sold
    auction.status = "closed"
    message = f"Auction #{auction.auction_id} is closed.\nIs sold: {auction.is_sold}"
    announce(message)

def check_auction(choice):
    auction = auctions.get(choice)
    if not auction:
        return False, f"Auction #{choice} does not exist."

    start_date = datetime.strptime(auction.start_time, date_time_format)
    end_date = datetime.strptime(auction.end_time, date_time_format)
    now = datetime.now()

    if auction.is_sold or auction.status != "active" or now > end_date:
        return False, f"Auction #{choice} is closed."
    if now < start_date:
        return False, f"Auction #{choice} has not started yet."

    return True, ""


def is_digit(client, response):
    while True:
        if response.isdigit() and int(response) > 0:
            return int(response)
        send_message("Please enter a positive whole number", client)
        response = recv_message(client.conn)


def handle_user(conn, addr):
    try:
        username = recv_message(conn)
        
        while username in clients or not username:
            if not username:
                conn.send("ERROR: Username cannot be empty.".encode())
            else:
                conn.send("ERROR: Username is taken".encode())
            username = recv_message(conn)

        client = Client(username, conn, addr)
        clients[username] = client
        try:
            while True:
                auctions_text = ""
                for i, a in auctions.items():
                    is_avail, _= check_auction(i)
                    if is_avail:
                        auctions_text += f"Auction #{i}\nName: {a.name}\nStarting price: {a.start_price}\nStart time: {a.start_time}\nEnd time: {a.end_time}\nStatus: {a.status}\n\n"
                
                if not auctions_text:
                    send_message("No active auctions right now. Press Enter to refresh...", client)
                    recv_message(client.conn)
                    continue

                send_message((auctions_text + "Enter auction ID to join: "), client)

                choice = is_digit(client, recv_message(client.conn))
                is_available, error = check_auction(choice)
                if not is_available:
                    send_message(error, client)
                    continue

                auction = auctions[choice]
                while True:
                    is_available, error = check_auction(choice)

                    if not is_available:
                        send_message(error, client)
                        break
                    if client not in auction.participants:
                        auction.participants.append(client)
                    send_message(f"Your choice Auction #{choice}\nHighest bid is {auction.highest_bid}\nEnter your bid >>> ", client)

                    bid = is_digit(client, recv_message(client.conn))
                    while True:
                        if not bid > auction.highest_bid:
                            send_message(f"Enter higher value than current highest bid ({auction.highest_bid})", client)
                            bid = is_digit(client, recv_message(client.conn))
                        elif bid < auction.start_price:
                            send_message(f"Enter higher value than starting price ({auction.start_price})", client)
                            bid = is_digit(client, recv_message(client.conn))
                        else:    
                            break
                    
                    is_available, error = check_auction(choice)
                    if not is_available:
                        send_message(error, client)
                        break

                    if auction.highest_bidder:
                        send_message(f"OUTBID: Your bid on Auction #{auction.auction_id} ({auction.name}) was beaten. New highest bid: {bid} by {client}. Enter a higher bid to stay in the auction.", auction.highest_bidder)

                    auction.highest_bidder = client
                    
                    if bid >= auction.max_price:
                        auction.highest_bid = auction.max_price
                        close_auction(auction, True)
                        announce(f"Auction #{auction.auction_id}. \nWinner: {auction.highest_bidder}\nFinal price: {auction.max_price}")
                        break
                    
                    auction.highest_bid = bid
                    announce_participants(f"New bid on #{auction.auction_id}: {bid} by {client.username}", auction)
                    bids.setdefault(choice, []).append(Bid(client, auction, bid))
                    
                    
        except Exception as e:
            print(f"Client {username} disconnected. Reason: {e}")
            try:
                send_message("You have been disconnected.", client)
            except:
                pass
        finally:
            for auction in auctions.values():
                if client in auction.participants:
                    auction.participants.remove(client)
            del clients[username]
            conn.close()
    except:
        conn.send("ERROR".encode())
            

def timer():
    while True:
        for i, a in auctions.items():
            if a.status == "active":
                end_date = datetime.strptime(a.end_time, date_time_format)
                now = datetime.now()
                if now >= end_date:
                    is_sold = False
                    if a.highest_bid:
                        is_sold = True
                    
                    close_auction(a, is_sold)
        time.sleep(1)

auctions_thread = threading.Thread(target=timer)
auctions_thread.start()

while True:
    conn, addr = server.accept()
    thread = threading.Thread(target=handle_user, args=(conn, addr))
    thread.start()