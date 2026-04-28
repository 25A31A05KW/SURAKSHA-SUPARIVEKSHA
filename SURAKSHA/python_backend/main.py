import bluetooth
import time

# 🔵 YOUR PHONE BLUETOOTH ADDRESS
phone_mac = "8c:4e:46:71:aa:88"

# =========================
# CONNECT FUNCTION
# =========================
def connect():
    while True:
        try:
            sock = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            sock.connect((phone_mac, 1))
            print("✅ Bluetooth Connected")
            return sock
        except:
            print("❌ Trying to connect...")
            time.sleep(2)

sock = connect()

# =========================
# MAIN LOOP
# =========================
drowsy = False
counter = 0

while True:
    try:
        # -------------------------
        # SIMPLE DEMO LOGIC
        # -------------------------
        counter += 1

        # simulate AI change every 5 seconds
        if counter % 5 == 0:
            drowsy = not drowsy

        # -------------------------
        # MESSAGE TO MOBILE
        # -------------------------
        if drowsy:
            msg = "DROWSY"
        else:
            msg = "NORMAL"

        sock.send(msg)
        print("Sent:", msg)

        time.sleep(1)

    except Exception as e:
        print("⚠ Disconnected, reconnecting...")
        try:
            sock.close()
        except:
            pass
        sock = connect()