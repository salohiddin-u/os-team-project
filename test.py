from datetime import datetime

auctions = {
    1: {
        "item_name": "Laptop",
        "max_price": 3000,
        "start_price": 1000,
        "max_bid": 0,
        "status": "In auction",
        "start_time": "11:00:00 11-11-2026",
        "end_time": "11:30:00 11-12-2026",
    },
    2: {
            "item_name": "PC",
            "max_price": 3500,
            "start_price": 1200,
            "highest_bid": 0,
            "status": "In auction",
            "start_time": "11:00:00 11-11-2026",
            "end_time": "11:02:00 11-12-2026",
        }
}



date_time_format = "%H:%M:%S %d-%m-%Y"

auctions_text = ""
for i, a in auctions.items():
    start_date = datetime.strptime(a['start_time'], date_time_format)
    end_date = datetime.strptime(a['end_time'], date_time_format)
    now = datetime.now()
    if start_date <= now <= end_date:
        auctions_text += f"Auction #{i}\nName: {a['item_name']}\nStarting price: {a['start_price']}\nStart time: {a['start_time']}\nEnd time: {a['end_time']}\n\n"

print(auctions_text)