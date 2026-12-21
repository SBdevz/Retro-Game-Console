from machine import ADC, Pin, SPI
import controller
import time
from ili9341 import color565

from controller import controllerSetup

controllerSetup()

def exampleGame(): 
    black = color565(0, 0, 0)
    white = color565(255, 255, 255)
    cyan = color565(0, 255, 255)

    CENTER = 2048
    DEADZONE = 600

    def read_inputs():
        dx = controller.joyX.read() - CENTER
        dy = controller.joyY.read() - CENTER

        joy_x = 0 if abs(dx) < DEADZONE else dx
        joy_y = 0 if abs(dy) < DEADZONE else dy

        btn1_pressed = controller.button_One.value() == 0
        btn2_pressed = controller.button_Two.value() == 0
        joy_btn_pressed = controller.joySwitch.value() == 0

        return joy_x, joy_y, btn1_pressed, btn2_pressed, joy_btn_pressed

    display = controller.display
    display.clear(black)

    px = 160
    py = 120
    size = 12
    last_x = None
    last_y = None
    last_color = None

    while True:
        if controller.switch.value() != 0:
            display.clear(black)
            return

        joy_x, joy_y, btn1_pressed, btn2_pressed, joy_btn_pressed = read_inputs()

        if joy_x < 0:
            px -= 3
        elif joy_x > 0:
            px += 3
        if joy_y < 0:
            py -= 3
        elif joy_y > 0:
            py += 3

        px = max(0, min(320 - size, px))
        py = max(0, min(240 - size, py))

        square_color = cyan if (btn1_pressed or btn2_pressed or joy_btn_pressed) else white

        if (px, py, square_color) != (last_x, last_y, last_color):
            if last_x is not None and last_y is not None:
                display.fill_rectangle(last_x, last_y, size, size, black)
            display.fill_rectangle(px, py, size, size, square_color)
            last_x = px
            last_y = py
            last_color = square_color

        if btn1_pressed:
            print("Button One is Pressed")
        if btn2_pressed:
            print("Button 2 is Pressed")
        if joy_btn_pressed:
            print("Joystick button is pressed")

        time.sleep_ms(20)