"""Test UDP discovery of Alnor bridge device."""

import socket
import time

# UDP discovery port from decompiled code
DISCOVERY_PORT = 35353
DEVICE_IP = "172.16.0.208"


def test_udp_discovery():
    """Try UDP broadcast discovery."""
    print(f"Testing UDP discovery on port {DISCOVERY_PORT}")

    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.settimeout(3.0)

    try:
        # Try empty broadcast (some devices respond to any UDP packet)
        print(f"\n1. Sending empty UDP broadcast...")
        sock.sendto(b"", ("<broadcast>", DISCOVERY_PORT))

        # Listen for responses
        try:
            data, addr = sock.recvfrom(8192)
            print(f"✓ Response from {addr}:")
            print(f"  Data length: {len(data)} bytes")
            print(f"  Data (hex): {data.hex()}")
            print(f"  Data (ascii): {data}")
        except socket.timeout:
            print("✗ No response to empty broadcast")

        # Try simple discovery packet
        print(f"\n2. Sending discovery packet...")
        discovery_packet = b"DISCOVER"
        sock.sendto(discovery_packet, ("<broadcast>", DISCOVERY_PORT))

        try:
            data, addr = sock.recvfrom(8192)
            print(f"✓ Response from {addr}:")
            print(f"  Data length: {len(data)} bytes")
            print(f"  Data (hex): {data.hex()}")
        except socket.timeout:
            print("✗ No response to discovery packet")

        # Try directed UDP to specific IP
        print(f"\n3. Sending direct UDP to {DEVICE_IP}...")
        sock.sendto(b"", (DEVICE_IP, DISCOVERY_PORT))

        try:
            data, addr = sock.recvfrom(8192)
            print(f"✓ Response from {addr}:")
            print(f"  Data length: {len(data)} bytes")
            print(f"  Data (hex): {data.hex()}")
        except socket.timeout:
            print("✗ No response from device")

        # Try listening for any unsolicited broadcasts
        print(f"\n4. Listening for unsolicited broadcasts (3s)...")
        sock.bind(("", DISCOVERY_PORT))
        start_time = time.time()

        while time.time() - start_time < 3:
            try:
                data, addr = sock.recvfrom(8192)
                print(f"✓ Received broadcast from {addr}:")
                print(f"  Data length: {len(data)} bytes")
                print(f"  Data (hex): {data.hex()}")
            except socket.timeout:
                continue

        print("✗ No unsolicited broadcasts")

    except Exception as e:
        print(f"Error: {e}")

    finally:
        sock.close()


if __name__ == "__main__":
    test_udp_discovery()
