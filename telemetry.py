import socket
import struct
import time
import math
import serial

UDP_IP = "127.0.0.1"
UDP_PORT = 5005
SERIAL_PORT = "COM3"
BAUD_RATE = 115200
SIMULATION = True
SEND_INTERVAL = 0.02

def format_gear(raw_gear: int) -> str:
    if raw_gear == 0:
        return "R"
    if raw_gear == 1:
        return "N"
    return str(raw_gear - 1)

def main():
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout = 0.1)
    time.sleep(1.5)
    sock = None

    if SIMULATION:
        print("SIMULATION MODE -> Active")
    else:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((UDP_IP, UDP_PORT))
        sock.settimeout(0.5)
        print(f"Reading Telemetry Data -> Active")

    t0 = time.time()
    last_send = 0.0

    try:
        while True:
            if SIMULATION :
                elapsed = time.time() - t0
                phase = (math.sin(elapsed * 0.8) + 1.0) / 2.0
                rpm = int(800 + phase * 7200)
                speed_kmh = int(phase * 240)
                gear_str = str(min(6,max (1, int(phase * 6) + 1)))

            else:
                try:
                    data, _ = sock.recvfrom(256)
                except socket.timeout:
                    continue

                if len(data) < 20:
                    continue

                _,_,_, raw_gear, _, speed_ms, rpm_float = struct.unpack("<I4sHBBff", data[:20])
                speed_kmh = int(round(speed_ms * 3.6))
                rpm = int(round(rpm_float))
                gear_str = format_gear(raw_gear)

            now = time.time()
            if now - last_send >= SEND_INTERVAL:
                packet = f"S:{speed_kmh},R:{rpm},G:{gear_str}\n"
                ser.write(packet.encode('ascii'))
                print(packet.strip())
                last_send = now

            if SIMULATION:
                time.sleep(SEND_INTERVAL)

    except KeyboardInterrupt:
        print("\nTurned Off by user")
    finally:
        ser.close()
        if sock:
            sock.close()

if __name__ == "__main__":
    main()

