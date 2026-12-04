import zmq
import json
from datetime import date, timedelta

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5566")

def ask(request):
    print("Sending:  ", request)
    socket.send_string(json.dumps(request))
    reply = json.loads(socket.recv_string())
    print("Received: ", reply)
    return reply


# Test 1
print("Test 1: shuffle 5 items")
reply = ask({"action": "shuffle", "items": ["A", "B", "C", "D", "E"]})

if reply["status"] == "ok" and sorted(reply["items"]) == ["A", "B", "C", "D", "E"]:
    print("PASS")
else:
    print("FAIL")


# Test 2
print("Test 2: shuffle an empty list")
reply = ask({"action": "shuffle", "items": []})

if reply["status"] == "ok" and reply["items"] == []:
    print("PASS")
else:
    print("FAIL")


# Test 3
print("Test 3: pick 3 of 10")
reply = ask({"action": "pick", "items": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"], "count": 3})

if reply["status"] == "ok" and len(reply["items"]) == 3 and len(set(reply["items"])) == 3:
    print("PASS")
else:
    print("FAIL")


# Test 4
print("Test 4: pick too many")
reply = ask({"action": "pick", "items": ["A", "B", "C", "D", "E"], "count": 8})

if reply["status"] == "error" and reply["message"] == "Count must be a whole number from 1 to the number of items":
    print("PASS")
else:
    print("FAIL")