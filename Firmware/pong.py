import time
from controller import controllerSetup
import controller
from ili9341 import color565

controllerSetup()

W = 320
H = 240
BLACK = color565(0,0,0)
WHITE = color565(255,255,255)

PaddleW = 6
PaddleH = 40
BallS = 6
PlayerPaddleSpeed = 5
AISpeed = 3
Win = 5
Center = 2048
Deadzone = 600
Invert = False

def joy_y():
    v = controller.joyY.read() - Center
    if abs(v) < Deadzone:
        return 0
    if v > 0:
        d = 1
    else:
        d = -1

    if Invert:
        return -d
    else:
        return d

def pressed(btn):
    if btn.value() == 0:
        return True
    else:
        return False

def range(number, lowest, highest):
    if number < lowest:
        return lowest
    if number > highest:
        return highest
    return number

def move_paddle(display, x, old_y, new_y):
    if new_y > old_y:
        change = new_y-old_y
        display.fill_rectangle(x, old_y, PaddleW, change, BLACK)
        display.fill_rectangle(x, old_y + PaddleH, PaddleW, change, WHITE)
    else:
        change = old_y - new_y
        display.fill_rectangle(x, new_y + PaddleH, PaddleW, change, BLACK)
        display.fill_rectangle(x, new_y, PaddleW, change, WHITE)

def draw_score(display, player_score, ai_score, ):
    display.draw_text8x8(W // 2-40, 4, str(player_score), WHITE, BLACK)
    display.draw_text8x8(W // 2+32, 4, str(ai_score), WHITE, BLACK)

def play():
    display = controller.display
    display.clear(BLACK)

    player_x = 10
    computer_x = W - 10 - PaddleW
    player_y = (H - PaddleH) // 2
    computer_y = ( H - PaddleH ) // 2  

    ball_x = W // 2
    ball_y = H // 2

    ball_speed_x = 3
    ball_speed_y = 2

    player_score = 0
    ai_score = 0

    draw_score(display, player_score, ai_score)
    display.fill_rectangle(player_x, player_y, PaddleW, PaddleH, WHITE)
    display.fill_rectangle(computer_x, computer_y, PaddleW, PaddleH, WHITE)

    while player_score < Win and ai_score < Win:


        frame_start = time.ticks_ms()

        old_player_y = player_y
        player_y = player_y + joy_y() * PlayerPaddleSpeed
        player_y = range(player_y, 0, H - PaddleH)

        if player_y != old_player_y:
            move_paddle(display, player_x, old_player_y, player_y)

        old_computer_y = computer_y

        target_y = ball_y + BallS // 2 - PaddleH // 2

        if target_y > computer_y + AISpeed:
            computer_y = computer_y + AISpeed
        elif target_y < computer_y - AISpeed:
            computer_y = computer_y - AISpeed

        computer_y = range(computer_y, 0, H - PaddleH)

        if computer_y != old_computer_y:
            move_paddle(display, computer_x, old_computer_y, computer_y)

        display.fill_rectangle(ball_x, ball_y, BallS, BallS, BLACK)

        ball_x = ball_x + ball_speed_x
        ball_y = ball_y + ball_speed_y

        if ball_y <= 0: #Touching the top
            ball_y = 0
            ball_speed_y = -ball_speed_y

        if ball_y >= H - BallS:
            ball_y = H - BallS
            ball_speed_y = -ball_speed_y

        if ball_speed_x < 0 and ball_x <= player_x + PaddleW and ball_x > player_x + -8 and ball_y + BallS >= player_y and ball_y <= player_y + PaddleH:
            ball_x = player_x + PaddleW
            ball_speed_x = -ball_speed_x #Sends it right

            if ball_speed_x < 7:
                ball_speed_x += 1

            ball_center = ball_y + BallS // 2
            paddle_center = player_y + PaddleH // 2
            ball_speed_y = (ball_center - paddle_center) // 6

        if ball_speed_x > 0 and ball_x + BallS >= computer_x and ball_x < computer_x + 8 and ball_y + BallS >= computer_y and ball_y <= computer_y + PaddleH:
            ball_x = computer_x - BallS
            ball_speed_x = -ball_speed_x

            if ball_speed_x > -7:
                ball_speed_x -= 1

            ball_center = ball_y + BallS // 2
            paddle_center = computer_y + PaddleH // 2
            ball_speed_y = (ball_center - paddle_center) // 6

        point_scored = False

        if ball_x < 0:
            ai_score += 1
            ball_speed_x = -3
            point_scored = True

        if ball_x > W - BallS:
            player_score += 1
            ball_speed_x = 3
            point_scored = True

        if point_scored == True:
            ball_x = W // 2
            ball_y = H // 2
            ball_speed_y = 2
            draw_score(display, player_score, ai_score)

            time.sleep_ms(700)

            continue

        display.fill_rectangle(ball_x, ball_y, BallS, BallS, WHITE)

        time_used = time.ticks_diff(time.ticks_ms(), frame_start)
        if time_used < 33:
            time.sleep_ms(33 - time_used)
    if player_score >= Win:
        message = "You Win!"
    else:
        message = "You Lose :("

    display.draw_text8x8(W // 2 - 32, H // 2 - 8, message, WHITE, BLACK )
    display.draw_text8x8(W // 2 - 60, H // 2 + 16, "Press Button 1", WHITE, BLACK)

    time.sleep_ms(500)
    while pressed(controller.button_One) == False:
        time.sleep_ms(20)







    
        

