<h1><img src="orbinode_logo.png" alt="" width="55" align="left">OrbiNode - Remote Task Dispatcher Engine</h1>

A lightweight remote task runner. One controller hands Bash scripts to a set of Linux nodes, each node runs its script, and the result comes back over the network.

Built with Python’s standard library, with Vagrant and Ansible for the lab setup.

## How it works

```mermaid
flowchart LR
    D["dispatcher.py<br/>(controller)"]
    E1["executor1.py<br/>(node 1)"]
    E2["executor2.py<br/>(node 2)"]

    D -- "tasks 1, 3, 5" --> E1
    D -- "tasks 2, 4, 6" --> E2
    E1 -. "XML results" .-> D
    E2 -. "XML results" .-> D
```

1. The dispatcher reads node addresses from `inventory.txt` and scripts from `tasks/`.
2. Each script is wrapped in an XML message and sent to the next node in turn (round-robin).
3. The node runs the script and captures its output.
4. It replies with the status and either `stdout` (success) or `stderr` (failure).

If a node can’t be reached, the dispatcher passes the task to the next one in line.

## Protocol

Request:

```xml
<task>
  <name>get_cores.sh</name>
  <script>#!/bin/bash
nproc</script>
</task>
```

Response:

```xml
<response>
  <name>get_cores.sh</name>
  <status>success</status>
  <output>4</output>
</response>
```

## Included tasks

| Script | Reports |
| --- | --- |
| `get_cores.sh` | Available processing units |
| `count_packages.sh` | Installed Debian/Ubuntu packages |
| `disk_usage.sh` | Root partition usage (%) |
| `free_memory.sh` | Available RAM (MB) |
| `get_kernel.sh` | Kernel release |
| `get_uptime.sh` | Time since last reboot |

## Project structure

```
.
├── dispatcher.py     # controller
├── executor1.py      # executor for node 1
├── executor2.py      # executor for node 2
├── inventory.txt     # node addresses used by the dispatcher
├── hosts             # Ansible inventory
├── Vagrantfile       # virtual machine definitions
└── tasks/            # Bash scripts to dispatch
```

## Getting started

You need Python 3, Vagrant and VirtualBox.

1. Start both virtual machines:

   ```bash
   vagrant up
   ```

2. In a new terminal, start the first executor:

   ```bash
   vagrant ssh host1
   python3 /vagrant/executor1.py
   ```

3. In another terminal, start the second:

   ```bash
   vagrant ssh host2
   python3 /vagrant/executor2.py
   ```

4. From the project folder on your computer, run the dispatcher:

   ```bash
   python3 dispatcher.py
   ```

To add a task, place a new `.sh` file in `tasks/`.

## Security

The executor runs any script it receives, with no authentication or encryption. Use it only on an isolated lab network.
