import socket
import threading
import time

MAXLINES = 1000
HOST = "0.0.0.0"  # Listen on all available interfaces
PORT = 9801
SIZE = 1048576 * 8

# A simple list to simulate lines of data
data_lines = [f"This is line {i}" for i in range(MAXLINES)]
lines_sent_count = 0


def handle_client(conn, addr):
    global lines_sent_count
    print(f"[Vayu Mock] Connection from {addr}")

    while True:
        try:
            message = conn.recv(SIZE).decode().strip()
            if not message:
                break

            if message == "SESSION RESET":
                print("[Vayu Mock] Session reset received.")
                lines_sent_count = 0  # Reset for a new session
                conn.sendall(b"ACK\n")
            elif message == "SENDLINE":
                if lines_sent_count < MAXLINES:
                    line_num = lines_sent_count
                    line_content = data_lines[line_num]
                    response = f"{line_num}\n{line_content}\n"
                    conn.sendall(response.encode())
                    lines_sent_count += 1
                    print(
                        f"[Vayu Mock] Sent line {line_num}. Total sent: {lines_sent_count}"
                    )
                else:
                    conn.sendall(b"NO_MORE_LINES\n")
                    print("[Vayu Mock] No more lines to send.")
            elif message == "SUBMIT":
                print("[Vayu Mock] SUBMIT command received.")
                # Read entry number and max lines
                entry_number = conn.recv(SIZE).decode().strip()
                max_lines_submitted = int(conn.recv(SIZE).decode().strip())

                print(f"[Vayu Mock] Entry Number: {entry_number}")
                print(f"[Vayu Mock] Max Lines Submitted: {max_lines_submitted}")

                # Read and store submitted lines
                submitted_data = []
                for _ in range(max_lines_submitted):
                    line_num = conn.recv(SIZE).decode().strip()
                    line_content = conn.recv(SIZE).decode().strip()
                    submitted_data.append(f"{line_num}: {line_content}")

                print(f"[Vayu Mock] Received {len(submitted_data)} submitted lines.")
                # Optionally save submitted_data to a file for verification

                conn.sendall(b"SUBMIT_ACK\n")
            else:
                print(f"[Vayu Mock] Unknown message: {message}")
                conn.sendall(b"UNKNOWN_CMD\n")
        except Exception as e:
            print(f"[Vayu Mock] Error handling client {addr}: {e}")
            break
    conn.close()
    print(f"[Vayu Mock] Connection with {addr} closed.")


def start_vayu_mock_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    print(f"[Vayu Mock] Mock Vayu server listening on {HOST}:{PORT}")

    while True:
        conn, addr = server_socket.accept()
        client_handler = threading.Thread(target=handle_client, args=(conn, addr))
        client_handler.start()


if __name__ == "__main__":
    start_vayu_mock_server()






















