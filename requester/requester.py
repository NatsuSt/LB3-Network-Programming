import requests
import sys

ENDPOINT_URL: str = 'http://127.0.0.1:8000/'

print("Welcome to requester, use this app to use your endpoint")
print("Firstly, choose what you want to do and enter options, required for this:")


commands = """1. View all items
2. Get a specific item
3. Create a new item
4. Update an item
5. Delete an item
6. End this program
"""


while True:
    cmd = input(commands)

    match cmd:
        case "1":
            print("Retrieving all items...")
            items = requests.get(ENDPOINT_URL + 'items/')
            print(items.text)
        case "2":
            print("You choose retrieving option")
            item_id = ""
            while True:
                item_id = input("Enter item ID: ")
                if item_id == "" or not item_id.isdigit():
                    print("Enter a valid item ID")
                    continue
                else:
                    break
            print("Retrieving all items...")
            item = requests.get(ENDPOINT_URL + 'items/' + item_id)
            print(item.text)
        case "3":
            print("You choose creating option")
            data = {}
            while True:
                name = input("Enter name: ")
                if name.strip() != '':
                    data['name'] = name
                    break
                else:
                    print('Please enter a name.')
            while True:
                price = input("Enter price: ")
                if price != '':
                    data['price'] = price
                    break
                else:
                    print('Please enter a price.')
            if len(data.keys()) == 0:
                print("You didn't enter anything")
                continue
            item = requests.post(ENDPOINT_URL + 'items', json=data)
            print(f"Item successfully created: {item.text}")
        case "4":
            print("You choose updating option")
            item_id = ""
            while True:
                item_id = input("Enter item ID: ")
                if item_id == "" or not item_id.isdigit():
                    print("Enter a valid item ID")
                    continue
                else:
                    break
            data = {}
            name = input("Enter name: ")
            if name != '':
                data['name'] = name
            price = input("Enter price: ")
            if price != '':
                data['price'] = price
            if len(data.keys()) == 0:
                print("You didn't enter anything")
                continue
            item = requests.put(ENDPOINT_URL + 'items/' + item_id, json=data)
            print(f"Item successfully updated: {item.text}")
        case "5":
            print("You choose deleting option")
            while True:
                id = input("Enter item ID: ")
                if id != '':
                    requests.delete(ENDPOINT_URL + 'items/' + id)
                    break
                else:
                    print("You didn't enter anything")

        case "6":
            print("Exiting...")
            sys.exit(0)
        case _:
            print("That's not a valid command")
            print("Try again...")

