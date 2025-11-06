import socket
import ssl
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox


HOST = "127.0.0.1"
PORT = 8888


class ClientGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("SSL Client")

        self.text_area = scrolledtext.ScrolledText(self.window, width=60, height=20)
        self.text_area.pack(padx=10, pady=10)

        self.entry = tk.Entry(self.window, width=40)
        self.entry.pack(side=tk.LEFT, padx=10)

        tk.Button(self.window, text="Send", command=self.send_message).pack(side=tk.LEFT)
        tk.Button(self.window, text="Connect", bg="green", fg="white",
                  command=self.connect_server).pack(side=tk.LEFT, padx=5)
        tk.Button(self.window, text="Disconnect", bg="red", fg="white",
                  command=self.disconnect).pack(side=tk.LEFT)

        self.client_socket = None
        self.is_connected = False

    def log_message(self, msg):
        self.text_area.insert(tk.END, msg + "\n")
        self.text_area.see(tk.END)

    def connect_server(self):
        if self.is_connected:
            messagebox.showinfo("Client", "Already connected.")
            return
        try:
            context = ssl._create_unverified_context()  # Bỏ verify để tránh lỗi tự ký
            raw_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket = context.wrap_socket(raw_sock, server_hostname=HOST)
            self.client_socket.connect((HOST, PORT))
            self.is_connected = True
            self.log_message("Connected to server.")
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def receive_messages(self):
        while self.is_connected:
            try:
                data = self.client_socket.recv(1024)
                if not data:
                    break
                msg = data.decode()
                self.log_message(f"Server: {msg}")
            except:
                break
        self.log_message("Disconnected from server.")
        self.is_connected = False

    def send_message(self):
        msg = self.entry.get()
        if msg and self.is_connected:
            try:
                self.client_socket.send(msg.encode())
                self.entry.delete(0, tk.END)
            except Exception as e:
                self.log_message(f"Error sending: {e}")

    def disconnect(self):
        if self.is_connected:
            self.is_connected = False
            try:
                self.client_socket.close()
            except:
                pass
            self.log_message("Disconnected.")

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    gui = ClientGUI()
    gui.run()
