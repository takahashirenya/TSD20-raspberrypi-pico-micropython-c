from machine import UART, Pin
import time

HEADER_BYTE = 0x5C

# --- UART1 設定 ---
# Pico: UART1 のピン例 (TX=GP4, RX=GP5)
UART1_RX_PIN = 5   # Pico側 RX <- センサーTX
UART1_TX_PIN = 4   # Pico側 TX -> センサーRX（使わないなら未接続でもOK）

uart = UART(
    1,
    baudrate=460800,
    bits=8,
    parity=None,
    stop=1,
    rx=Pin(UART1_RX_PIN),
    tx=Pin(UART1_TX_PIN),
    timeout=10
)

rxBuffer = bytearray(4)
bufferIndex = 0
packetStarted = False

def check_sum(pbuff):
    # pbuff は bytes/bytearray (距離2バイト分)
    s = (pbuff[0] + pbuff[1]) & 0xFF
    return (~s) & 0xFF

def processPacket(pkt):
    # pkt: 4 bytes [0]=0x5C, [1]=dist_L, [2]=dist_H, [3]=chk
    checksum = check_sum(pkt[1:3])
    if checksum == pkt[3]:
        distance = (pkt[2] << 8) | pkt[1]
        print("Valid Data | Distance:", distance, "mm")
    else:
        print("Checksum Error | Expected: 0x%02X" % checksum)

print("UART1 Receiver Ready")

while True:
    # Arduinoの while(Serial1.available()) 相当
    if uart.any():
        inByte = uart.read(1)
        if not inByte:
            continue
        b = inByte[0]

        # ヘッダ探索
        if not packetStarted:
            if b == HEADER_BYTE:
                rxBuffer[0] = b
                bufferIndex = 1
                packetStarted = True
        else:
            rxBuffer[bufferIndex] = b
            bufferIndex += 1

            if bufferIndex >= 4:
                processPacket(rxBuffer)
                packetStarted = False
                bufferIndex = 0
    else:
        # CPU使い切り防止
        time.sleep_ms(1)