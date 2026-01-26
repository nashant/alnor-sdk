"""Test Modbus TCP connection to the Alnor gateway."""

import asyncio
import logging
from pymodbus.client import AsyncModbusTcpClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GATEWAY_IP = "172.16.0.208"
MODBUS_PORT = 502

# Register addresses from decompiled code
MAC_ADDRESS_REGISTERS = range(41012, 41015)  # 41012-41014 (3 registers)
DEVICE_PASSWORD_REGISTERS = range(41030, 41034)  # 41030-41033 (4 registers)
WSS_URL_REGISTERS = range(41034, 41091)  # 41034-41090 (57 registers)
GUID_REGISTERS = range(41091, 41099)  # 41091-41098 (8 registers)


async def read_gateway_info():
    """Try to read gateway information via Modbus TCP."""
    logger.info(f"Connecting to gateway at {GATEWAY_IP}:{MODBUS_PORT}")

    client = AsyncModbusTcpClient(
        host=GATEWAY_IP,
        port=MODBUS_PORT,
        timeout=5.0,
    )

    try:
        connected = await client.connect()
        if not connected:
            logger.error("Failed to connect to gateway")
            return

        logger.info("✓ Connected to gateway!")

        # Try to read MAC address
        logger.info("\n=== Reading MAC Address (registers 41012-41014) ===")
        try:
            # Modbus address = register - 40001
            response = await client.read_holding_registers(
                address=41012 - 40001,  # = 1011
                count=3,
                slave=1
            )

            if not response.isError():
                mac_registers = response.registers
                logger.info(f"✓ MAC registers: {mac_registers}")
                # Convert to MAC address format
                mac_bytes = []
                for reg in mac_registers:
                    mac_bytes.append((reg >> 8) & 0xFF)
                    mac_bytes.append(reg & 0xFF)
                mac_addr = ":".join(f"{b:02x}" for b in mac_bytes)
                logger.info(f"  MAC Address: {mac_addr}")
            else:
                logger.error(f"✗ Error reading MAC: {response}")
        except Exception as e:
            logger.error(f"✗ Exception reading MAC: {e}")

        # Try to read device password
        logger.info("\n=== Reading Device Password (registers 41030-41033) ===")
        try:
            response = await client.read_holding_registers(
                address=41030 - 40001,
                count=4,
                slave=1
            )

            if not response.isError():
                password_registers = response.registers
                logger.info(f"✓ Password registers: {password_registers}")
            else:
                logger.error(f"✗ Error reading password: {response}")
        except Exception as e:
            logger.error(f"✗ Exception reading password: {e}")

        # Try to read WebSocket URL
        logger.info("\n=== Reading WebSocket URL (registers 41034-41090) ===")
        try:
            response = await client.read_holding_registers(
                address=41034 - 40001,
                count=57,
                slave=1
            )

            if not response.isError():
                url_registers = response.registers
                # Convert registers to string
                url_bytes = []
                for reg in url_registers:
                    # Each register is 2 bytes
                    url_bytes.append((reg >> 8) & 0xFF)
                    url_bytes.append(reg & 0xFF)

                # Remove null bytes and decode
                url_bytes = [b for b in url_bytes if b != 0]
                try:
                    wss_url = bytes(url_bytes).decode('utf-8')
                    logger.info(f"✓ WebSocket URL: {wss_url}")
                except:
                    logger.info(f"✓ URL registers (hex): {[hex(r) for r in url_registers[:10]]}...")
            else:
                logger.error(f"✗ Error reading WSS URL: {response}")
        except Exception as e:
            logger.error(f"✗ Exception reading WSS URL: {e}")

        # Try to read GUID
        logger.info("\n=== Reading GUID (registers 41091-41098) ===")
        try:
            response = await client.read_holding_registers(
                address=41091 - 40001,
                count=8,
                slave=1
            )

            if not response.isError():
                guid_registers = response.registers
                logger.info(f"✓ GUID registers: {guid_registers}")
                # Convert to GUID string
                guid_bytes = []
                for reg in guid_registers:
                    guid_bytes.append((reg >> 8) & 0xFF)
                    guid_bytes.append(reg & 0xFF)
                guid_str = bytes(guid_bytes).decode('utf-8', errors='ignore').strip('\x00')
                if guid_str:
                    logger.info(f"  GUID: {guid_str}")
            else:
                logger.error(f"✗ Error reading GUID: {response}")
        except Exception as e:
            logger.error(f"✗ Exception reading GUID: {e}")

        # Try to read some standard ventilation registers
        logger.info("\n=== Testing Standard Ventilation Registers ===")
        test_registers = [
            (41000, "VENTILATION_SPEED"),
            (41001, "FAN_SPEED"),
            (41003, "VENTILATION_MODE"),
        ]

        for reg_addr, reg_name in test_registers:
            try:
                response = await client.read_holding_registers(
                    address=reg_addr - 40001,
                    count=1,
                    slave=1
                )

                if not response.isError():
                    value = response.registers[0]
                    logger.info(f"  {reg_name} ({reg_addr}): {value}")
                else:
                    logger.debug(f"  {reg_name} ({reg_addr}): not available")
            except Exception as e:
                logger.debug(f"  {reg_name} ({reg_addr}): error - {e}")

    except Exception as e:
        logger.error(f"Connection error: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(read_gateway_info())
