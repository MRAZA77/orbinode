import socket
import subprocess
import sys
import xml.etree.ElementTree as ET

# Configuration (optionally pass a port: python3 executor.py 5001)
HOST = '192.168.56.11'
PORT = 5500

# 1. Start the server
socket_server = socket.socket()
socket_server.bind((HOST, PORT))
socket_server.listen()
print("executor running on", HOST, ":", PORT)


def build_response(name, status, output):
    response = ET.Element("response")
    ET.SubElement(response, "name").text = name
    ET.SubElement(response, "status").text = status
    ET.SubElement(response, "output").text = output
    return ET.tostring(response).decode()

def execute_tasks(name, script):
    print("executing", name)

    try:

        process = subprocess.run(["bash", "-c", script],
                                 capture_output=True, text=True)
        if process.returncode == 0:
            result = build_response(name, "success", process.stdout.strip())
        else:
            result = build_response(name, "failed", process.stderr.strip())
    except FileNotFoundError:
        result = build_response(name, "failed",
                                "bash was not found (install Git Bash or WSL)")

    print("sent response", name)
    return result


# 2. Loop: accept a connection, receive a task, execute it, send the result back
while True:
    conn, addr = socket_server.accept()
    print("connection received from", str(addr))

    try:
        data = conn.recv(65536).decode()
        if data:
            task = ET.fromstring(data)
            name = task.find("name").text.strip()
            script = task.find("script").text.strip()
            conn.send(execute_tasks(name, script).encode())
    except Exception as e:
        # never let one bad task kill the executor
        print("error handling task:", e)
        try:
            conn.send(build_response("unknown", "failed", str(e)).encode())
        except Exception:
            pass
    finally:
        conn.close()
