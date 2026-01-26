"""Test the actual open ports from nmap."""

import socket
import asyncio
from pymodbus.client import AsyncModbusTcpClient

GATEWAY_IP = "172.16.0.208"

# Ports from nmap output
OPEN_PORTS = [
    3262, 4195, 6101, 15870, 18193, 22130, 27770,
    30025, 31423, 34691, 42022, 42262, 48019, 48796,
    50468, 58797, 58820, 59240, 62294
]


def test_tcp_banner(port, timeout=2):
    """Try to get a banner from the port."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((GATEWAY_IP, port))

        # Try sending some data
        sock.send(b"\x00\x00\x00\x00\x00\x06\x01\x03\x00\x00\x00\x01")  # Modbus query

        try:
            data = sock.recv(1024)
            if data:
                return f"Response: {data.hex()[:40]}..."
        except socket.timeout:
            pass

        sock.close()
        return "Connected (no response)"
    except socket.timeout:
        return "Timeout"
    except ConnectionRefusedError:
        return "Refused"
    except Exception as e:
        return f"Error: {str(e)[:30]}"


async def test_modbus_on_port(port):
    """Try Modbus TCP on a specific port."""
    try:
        client = AsyncModbusTcpClient(host=GATEWAY_IP, port=port, timeout=2.0)
        connected = await client.connect()

        if connected:
            # Try to read a register
            response = await client.read_holding_registers(address=0, count=1, slave=1)
            client.close()

            if not response.isError():
                return f"Modbus OK! Value: {response.registers}"
            else:
                return "Modbus error response"
        else:
            return "Modbus failed to connect"
    except Exception as e:
        return f"Modbus exception: {str(e)[:30]}"


async def main():
    """Test all open ports."""
    print(f"Testing ports on {GATEWAY_IP}\n")

    # First, quick TCP test
    print("=== TCP Connection Tests ===")
    for port in OPEN_PORTS[:10]:  # Test first 10
        result = test_tcp_banner(port)
        print(f"Port {port}: {result}")

    print("\n=== Modbus TCP Tests ===")
    # Test a few ports for Modbus
    test_ports = [3262, 4195, 42022, 50468]  # Sample a few

    for port in test_ports:
        print(f"Port {port}...", end=" ")
        result = await test_modbus_on_port(port)
        print(result)

    # Also test port 502 one more time
    print(f"\nPort 502 (standard Modbus)...", end=" ")
    result = await test_modbus_on_port(502)
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
