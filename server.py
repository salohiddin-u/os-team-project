import socket
import threading
from datetime import datetime
import time

class Auction:
    def __init__(self, auction_id, name, max_price, start_price, highest_bid, highest_bidder, status, start_time, end_time, participants=[]):
        self.auction_id = auction_id
        self.name = name
        self.max_price = max_price
        self.start_price = start_price
        self.highest_bid = highest_bid
        self.highest_bidder = highest_bidder
        self.status = status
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

auctions = {
    1: Auction(1, "Laptop", 3000, 1000, 0, None, "active", "11:00:00 11-12-2026", "11:30:00 11-12-2026"),
    2: Auction(2, "PC", 3500, 1200, 0, None, "active", "11:00:00 11-12-2026", "11:02:00 11-12-2026"),
}

clients = {}
bids = {}

date_time_format = "%H:%M:%S %d-%m-%Y"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("localhost", 1111))

server.listen()

def send_message(message, client):
    client.conn.send((message+"\n").encode())

def announce(message):
    for client in clients.values():
        send_message("ANNOUNCMENT: " + message, client)

def close_auction(auction, is_sold):
    auction.status = "closed"
    message = f"Auction #{auction.auction_id} is closed."
    if is_sold:
        message+=f"\nStatus: Sold"
    announce(message)

def handle_user(conn, addr):
    username = conn.recv(1024).decode()
    client = Client(username, conn, addr)
    clients[username] = client
    auctions_text = ""
    for i, a in auctions.items():
        start_date = datetime.strptime(a.start_time, date_time_format)
        end_date = datetime.strptime(a.end_time, date_time_format)
        now = datetime.now()
        if start_date <= now <= end_date:
            auctions_text += f"Auction #{i}\nName: {a.name}\nStarting price: {a.start_price}\nStart time: {a.start_time}\nEnd time: {a.end_time}\n\n"

    send_message(auctions_text, client)
    choice = int(client.conn.recv(1024).decode())
    auction = auctions[choice]
    if client not in auction.participants:
        auction.participants.append(client)
    send_message(f"Your choice Auction #{choice}\nMax bid is {auction.highest_bid}\nEnter your bid >>>", client)
    
    bid = client.conn.recv(1024).decode()
    
    while int(bid)<auction.highest_bid:
        send_message(f"Enter higher value than current highest bid ({auction.highest_bid})", client)
        bid = int(client.conn.recv(1024).decode())

    if int(bid) >= auction.max_price:
        for c in clients.values():
            send_message("Sold", c)
            close_auction(auction)
    
    auction.highest_bid = bid
    auction.highest_bidder = client
    bids.setdefault(choice, []).append(Bid(client, auction, bid))

def timer():
    while True:
        for i, a in auctions.items():
            if a.status != "closed":
                end_date = datetime.strptime(a.end_time, date_time_format)
                now = datetime.now()
                if now >= end_date:
                    is_sold = False
                    if a.highest_bid:
                        is_sold = True
                        announce(f"{a.highest_bidder.username} won the Auction #{a.auction_id}")
                    
                    close_auction(a, is_sold)
        time.sleep(1)

auctions_thread = threading.Thread(target=timer)
auctions_thread.start()

while True:
    conn, addr = server.accept()
    thread = threading.Thread(target=handle_user, args=(conn, addr))
    thread.start()