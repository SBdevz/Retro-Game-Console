from machine import ADC, Pin, SPI
import machine
import ili9341
import time

consoleRunning = -1

def controllerSetup():
    global button_One, button_Two, switch, joyX, joyY, joySwitch, spi, display

    button_One = machine.Pin(16, machine.Pin.IN, Pin.PULL_UP)
    button_Two = machine.Pin(17, machine.Pin.IN, Pin.PULL_UP)
    switch = machine.Pin(12, machine.Pin.IN, Pin.PULL_UP)

    joyX = ADC(Pin(34))
    joyY = ADC(Pin(35))
    joyX.atten(ADC.ATTN_11DB)
    joyY.atten(ADC.ATTN_11DB)
    joySwitch = Pin(26, Pin.IN, Pin.PULL_UP)

    spi = SPI(2, baudrate=40000000, sck=Pin(18), mosi=Pin(23), miso=Pin(19))
    display = ili9341.Display(spi, dc=Pin(2), cs=Pin(15), rst=Pin(4), width=320, height=240, rotation=90)




