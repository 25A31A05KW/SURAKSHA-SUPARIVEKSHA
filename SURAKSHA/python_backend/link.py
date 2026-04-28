import serial

# CHANGE THIS to the 'Incoming' port from Step 1
COM_PORT = 'COM3' 

try:
    print(f"Opening {COM_PORT}... Standing by for Vahakaraksha.")
    # This line opens the laptop's 'ear' to listen
    ser = serial.Serial(COM_PORT, 9600, timeout=1)
    
    print("SUCCESS: Laptop is listening. NOW go to your phone and tap CONNECT.")
    
    while True:
        if ser.in_waiting > 0:
            data = ser.readline().decode('utf-8').strip()
            print(f"Data Received: {data}")
            
except Exception as e:
    print(f"ERROR: {e}")
    print("Make sure no other program is using the COM port and Bluetooth is ON.")