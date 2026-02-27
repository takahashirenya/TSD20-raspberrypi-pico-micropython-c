from machine import UART, Pin
import time

# ====== UART設定（ここはあなたの配線に合わせて変更） ======
# 例: Pico UART1 を使う（TX=GP4, RX=GP5）
UART_ID = 1
PICO_TX = 4  # Pico TX -> sensor RX
PICO_RX = 5  # Pico RX <- sensor TX

uart = UART(
    UART_ID,
    baudrate=460800,
    bits=8,
    parity=None,
    stop=1,
    tx=Pin(PICO_TX),
    rx=Pin(PICO_RX),
    timeout=50
)

def checksum(buf):
    # buf: bytes/bytearray
    # 「2バイト目〜最後から2バイト目を加算して反転」
    s = 0
    for b in buf[1:-1]:
        s = (s + b) & 0xFF
    return (~s) & 0xFF

def read_frame(timeout_ms=300):
    """
    0x5A始まりの6バイト応答を読む
    期待: 5A 9F 02 1F 1F 20
    """
    t0 = time.ticks_ms()
    buf = bytearray()

    while time.ticks_diff(time.ticks_ms(), t0) < timeout_ms:
        n = uart.any()
        if n:
            buf.extend(uart.read(n))

        # 0x5A の位置に合わせて切り出し
        while True:
            if len(buf) < 6:
                break
            try:
                i = buf.index(0x5A)
            except ValueError:
                buf.clear()
                break

            if len(buf) - i < 6:
                # まだ6バイト揃ってない
                break

            frame = bytes(buf[i:i+6])
            # 消費
            del buf[:i+6]
            return frame

        time.sleep_ms(1)

    return None

# ====== Change IIC コマンド送信 ======
# マニュアル: 5A 1F 02 1F 1F A0 :contentReference[oaicite:3]{index=3}
cmd = bytes([0x5A, 0x1F, 0x02, 0x1F, 0x1F, 0xA0])

# 念のため受信バッファ掃除
while uart.any():
    uart.read()

print("Send Change IIC:", cmd)
uart.write(cmd)

# 応答待ち
resp = read_frame()
print("Resp:", resp)

if resp is None:
    print("No response (timeout). 配線/ボーレート/センサー動作状態を確認してください。")
else:
    # チェックサム検証
    calc = checksum(resp[:-0])  # 6バイトフレーム想定（最後がchecksum）
    # 上のchecksum関数は「最後の1バイトがchecksum」の前提なので、
    # resp自体で照合するなら下のように
    calc = (~((resp[1] + resp[2] + resp[3] + resp[4]) & 0xFF)) & 0xFF

    if resp[0] == 0x5A and resp[-1] == calc and resp[1] == 0x9F:
        print("Change to IIC succeeded.")
        print("この後UART出力が止まる/変わることがあります。I2C配線に切り替えてscanしてください。")
    else:
        print("Unexpected response or checksum error.")
        print("Expected: b'\\x5A\\x9F\\x02\\x1F\\x1F\\x20'")