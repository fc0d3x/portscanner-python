import socket
from ipaddress import ip_address
from concurrent.futures import ThreadPoolExecutor, as_completed

# Function to scan a single port
def scan_port(ip: str, port: int, timeout: float = 0.5) -> bool:
    """Return True if TCP port is open on ip."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            return sock.connect_ex((ip, port)) == 0
    except OSError:
        return False

# Function to scan ports concurrently on a single IP
def scan_ports(ip: str, ports, timeout: float = 0.5, workers: int = 200):
    """Scan all ports concurrently; return sorted list of open ports."""
    open_ports = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(scan_port, ip, p, timeout): p for p in ports}
        for fut in as_completed(futures):
            p = futures[fut]
            if fut.result():
                open_ports.append(p)
    return sorted(open_ports)

# Main function to run the scan
if __name__ == "__main__":
    target = "x.x.x.x"  # Replace with the target IP
    ports = range(1, 65535)  # Scan all ports (1 to 65535)
    
    try:
        ip_address(target)  # Validate if the target IP is correct
    except ValueError:
        raise SystemExit(f"Invalid IP: {target}")
    
    try:
        print(f"Scanning {target} for open ports...")
        open_ports = scan_ports(target, ports)
        if open_ports:
            print(f"{target} open ports: {open_ports}")
        else:
            print(f"No open ports found on {target}.")
    except KeyboardInterrupt:
        print("\nScan aborted by user.")
