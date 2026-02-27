from machine import Pin, I2C
import time

ADDR = 0x52  # default I2C address (7-bit)

# Pico I2C0: SDA=GP0, SCL=GP1 の例
i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=100000)

print("Scan:", [hex(a) for a in i2c.scan()])

def write_reg(reg, val):
    # single register write: [reg][data]
    i2c.writeto(ADDR, bytes([reg, val]))

def read_regs(start_reg, n):
    # multiple registers read sequence (repeated start)
    i2c.writeto(ADDR, bytes([start_reg]), False)  # stop=False
    return i2c.readfrom(ADDR, n)

# --- Laser ON (0x02 = 1) ---
# 0x02 Laser control: 0=off, 1=on :contentReference[oaicite:2]{index=2}
try:
    write_reg(0x02, 0x01)
    print("Laser ON")
except Exception as e:
    print("Laser ON write failed:", e)

# --- Distance continuous read ---
while True:
    try:
        d = read_regs(0x00, 2)            # 0x00 high, 0x01 low
        dist = (d[0] << 8) | d[1]
        print(dist, "mm")
    except Exception as e:
        print("I2C read error:", e)
    time.sleep(0.05)