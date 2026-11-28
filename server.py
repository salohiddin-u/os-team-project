import socket
import threading
from datetime import datetime
import time

class Auction:
    def __init__(self, auction_id, name, max_price, start_price, highest_bid, highest_bidder, status, start_time, end_time):
        self.auction_id = auction_id
        self.name = name
        self.max_price = max_price
        self.start_price = start_price
        self.highest_bid = highest_bid
        self.highest_bidder = highest_bidder
        self.status = status
        self.start_time = start_time
        self.end_time = end_time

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



