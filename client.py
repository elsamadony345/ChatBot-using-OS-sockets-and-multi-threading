import socket
import json

HEADER = 64
PORT = 5050
FORMAT = 'utf-8'
DISSCONNECT_MESSAGE = "disconnect"
SERVER = "192.168.68.102"
ADDR = (SERVER, PORT)

client = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
client.connect(ADDR)

def sendMessage(msg):
    request = { 
        "model" : "flash 2.5",
        "Message" : msg 
    }
    message = json.dumps(request).encode(FORMAT)
    # message = msg.encode(FORMAT)
    msgLength = len(message)
    sendLength = str(msgLength).encode(FORMAT)
    sendLength += b' ' * (HEADER - len(sendLength))
    
    client.send(sendLength)
    client.send(message)


sendMessage("hello world")
# sendMessage(DISSCONNECT_MESSAGE)