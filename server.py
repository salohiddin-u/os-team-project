import socket
import threading
from datetime import datetime
import time

class Auction:
    def __init__(self, auction_id, name, start_price, highest_bid, highest_bidder, status, is_sold, start_time, end_time, participants, bid_increment):
        self.auction_id = auction_id
        self.name = name
        self.start_price = start_price
        self.highest_bid = highest_bid
        self.highest_bidder = highest_bidder
        self.status = status
        self.is_sold = is_sold
        self.start_time = start_time
        self.end_time = end_time
        self.participants = participants
        self.bid_increment = bid_increment

class Bid:
    def __init__(self, client, auction, bid_amount, max_bid, bid_time):
        self.client = client
        self.auction = auction
        self.bid_amount = bid_amount
        self.max_bid = max_bid
        self.bid_time = bid_time
    

class Client:
    def __init__(self, username, conn, addr):
        self.username = username
        self.conn = conn
        self.addr = addr
    def __str__(self):
        return self.username

auctions = {
    1: Auction(1, "Laptop", 1000, 0, None, "active", False, "11:00:00 01-12-2026", "15:08:00 09-12-2026", [], 20),
    2: Auction(2, "PC", 1200, 0, None, "active", False, "11:00:00 01-12-2026", "15:08:00 09-12-2026", [], 10),
}

clients = {}
bids = {}

date_time_format = "%H:%M:%S %d-%m-%Y"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("localhost", 1111))

server.listen()

def send_message(message, client):
    try:
        client.conn.send(("\n" + message).encode())
    except:
        print(f"ERROR: Couldn't send to {client.username}")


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
    if is_sold:
        message+=f"\nWinner: {auction.highest_bidder}\nFinal price: {auction.highest_bid}"
        send_message(f"\nYou won the auction #{auction.auction_id}.", auction.highest_bidder)
    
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
        elif response == "/menu":
            return "menu"
        send_message("Please enter a positive whole number", client)
        response = recv_message(client.conn)

def get_max_bid(auction, client):
    client_bids = bids.get(auction.auction_id, [])
    sorted_bids = sorted(client_bids, key=lambda b: b.max_bid, reverse=True)
    for bid in sorted_bids:
        if bid.client == client:
            return bid.max_bid
    return 0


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
        send_message(f"Accepted", client)
        try:
            while True:
                auctions_text = ""
                for i, a in auctions.items():
                    is_avail, _= check_auction(i)
                    if is_avail:
                        auctions_text += f"Auction #{i}\nName: {a.name}\nStarting price: {a.start_price}\nStart time: {a.start_time}\nEnd time: {a.end_time}\nStatus: {a.status}\n\n"
                
                if not auctions_text:
                    send_message("No active auctions right now.", client)
                    recv_message(client.conn)
                    continue

                send_message((auctions_text + "Enter auction ID to join: "), client)

                choice = is_digit(client, recv_message(client.conn))
                is_available, error = check_auction(choice)
                if not is_available:
                    send_message(error, client)
                    continue
                auction = auctions[choice]
                if auction.auction_id not in bids:
                    bids[auction.auction_id] = []

                while True:
                    is_available, error = check_auction(choice)

                    if not is_available:
                        send_message(error, client)
                        break
                    if client not in auction.participants:
                        auction.participants.append(client)
                    send_message(f"Your choice Auction #{choice}\nCurrent highest bid is {auction.highest_bid}\nEnter your max bid (type '/menu' to back the menu) >>> ", client)
                    max_bid = is_digit(client, recv_message(client.conn))
                    if max_bid == "menu":
                        send_message(f"Back to menu, but you are still participating in Auction #{auction.auction_id}", client)
                        break
                    is_available, error = check_auction(choice)
                    if not is_available:
                        send_message(error, client)
                        break
                    if auction.highest_bid:
                        highest_bidder_max_bid = get_max_bid(auction, auction.highest_bidder)
                        bid_increment = auction.bid_increment
                        if client == auction.highest_bidder:
                            if max_bid<=highest_bidder_max_bid:
                                send_message(f"Enter higher bid than your current max bid ({highest_bidder_max_bid}) ", client)
                            else:
                                bid = Bid(client, auction, auction.highest_bid, max_bid, datetime.now())
                                bids[auction.auction_id].append(bid)
                                send_message(f"Your max bid has been updated to {max_bid}.", client)

                        elif max_bid > highest_bidder_max_bid:                                
                            bid_amount = min(max_bid, highest_bidder_max_bid + bid_increment)
                            send_message(f"OUTBID: {username} beat your bid with {bid_amount}", auction.highest_bidder)
                            auction.highest_bidder = client
                            auction.highest_bid = bid_amount
                            bid = Bid(client, auction, bid_amount, max_bid, datetime.now())
                            bids[auction.auction_id].append(bid)
                            announce_participants(f"New bid: {bid_amount} by {auction.highest_bidder}", auction)
                        elif max_bid<=auction.highest_bid:
                            send_message(f"Enter higher bid than current highest bid ({auction.highest_bid})", client)
                        else:
                            bid_amount = min(highest_bidder_max_bid, max_bid + bid_increment)
                            auction.highest_bid = bid_amount
                            bids[auction.auction_id].append(Bid(client, auction, max_bid, max_bid, datetime.now()))
                            bid = Bid(auction.highest_bidder, auction, bid_amount, highest_bidder_max_bid, datetime.now())
                            bids[auction.auction_id].append(bid)
                            announce_participants(f"New bid: {bid_amount} by {auction.highest_bidder}", auction)
                            send_message(f"OUTBID: {auction.highest_bidder} beat your bid with {bid_amount}", client)

                            

                    else:
                        if max_bid>=auction.start_price:
                            bid_amount = auction.start_price
                            bid = Bid(client, auction, bid_amount, max_bid, datetime.now())
                            auction.highest_bid = bid_amount
                            auction.highest_bidder = client
                            bids[auction.auction_id].append(bid)
                            announce_participants(f"New bid: {bid_amount} by {auction.highest_bidder}", auction)


                        else:
                            send_message("Enter higher bid than start price", client)

                    
                    
        except Exception as e:
            print(f"Client {username} disconnected. Reason: {e}")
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
        try:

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
        except Exception as e:
            print(f"Error: {e}")

auctions_thread = threading.Thread(target=timer)
auctions_thread.start()

while True:
    conn, addr = server.accept()
    thread = threading.Thread(target=handle_user, args=(conn, addr))
    thread.start()