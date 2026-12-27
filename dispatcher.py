import socket
import os
import xml.etree.ElementTree as ET   

#HOST TXT FILE NEEDED TOR RUN THE ANSIBLE HOSTS
'''
host1 ansible_host=192.168.56.10 ansible_user=vagrant ansible_ssh_private_key_file=~/.ssh/host1_key
host2 ansible_host=192.168.56.11 ansible_user=vagrant ansible_ssh_private_key_file=~/.ssh/host2_key

''' 


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INVENTORY_FILE = os.path.join(BASE_DIR, 'inventory.txt')
TASKS_DIR = os.path.join(BASE_DIR, 'tasks')

def read_inventory(file_path):
    """Reads the inventory.txt file and returns a list of (ip, port) tuples."""
    hosts = []
    with open(file_path, "r") as file:
        for line in file.readlines():
            line = line.strip()
            if not line:
                continue  # skip blank lines
            ip, port = line.split(":")
            hosts.append((ip.strip(), int(port)))

    return hosts


def load_and_package_tasks(tasks_dir):
    """Reads .sh files, constructs an XML payload for each, and returns a list of tasks."""
    tasks = []

    for fileName in os.listdir(tasks_dir):
        if fileName.endswith(".sh"):
            with open(os.path.join(tasks_dir, fileName), "r") as file:
                script = file.read()

            task = ET.Element("task")
            ET.SubElement(task, "name").text = fileName
            ET.SubElement(task, "script").text = script
            tasks.append(ET.tostring(task).decode())

    return tasks


def send_task(ip, port, task):
    """Sends one task to one host and returns the raw response string."""
    client_socket = socket.socket()
    try:
        client_socket.connect((ip, port))
        client_socket.send(task.encode())
        return client_socket.recv(65536).decode()
    finally:
        client_socket.close()


def dispatch_tasks(hosts, tasks):
    """Distributes tasks to hosts using round-robin logic and dispatches them via sockets."""

    for i, task in enumerate(tasks):
        data = None

        # Round-robin start; if that host is down, try the next ones
        for attempt in range(len(hosts)):
            ip, port = hosts[(i + attempt) % len(hosts)]
            try:
                print("dispatching task", i + 1, "to", ip, ":", port)
                data = send_task(ip, port, task)
                break
            except (ConnectionRefusedError, socket.timeout, OSError) as e:
                print("could not reach", ip, ":", port, "->", e)

        if not data:
            print("FAILED: no executor reachable for task", i + 1)
            print("Is executor.py running on the host:port listed in inventory.txt?")
            continue

        response = ET.fromstring(data)
        name = response.find("name").text.strip()
        status = response.find("status").text.strip()
        output = (response.find("output").text or "").strip()

        print(ip, port, name, status)
        print(output)
        print("Response from", ip , data)


# do not change the main function
if __name__ == '__main__':

    hosts = read_inventory(INVENTORY_FILE)
    for host in hosts:
        print(host)

    tasks = load_and_package_tasks(TASKS_DIR)
    for task in tasks:
        print(task)

    dispatch_tasks(hosts, tasks)
    print("Done!!!")     
    