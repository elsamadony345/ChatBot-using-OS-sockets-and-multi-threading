import socket 
import threading
from google import genai 

HEADER = 64
PORT = 5050
# SERVER = socket.gethostbyname(socket.gethostname())
SERVER = "0.0.0.0" 
ADDR = (SERVER , PORT )
FORMAT = 'utf-8'
DISSCONNECT_MESSAGE = "disconnect"
#API setup
client = genai.Client(api_key="AIzaSyCDl53-IGV_deQiqccA1Ed4phvJmAIY1CQ")

server = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
server.bind(ADDR)

# def handleClient(conn , addr) : 
#     print(f"[NEW CONNECTION HAS BEEN ESTABLISHED ] {addr} is connected")

#     connected = True 
#     while connected: 
#         msgLength = conn.recv(HEADER).decode(FORMAT)
#         if msgLength:
#             msgLength = int(msgLength)
#             msg = conn.recv(msgLength).decode(FORMAT)
#             if msg == DISSCONNECT_MESSAGE : 
#                 connected = False 
#             print(f"[{addr}] {msg}")
#     conn.close()




def handleClient(conn, addr):
    # ... (connection setup) ...
    print(f"[NEW CONNECTION HAS BEEN ESTABLISHED ] {addr} is connected")
    connected = True
    try:  
     while connected:
        # ... (receive msg code) ...
        msgLength = conn.recv(HEADER).decode(FORMAT)
        if msgLength:
            msgLength = int(msgLength)
            msg = conn.recv(msgLength).decode(FORMAT)
            if msg == DISSCONNECT_MESSAGE : 
               connected = False
               print(f"{addr} disconnected")
               break 
            print(f"[{addr}] User said: {msg}")

        # API LOGIC
            try:
             response = client.models.generate_content(
                model="gemini-2.5-flash", 
                contents=msg
            )
             bot_reply = response.text
            except Exception as e:
              print(f"API Error: {type(e).__name__}: {e}") # Print full error details
              bot_reply = f"My brain is offline right now. Error: {e}"

            conn.send(bot_reply.encode(FORMAT))
    except Exception as e:
      print(f"!!! THREAD CRASHED: {e}")
    finally:
      conn.close()

def start(): 
    server.listen()
    print(f"[SERVER IS LISTENING] on {SERVER}")
    while True: 
        conn , addr = server.accept() 
        thread = threading.Thread(target=handleClient, args=(conn, addr))
        thread.start()
        print(f"[ACTIVE CLIENTS] : {threading.active_count() - 1 }")




print("[STARTING] the server is starting...")
start()