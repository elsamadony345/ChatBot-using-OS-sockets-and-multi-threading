import socket

HEADER = 64
PORT = 5050
FORMAT = 'utf-8'
DISSCONNECT_MESSAGE = "disconnect"
SERVER = "127.0.0.1"
ADDR = (SERVER, PORT)

client = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
client.connect(ADDR)

def sendMessage(msg):
    message = msg.encode(FORMAT)
    msgLength = len(message)
    sendLength = str(msgLength).encode(FORMAT)
    sendLength += b' ' * (HEADER - len(sendLength))
    client.send(sendLength)
    client.send(message)


sendMessage("hello world")
# sendMessage(DISSCONNECT_MESSAGE)