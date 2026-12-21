import controller
from gameExample import exampleGame
import time

controller.controllerSetup()


while True:
    if controller.switch.value() == 0: 
        pass
    time.sleep_ms(20)


    

    
    