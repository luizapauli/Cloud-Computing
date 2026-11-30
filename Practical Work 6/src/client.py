import requests
from datetime import datetime

ACCESS_TOKEN: str | None = None

def login():
    global ACCESS_TOKEN
    username = input("Username: ")
    password = input("Password: ")

    response = requests.post("http://localhost:8000/login",
                             json={"username": username,
                                   "password": password})
    print(response.status_code)
    if response.status_code == 200:
        ACCESS_TOKEN = response.json()["access_token"]
        print("Login successful.")
        return True
    else:
        print("Login failed. Please check your credentials.")
        return None



def check_in():
    print("Insert information about the room:\n")

    while True:
        try:
            number_room = int(input("Room Number: "))
            if number_room <= 0:
                print("Error: Room number must be a positive integer.\n")
                continue
            break
        except ValueError:
            print("Error: Please enter a valid integer.\n")

    while True:
        guest_name = input("Guest Name: ").strip()
        if not guest_name:
            print("Error: Guest name cannot be empty.\n")
            continue
        break

    while True:
        try:
            checkin_date = datetime.strptime(
                input("Check-in Date (AAAA-MM-DD): "), "%Y-%m-%d"
            )
            break
        except ValueError:
            print("Error: Invalid date. Use AAAA-MM-DD.\n")

    while True:
        try:
            expect_checkout_date = datetime.strptime(
                input("Expected Check-out Date (AAAA-MM-DD): "), "%Y-%m-%d"
            )

            if expect_checkout_date <= checkin_date:
                print("Error: Check-out date must be after check-in date.\n")
                continue
            break
        except ValueError:
            print("Error: Invalid date. Use AAAA-MM-DD.\n")

    room_data = {
        "number_room": number_room,
        "guest_name": guest_name,
        "checkin_date": checkin_date.isoformat(),
        "expect_checkout_date": expect_checkout_date.isoformat()
    }

    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}

    response = requests.post("http://localhost:8000/rooms/checkin",
                             json=room_data, headers=headers)

    print("HTTP Status Code: " + str(response.status_code) + "\n")
    print(response.json())


def check_out():
    while True:
            try:
                number_room = int(input("Room Number: "))
                if number_room <= 0:
                    print("Error: Room number must be a positive integer.\n")
                    continue
                break
            except ValueError:
                print("Error: Please enter a valid integer.\n")

    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    response = requests.post(f"http://localhost:8000/rooms/checkout", 
                             json={"number_room": number_room}, headers=headers)
    
    print("HTTP Status Code: " + str(response.status_code) + "\n")
    print(response.json())

def mark_room_cleaned():
    while True:
            try:
                number_room = int(input("Room Number: "))
                if number_room <= 0:
                    print("Error: Room number must be a positive integer.\n")
                    continue
                break
            except ValueError:
                print("Error: Please enter a valid integer.\n")

    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    response = requests.post(f"http://localhost:8000/rooms/cleaned/{number_room}", 
                             headers=headers
                            )
    print("HTTP Status Code: " + str(response.status_code) + "\n")
    print(response.json())

def get_users():
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    response = requests.get("http://localhost:8000/users", headers=headers)
    print("HTTP Status Code: " + str(response.status_code) + "\n")
    print(response.json())

def get_rooms():
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    response = requests.get("http://localhost:8000/rooms", headers=headers)
    print("HTTP Status Code: " + str(response.status_code) + "\n")
    print(response.json())

def get_cleaning_schedule():
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    response = requests.get("http://localhost:8000/rooms/cleaningSchedule", headers=headers)
    print("HTTP Status Code: " + str(response.status_code) + "\n")
    print(response.json())

def help():
    print("Available commands:\n")
    print("check_in - Include a room with a guest")
    print("check_out - Check out a guest")
    print("mark_room_cleaned - Mark a room as cleaned")
    print("get_users - Get a list of users")
    print("get_rooms - Get a list of rooms")
    print("get_cleaning_schedule - Get the cleaning schedule")
    print("help - Show this help message")
    print("exit - Exit the program\n")

def main():
    
    print("Welcome to the Hotel Management System CLI.\n")
    help()

    if not login():
        print("Failed to log in. Exiting...")
        return

    while True:
        
        command = input("\n> ").lower().strip()

        if command == "check_in":
            check_in()
        elif command == "check_out":
            check_out()
        elif command == "mark_room_cleaned":
            mark_room_cleaned()
        elif command == "get_users":
            get_users()
        elif command == "get_rooms":
            get_rooms()
        elif command == "get_cleaning_schedule":
            get_cleaning_schedule()
        elif command == "help":
            help()
        elif command == "exit":
            print("Closing application...")
            break
        else:
            print("Unknown command. Type 'help' for available commands.")

        print()

if __name__ == "__main__":
    main()