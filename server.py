import socket
import ssl
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox


HOST = "127.0.0.1"
PORT = 8888

clients = []  # Danh sách client đang kết nối
server_socket = None
is_running = False

def handle_client(conn, addr, gui):
    """Xử lý từng client"""
    global clients
    gui.log_message(f"Client connected: {addr}")

    try:
        while is_running:
            data = conn.recv(1024)
            if not data:
                break
            msg = data.decode()
            gui.log_message(f"Client {addr}: {msg}")

            # --- phản hồi lại cho client gửi ---
            reply = f"Server received: {msg}"
            conn.send(reply.encode())

            # --- tùy chọn: gửi broadcast đến tất cả client khác ---
            for c in clients:
                if c != conn:
                    try:
                        c.send(f"[Broadcast from {addr}]: {msg}".encode())
                    except:
                        pass

    except Exception as e:
        gui.log_message(f"Error with {addr}: {e}")
    finally:
        conn.close()
        if conn in clients:
            clients.remove(conn)
        gui.log_message(f"Client disconnected: {addr}")

def start_server(gui):
    """Bắt đầu server"""
    global server_socket, is_running
    if is_running:
        messagebox.showinfo("Server", "Server is already running.")
        return
    try:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(certfile="ssl_certs/server.crt", keyfile="ssl_certs/server.key")

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)

        ssl_socket = context.wrap_socket(server_socket, server_side=True)
        gui.log_message(f"Server running on {HOST}:{PORT}")

        is_running = True

        def accept_clients():
            while is_running:
                try:
                    conn, addr = ssl_socket.accept()
                    clients.append(conn)
                    threading.Thread(target=handle_client, args=(conn, addr, gui), daemon=True).start()
                except:
                    break

        threading.Thread(target=accept_clients, daemon=True).start()
    except Exception as e:
        messagebox.showerror("Error", f"Cannot start server: {e}")


def stop_server(gui):
    """Dừng server"""
    global is_running, clients, server_socket
    is_running = False

    for c in clients:
        try:
            c.close()
        except:
            pass
    clients.clear()

    if server_socket:
        try:
            server_socket.close()
        except:
            pass

    gui.log_message("Server stopped.")


def broadcast_message(msg, gui):
    """Gửi tin nhắn đến tất cả client"""
    global clients
    for c in clients:
        try:
            c.send(msg.encode())
        except:
            clients.remove(c)
    gui.log_message(f"Broadcast: {msg}")


# ---------------- GUI ----------------
class ServerGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("SSL Server")

        self.text_area = scrolledtext.ScrolledText(self.window, width=60, height=20)
        self.text_area.pack(padx=10, pady=10)

        self.entry = tk.Entry(self.window, width=40)
        self.entry.pack(side=tk.LEFT, padx=10)

        tk.Button(self.window, text="Send Broadcast", command=self.send_broadcast).pack(side=tk.LEFT)
        tk.Button(self.window, text="Start Server", bg="green", fg="white",
                  command=lambda: start_server(self)).pack(side=tk.LEFT, padx=5)
        tk.Button(self.window, text="Stop Server", bg="red", fg="white",
                  command=lambda: stop_server(self)).pack(side=tk.LEFT)

    def log_message(self, msg):
        self.text_area.insert(tk.END, msg + "\n")
        self.text_area.see(tk.END)

    def send_broadcast(self):
        msg = self.entry.get()
        if msg:
            broadcast_message(msg, self)
            self.entry.delete(0, tk.END)

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    gui = ServerGUI()
    gui.run()
