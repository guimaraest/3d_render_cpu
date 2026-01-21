import time
import serial
import threading


class SerialConnection:
    def __init__(self, port, baud_rate=9600):
        self.port = port
        self.baud_rate = baud_rate
        self.running = False
        self.values = None
        self.thread = threading.Thread(target=self.read_data)

    def __str__(self):
        return f'object arduino | running: {self.running} | port: {self.port}'

    def connect(self):
        self.running = True
        try:
            self.ser = serial.Serial(self.port, self.baud_rate)
            time.sleep(2)
        except serial.SerialException as e:
            print(f'Error: {e}')
        self.thread.start()

    def read_data(self):
        while self.running:
            if self.ser.in_waiting:
                try:
                    data = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    str_values = data.split('/')
                    self.values = list(map(int, str_values))
                except Exception as e:
                    print(f'Error reading data: {e}')
                    self.values = None

    def stop(self):
        self.running = False
        if self.ser:
            self.ser.close()
        self.thread.join()
