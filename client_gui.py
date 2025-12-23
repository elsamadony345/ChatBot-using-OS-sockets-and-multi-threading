import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog, ttk, PhotoImage
from datetime import datetime
import json
import os

# Try to import PIL for JPEG support
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ============== Network Configuration ==============
HEADER = 64
PORT = 5050
FORMAT = 'utf-8'
DISCONNECT_MESSAGE = "disconnect"
SERVER = "192.168.68.102"
ADDR = (SERVER, PORT)

# ============== Colors & Styling ==============
BG_DARK = "#0d1117"
BG_SECONDARY = "#161b22"
BG_TERTIARY = "#21262d"
ACCENT_COLOR = "#58a6ff"
ACCENT_HOVER = "#79c0ff"
SUCCESS_COLOR = "#3fb950"
ERROR_COLOR = "#f85149"
WARNING_COLOR = "#d29922"
TEXT_PRIMARY = "#f0f6fc"
TEXT_SECONDARY = "#8b949e"
USER_MSG_COLOR = "#58a6ff"
BOT_MSG_COLOR = "#7ee787"
BORDER_COLOR = "#30363d"

class ChatClient:
    def __init__(self, root):
        self.root = root
        self.root.title("AI ChatBot")
        self.root.geometry("600x750")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)
        self.root.minsize(400, 500)
        
        self.client = None
        self.connected = False
        self.chat_history = []
        self.is_typing = False
        self.selected_model = tk.StringVar(value="flash 2.5")
        
        self.setup_ui()
        self.bind_shortcuts()
        self.connect_to_server()
    
    def setup_ui(self):
        # ============== Header ==============
        header_frame = tk.Frame(self.root, bg=BG_SECONDARY, pady=15)
        header_frame.pack(fill=tk.X)
        
        # Title row
        title_row = tk.Frame(header_frame, bg=BG_SECONDARY)
        title_row.pack()
        
        title_label = tk.Label(
            title_row, 
            text="🤖 AI Assistant", 
            font=("Helvetica", 22, "bold"),
            bg=BG_SECONDARY,
            fg=TEXT_PRIMARY
        )
        title_label.pack(side=tk.LEFT)
        
        # Status indicator
        self.status_frame = tk.Frame(header_frame, bg=BG_SECONDARY)
        self.status_frame.pack(pady=(8, 0))
        
        self.status_dot = tk.Label(
            self.status_frame,
            text="●",
            font=("Helvetica", 12),
            bg=BG_SECONDARY,
            fg=WARNING_COLOR
        )
        self.status_dot.pack(side=tk.LEFT)
        
        self.status_label = tk.Label(
            self.status_frame,
            text=" Connecting...",
            font=("Helvetica", 11),
            bg=BG_SECONDARY,
            fg=TEXT_SECONDARY
        )
        self.status_label.pack(side=tk.LEFT)
        
        # ============== Toolbar ==============
        toolbar = tk.Frame(self.root, bg=BG_DARK, pady=8)
        toolbar.pack(fill=tk.X, padx=15)
        
        # Clear chat button
        self.clear_btn = tk.Button(
            toolbar,
            text="🗑️ Clear",
            font=("Helvetica", 10),
            bg=BG_TERTIARY,
            fg=TEXT_SECONDARY,
            activebackground=BG_SECONDARY,
            activeforeground=TEXT_PRIMARY,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.clear_chat,
            padx=12,
            pady=4
        )
        self.clear_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Export chat button
        self.export_btn = tk.Button(
            toolbar,
            text="💾 Export",
            font=("Helvetica", 10),
            bg=BG_TERTIARY,
            fg=TEXT_SECONDARY,
            activebackground=BG_SECONDARY,
            activeforeground=TEXT_PRIMARY,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.export_chat,
            padx=12,
            pady=4
        )
        self.export_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Reconnect button
        self.reconnect_btn = tk.Button(
            toolbar,
            text="🔄 Reconnect",
            font=("Helvetica", 10),
            bg=BG_TERTIARY,
            fg=TEXT_SECONDARY,
            activebackground=BG_SECONDARY,
            activeforeground=TEXT_PRIMARY,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.reconnect,
            padx=12,
            pady=4
        )
        self.reconnect_btn.pack(side=tk.LEFT)
        
        # ============== Model Selector ==============
        model_frame = tk.Frame(toolbar, bg=BG_DARK)
        model_frame.pack(side=tk.LEFT, padx=(15, 0))
        
        model_label = tk.Label(
            model_frame,
            text="🧠 Model:",
            font=("Helvetica", 10),
            bg=BG_DARK,
            fg=TEXT_SECONDARY
        )
        model_label.pack(side=tk.LEFT, padx=(0, 5))
        
        # Style for the combobox
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            "Custom.TCombobox",
            fieldbackground=BG_TERTIARY,
            background=BG_TERTIARY,
            foreground=TEXT_PRIMARY,
            arrowcolor=ACCENT_COLOR,
            bordercolor=BORDER_COLOR,
            lightcolor=BG_TERTIARY,
            darkcolor=BG_TERTIARY
        )
        style.map("Custom.TCombobox",
            fieldbackground=[("readonly", BG_TERTIARY)],
            selectbackground=[("readonly", ACCENT_COLOR)],
            selectforeground=[("readonly", BG_DARK)]
        )
        
        self.model_selector = ttk.Combobox(
            model_frame,
            textvariable=self.selected_model,
            values=["flash 2.5", "flash 3"],
            state="readonly",
            width=10,
            font=("Helvetica", 10),
            style="Custom.TCombobox"
        )
        self.model_selector.pack(side=tk.LEFT)
        self.model_selector.bind("<<ComboboxSelected>>", self.on_model_change)
        
        # Message counter
        self.msg_counter = tk.Label(
            toolbar,
            text="0 messages",
            font=("Helvetica", 10),
            bg=BG_DARK,
            fg=TEXT_SECONDARY
        )
        self.msg_counter.pack(side=tk.RIGHT)
        
        # ============== Chat Area ==============
        chat_container = tk.Frame(self.root, bg=BG_DARK, padx=15, pady=5)
        chat_container.pack(fill=tk.BOTH, expand=True)
        
        # Chat area with custom scrollbar styling
        self.chat_area = scrolledtext.ScrolledText(
            chat_container,
            wrap=tk.WORD,
            font=("Helvetica", 12),
            bg=BG_SECONDARY,
            fg=TEXT_PRIMARY,
            state=tk.DISABLED,
            relief=tk.FLAT,
            padx=15,
            pady=15,
            spacing1=2,
            spacing3=2,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
            highlightcolor=ACCENT_COLOR
        )
        self.chat_area.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags for message styling
        self.chat_area.tag_configure("user", foreground=USER_MSG_COLOR, spacing3=5)
        self.chat_area.tag_configure("bot", foreground=BOT_MSG_COLOR, spacing3=5)
        self.chat_area.tag_configure("system", foreground=WARNING_COLOR, justify="center", spacing3=5)
        self.chat_area.tag_configure("timestamp", foreground=TEXT_SECONDARY, font=("Helvetica", 9))
        self.chat_area.tag_configure("user_label", foreground=USER_MSG_COLOR, font=("Helvetica", 10, "bold"))
        self.chat_area.tag_configure("bot_label", foreground=BOT_MSG_COLOR, font=("Helvetica", 10, "bold"))
        self.chat_area.tag_configure("error", foreground=ERROR_COLOR, spacing3=5)
        
        # ============== Typing Indicator ==============
        self.typing_frame = tk.Frame(self.root, bg=BG_DARK)
        self.typing_frame.pack(fill=tk.X, padx=15)
        
        self.typing_label = tk.Label(
            self.typing_frame,
            text="",
            font=("Helvetica", 10, "italic"),
            bg=BG_DARK,
            fg=TEXT_SECONDARY
        )
        self.typing_label.pack(anchor=tk.W)
        
        # ============== Input Area ==============
        input_container = tk.Frame(self.root, bg=BG_DARK, padx=15, pady=15)
        input_container.pack(fill=tk.X)
        
        # Input frame with border effect
        input_frame = tk.Frame(
            input_container, 
            bg=BG_TERTIARY,
            highlightthickness=2,
            highlightbackground=BORDER_COLOR,
            highlightcolor=ACCENT_COLOR
        )
        input_frame.pack(fill=tk.X)
        
        self.message_entry = tk.Entry(
            input_frame,
            font=("Helvetica", 13),
            bg=BG_TERTIARY,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief=tk.FLAT,
            bd=12
        )
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        self.message_entry.bind("<Return>", self.send_message)
        self.message_entry.bind("<Control-Return>", self.send_message)
        self.message_entry.focus()
        
        # Send button with fixed colors
        self.send_button = tk.Button(
            input_frame,
            text=" Send ➤ ",
            font=("Helvetica", 12, "bold"),
            bg=ACCENT_COLOR,
            fg=BG_DARK,  # Dark text on light button
            activebackground=ACCENT_HOVER,
            activeforeground=BG_DARK,  # Keep dark text on hover
            disabledforeground=TEXT_SECONDARY,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.send_message,
            padx=20,
            pady=10
        )
        self.send_button.pack(side=tk.RIGHT, padx=5, pady=5)
        
        # Button hover effects
        self.send_button.bind("<Enter>", lambda e: self.send_button.configure(bg=ACCENT_HOVER))
        self.send_button.bind("<Leave>", lambda e: self.send_button.configure(bg=ACCENT_COLOR))
        
        # ============== Footer ==============
        footer = tk.Frame(self.root, bg=BG_DARK)
        footer.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        # Disconnect button
        self.disconnect_btn = tk.Button(
            footer,
            text="⏻ Disconnect",
            font=("Helvetica", 10),
            bg=BG_TERTIARY,
            fg=ERROR_COLOR,
            activebackground=ERROR_COLOR,
            activeforeground=TEXT_PRIMARY,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.disconnect,
            padx=15,
            pady=5
        )
        self.disconnect_btn.pack(side=tk.LEFT)
        
        # Shortcuts hint
        shortcuts_label = tk.Label(
            footer,
            text="Enter to send • Ctrl+L to clear • Ctrl+E to export",
            font=("Helvetica", 9),
            bg=BG_DARK,
            fg=TEXT_SECONDARY
        )
        shortcuts_label.pack(side=tk.RIGHT)
        
        # Add hover effects to toolbar buttons
        for btn in [self.clear_btn, self.export_btn, self.reconnect_btn]:
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=BG_SECONDARY, fg=TEXT_PRIMARY))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=BG_TERTIARY, fg=TEXT_SECONDARY))
        
        self.disconnect_btn.bind("<Enter>", lambda e: self.disconnect_btn.configure(bg=ERROR_COLOR, fg=TEXT_PRIMARY))
        self.disconnect_btn.bind("<Leave>", lambda e: self.disconnect_btn.configure(bg=BG_TERTIARY, fg=ERROR_COLOR))
    
    def bind_shortcuts(self):
        """Bind keyboard shortcuts"""
        self.root.bind("<Control-l>", lambda e: self.clear_chat())
        self.root.bind("<Control-e>", lambda e: self.export_chat())
        self.root.bind("<Control-r>", lambda e: self.reconnect())
        self.root.bind("<Escape>", lambda e: self.message_entry.focus())
    
    def connect_to_server(self):
        """Connect to the server in a separate thread"""
        def connect():
            try:
                self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.client.connect(ADDR)
                self.connected = True
                self.update_status("Connected", SUCCESS_COLOR)
                self.display_message("Connected to AI Server! Start chatting 💬", "system")
                
                # Start receiving messages
                receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
                receive_thread.start()
                
            except Exception as e:
                self.update_status("Disconnected", ERROR_COLOR)
                self.display_message(f"Failed to connect: {e}", "error")
        
        thread = threading.Thread(target=connect, daemon=True)
        thread.start()
    
    def update_status(self, text, color):
        """Update connection status label"""
        def update():
            self.status_dot.configure(fg=color)
            self.status_label.configure(text=f" {text}")
        self.root.after(0, update)
    
    def show_typing_indicator(self, show=True):
        """Show/hide typing indicator"""
        def update():
            if show:
                self.typing_label.configure(text="🤖 AI is thinking...")
            else:
                self.typing_label.configure(text="")
        self.root.after(0, update)
    
    def on_model_change(self, event=None):
        """Handle model selection change"""
        model = self.selected_model.get()
        self.display_message(f"Switched to {model}", "system")
    
    def send_message(self, event=None):
        """Send message to server"""
        msg = self.message_entry.get().strip()
        if not msg or not self.connected:
            if not self.connected:
                self.display_message("Not connected to server!", "error")
            return
        
        self.message_entry.delete(0, tk.END)
        self.display_message(msg, "user")
        self.show_typing_indicator(True)
        
        # Get selected model
        current_model = self.selected_model.get()
        
        def send():
            try:
                # Create JSON payload with message and model
                payload = json.dumps({
                    "Message": msg,
                    "model": current_model
                })
                message = payload.encode(FORMAT)
                msg_length = len(message)
                send_length = str(msg_length).encode(FORMAT)
                send_length += b' ' * (HEADER - len(send_length))
                self.client.send(send_length)
                self.client.send(message)
            except Exception as e:
                self.show_typing_indicator(False)
                self.display_message(f"Error sending message: {e}", "error")
                self.connected = False
                self.update_status("Disconnected", ERROR_COLOR)
        
        thread = threading.Thread(target=send, daemon=True)
        thread.start()
    
    def receive_messages(self):
        """Continuously receive messages from server"""
        while self.connected:
            try:
                response = self.client.recv(4096).decode(FORMAT)
                if response:
                    self.show_typing_indicator(False)
                    self.display_message(response, "bot")
            except Exception as e:
                if self.connected:
                    self.show_typing_indicator(False)
                    self.display_message("Connection lost.", "error")
                    self.connected = False
                    self.update_status("Disconnected", ERROR_COLOR)
                break
    
    def display_message(self, message, msg_type):
        """Display message in chat area"""
        timestamp = datetime.now().strftime("%H:%M")
        
        def update():
            self.chat_area.configure(state=tk.NORMAL)
            
            if msg_type == "user":
                self.chat_area.insert(tk.END, f"You ", "user_label")
                self.chat_area.insert(tk.END, f"({timestamp})\n", "timestamp")
                self.chat_area.insert(tk.END, f"{message}\n\n", "user")
                self.chat_history.append({"role": "user", "message": message, "time": timestamp})
            elif msg_type == "bot":
                self.chat_area.insert(tk.END, f"🤖 AI ", "bot_label")
                self.chat_area.insert(tk.END, f"({timestamp})\n", "timestamp")
                self.chat_area.insert(tk.END, f"{message}\n\n", "bot")
                self.chat_history.append({"role": "assistant", "message": message, "time": timestamp})
            elif msg_type == "error":
                self.chat_area.insert(tk.END, f"⚠️ {message}\n\n", "error")
            else:
                self.chat_area.insert(tk.END, f"━━━ {message} ━━━\n\n", "system")
            
            self.chat_area.configure(state=tk.DISABLED)
            self.chat_area.see(tk.END)
            
            # Update message counter
            count = len(self.chat_history)
            self.msg_counter.configure(text=f"{count} message{'s' if count != 1 else ''}")
        
        self.root.after(0, update)
    
    def clear_chat(self):
        """Clear the chat area"""
        self.chat_area.configure(state=tk.NORMAL)
        self.chat_area.delete(1.0, tk.END)
        self.chat_area.configure(state=tk.DISABLED)
        self.chat_history.clear()
        self.msg_counter.configure(text="0 messages")
        self.display_message("Chat cleared", "system")
    
    def export_chat(self):
        """Export chat history to a file"""
        if not self.chat_history:
            messagebox.showinfo("Export", "No messages to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("=" * 50 + "\n")
                    f.write("AI ChatBot - Chat Export\n")
                    f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 50 + "\n\n")
                    
                    for msg in self.chat_history:
                        role = "You" if msg["role"] == "user" else "AI"
                        f.write(f"[{msg['time']}] {role}:\n{msg['message']}\n\n")
                
                self.display_message(f"Chat exported to {filename}", "system")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export: {e}")
    
    def reconnect(self):
        """Reconnect to the server"""
        if self.connected:
            self.disconnect()
        
        self.root.after(500, self.connect_to_server)
        self.display_message("Reconnecting...", "system")
    
    def disconnect(self):
        """Disconnect from server"""
        if self.connected:
            try:
                # Send disconnect message
                message = DISCONNECT_MESSAGE.encode(FORMAT)
                msg_length = len(message)
                send_length = str(msg_length).encode(FORMAT)
                send_length += b' ' * (HEADER - len(send_length))
                self.client.send(send_length)
                self.client.send(message)
            except:
                pass
            finally:
                self.connected = False
                try:
                    self.client.close()
                except:
                    pass
                self.update_status("Disconnected", ERROR_COLOR)
                self.display_message("Disconnected from server.", "system")
    
    def on_closing(self):
        """Handle window close"""
        if self.chat_history:
            if messagebox.askyesno("Exit", "Do you want to export chat before leaving?"):
                self.export_chat()
        self.disconnect()
        self.root.destroy()

def main():
    root = tk.Tk()
    
    # Set window icon
    try:
        # Get the directory where the script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(script_dir, "icon.png")
        
        if os.path.exists(icon_path):
            icon = PhotoImage(file=icon_path)
            root.iconphoto(True, icon)
            root._icon = icon  # Keep reference to prevent garbage collection
    except Exception as e:
        print(f"Could not load icon: {e}")
    
    app = ChatClient(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
