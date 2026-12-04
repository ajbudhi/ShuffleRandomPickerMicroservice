# shuffle_service.py: Shuffle/Random Picker microservice.
# It returns a list in random order, or picks a number of random items with no repeats.


import json
import zmq
import random

PORT = 5566


def error_reply(message):
    return {"status": "error", "message": message}


def shuffle_items(items):
    """Return the items in a random order."""
    shuffled = list(items)
    random.shuffle(shuffled)
    return {"status": "ok", "items": shuffled}


def pick_items(items, count):
    """Return count random items, with no repeats."""
    if not isinstance(count, int) or count < 1 or count > len(items):
        return error_reply("Count must be a whole number from 1 to the number of items")
    else:
        picked_items = random.sample(items, count)
    return {"status": "ok", "items": picked_items}


def handle_request(request):
    """Look at one request and return the reply."""
    if not isinstance(request, dict):
        return error_reply("Request must be a JSON object")
    items = request.get("items")
    if not isinstance(items, list):
        return error_reply("Items is required and must be a list")
    action = request.get("action")
    if action == "shuffle":
        return shuffle_items(items)
    elif action == "pick":
        return pick_items(items, request.get("count"))
    else:
        return error_reply("Unknown action: " + str(action))


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:" + str(PORT))
    print("Shuffle/Random Picker microservice is running on port " + str(PORT))
    print("Press the Control key and the C key together to stop it.")

    try:
        while True:
            if socket.poll(500) == 0:
                continue
            message = socket.recv_string()
            try:
                request = json.loads(message)
                print("Received a request: " + str(request))
                reply = handle_request(request)
            except json.JSONDecodeError:
                print("Received a request that is not valid JSON text")
                reply = error_reply("Request must be valid JSON text")
            except Exception as problem:
                reply = error_reply("Something went wrong: " + str(problem))
            socket.send_string(json.dumps(reply))
            print("Sent a reply: " + str(reply))
    except KeyboardInterrupt:
        print("Shuffle/Random Picker microservice stopped.")
    finally:
        socket.close()
        context.term()

if __name__ == "__main__":
    main()