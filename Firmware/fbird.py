import random
import time
import ili9341
import controller

#COLORS
SKY = ili9341.color565(173, 216, 230)
PIPE_GREEN = ili9341.color565(83, 192, 62)
TAN = ili9341.color565(222, 216, 149)
GREEN = ili9341.color565(115, 191, 46)
YELLOW = ili9341.color565(250, 225, 50)
BEAK = ili9341.color565(232, 97, 1)
WHITE = ili9341.color565(255, 255, 255)
BLACK = ili9341.color565(0,0,0)

W, H = 320, 240
GROUND_y = 214
BIRD_X = 70
BIRD_SIZE = 14
GRAVITY = .65
PIPE_W = 36
PIPE_GAP = 72
FLAP_VEL = -7
PIPE_SPEED = 3



def draw_bird(x, y):
    d = controller.display
    ix, iy = int(x), int(y)
    d.fill_rectangle(ix, iy, BIRD_SIZE, BIRD_SIZE, YELLOW)
    d.fill_rectangle(ix + 8, iy + 2, 3, 3, WHITE)
    d.fill_rectangle(ix + 9, iy + 3, 2, 2, BLACK)
    d.fill_rectangle(ix + 11, iy + 8, 4, 3, BEAK)

def erase_bird(x, y):
    d = controller.display
    d.fill_rectangle(int(x), int(y), BIRD_SIZE + 2, BIRD_SIZE, SKY)

def update_pipe(old_x, new_x, gap_y):
    d = controller.display
    botp_y = gap_y + PIPE_GAP
    botp_h = GROUND_y - botp_y

    lead_start = max(0, new_x)
    lead_end = min(W, old_x)

    if lead_end > lead_start:
        w = lead_end - lead_start
        if gap_y > 0:
            d.fill_rectangle(lead_start, 0, w, gap_y, PIPE_GREEN)
        if botp_h > 0:
            d.fill_rectangle(lead_start, botp_y, w, botp_h, PIPE_GREEN)

    trail_start = max(0, new_x + PIPE_W)
    trail_end = min(W, old_x + PIPE_W)

    if trail_end > trail_start:
        w = trail_end - trail_start
        if gap_y > 0:
            d.fill_rectangle(trail_start, 0, w, gap_y, SKY)
        if botp_h > 0:
            d.fill_rectangle(trail_start, botp_y, w, botp_h, SKY)

def draw_score(score):
    text = str(score)
    x = (W - len(text) * 8) // 2  #8px per char
    controller.display.draw_text8x8(x, 10, text, WHITE, background=SKY)

def wait_for_btn():
    while controller.button_One.value() == 0:
        time.sleep_ms(20)
    while controller.button_One.value() == 1:
        if controller.button_Two.value() == 0:
            return False
        time.sleep_ms(20)
    return True




def play_a_round():
    d = controller.display

    d.clear(SKY)
    d.fill_rectangle(0, GROUND_y, W, 5, GREEN)
    d.fill_rectangle(0, GROUND_y + 5, W, H - GROUND_y - 5, TAN)

    bird_y = 100.0
    vel_y = 0.0
    score = 0
    last_btn = 1

    pipes = [[330, random.randint(25, 120), False],[455, random.randint(25, 120), False], [580, random.randint(25, 120), False]]

    draw_bird(BIRD_X, bird_y)
    d.draw_text8x8(110, 80, "BTN 1: FLAP", WHITE, background= SKY)
    if not wait_for_btn():
        return -1
    d.fill_rectangle(110, 80, 11 * 8, 8, SKY)
    vel_y = FLAP_VEL
    draw_score(score)

    while True:
        frame_start = time.ticks_ms()

        if controller.button_Two.value() == 0:
            return - 1

        curr_btn = controller.button_One.value()
        if curr_btn == 0 and last_btn == 1:
            vel_y = FLAP_VEL
        last_btn = curr_btn

        old_y = bird_y

        vel_y += GRAVITY
        bird_y += vel_y

        if bird_y < 0:
            bird_y = 0
            vel_y = 0

        for p in pipes:
            old_x = p[0]
            new_x = old_x - PIPE_SPEED
            p[0] = new_x

            if new_x + PIPE_W <= 0:
                p[0] = W + 20
                p[1] = random.randint(25, 115)
                p[2] = False
            else:
                update_pipe(old_x, new_x, p[1])

            if not p[2] and (new_x + PIPE_W) < BIRD_X:
                p[2] = True
                score += 1
                draw_score(score)

            if (BIRD_X + BIRD_SIZE > new_x) and (BIRD_X < new_x + PIPE_W):
                if bird_y < p[1] or (bird_y + BIRD_SIZE) > (p[1] + PIPE_GAP):
                    return score

        if int(old_y) != int(bird_y):
            erase_bird(BIRD_X, old_y)
        draw_bird(BIRD_X, bird_y)

        if bird_y + BIRD_SIZE >= GROUND_y:
            return score

        time_over = time.ticks_diff(time.ticks_ms(), frame_start)
        if time_over < 28:
            time.sleep_ms(28-time_over)

def run():
    high_score = 0
    running = True
    while running == True:
        final_score = play_a_round()
        if final_score == -1:
            break
        if final_score > high_score:
            high_score = final_score

        controller.display.fill_rectangle(84, 78, 152, 68, BLACK)
        controller.display.draw_rectangle(84, 78, 152, 68, WHITE)
        controller.display.draw_text8x8(124, 88, "GAME OVER", WHITE, background=BLACK)
        controller.display.draw_text8x8(108, 106, f"SCORE: {final_score}", WHITE, background= BLACK)
        controller.display.draw_text8x8(108, 122, f"BEST: {high_score}", YELLOW, background= BLACK)
        time.sleep_ms(600)
        if not wait_for_btn():
            break
    
    while controller.button_Two.value() == 0:
        time.sleep_ms(20)















