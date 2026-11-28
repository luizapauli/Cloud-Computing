import requests
from datetime import datetime

id_room:int = 0

def login():
    username = input("Username: ")
    password = input("Password: ")

    response = requests.post("http://localhost:8000/login",
                             json={"username": username,
                                   "password": password})
    print(response.status_code)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("Login successful. Access token:", token)
        return token
    else:
        print("Login failed. Please check your credentials.")
        return None


def check_in():
    print("Insert information about the room:")
    
    number_room = input("Room Number: ")
    guest_name = input("Guest Name: ")
    checkin_date = datetime.strptime(input("Check-in Date (AAAA-MM-DD): "), "%Y-%m-%d")
    expect_checkout_date = datetime.strptime(input("Expected Check-out Date (AAAA-MM-DD): "), "%Y-%m-%d")
    last_cleaning = checkin_date

    room_data = {
        "number_room": number_room,
        "guest_name": guest_name,
        "checkin_date": checkin_date,
        "expect_checkout_date": expect_checkout_date,
        "last_cleaning": last_cleaning,
    }
    response = requests.post("http://localhost:8000/rooms/checkin",
                             json=room_data)
    
    print(response.status_code)
    print(response.json())

def check_out():
    number_room = input("Room Number: ")

    response = requests.post(
        f"http://localhost:8000/rooms/checkout?number_room={number_room}"
    )
    print(response.status_code)
    print(response.json())

def room_cleaned():
    number_room = input("Room Number: ")

    response = requests.post(
        f"http://localhost:8000/rooms/cleaned?number_room={number_room}"
    )
    print(response.status_code)
    print(response.json())