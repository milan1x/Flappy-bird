import pygame
import random
import sys
import math
import os

pygame.init()
WIDTH, HEIGHT = 400, 600
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird Advanced")

clock = pygame.time.Clock()
FONT = pygame.font.SysFont("Arial", 32, bold=True)
SMALL_FONT = pygame.font.SysFont("Arial", 22)

# ---------- Simple Sounds (NO numpy, NO sndarray) ----------
pygame.mixer.init()

def make_beep(frequency, duration_ms):
    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    buf = bytearray()

    for i in range(n_samples):
        t = i / sample_rate
        value = int(127 * (1 + math.sin(2 * math.pi * frequency * t)))
        buf.append(value)

    return pygame.mixer.Sound(buffer=bytes(buf))

SND_JUMP = make_beep(900, 80)
SND_SCORE = make_beep(700, 120)
SND_HIT = make_beep(200, 200)

# ---------- Load High Score ----------
if not os.path.exists("highscore.txt"):
    with open("highscore.txt", "w") as f:
        f.write("0")

with open("highscore.txt", "r") as f:
    HIGH_SCORE = int(f.read().strip())

# ---------- Bird ----------
class Bird:
    def __init__(self):
        self.x = 60
        self.y = HEIGHT//2
        self.vel = 0
        self.size = 30
        self.flap_frame = 0

    def draw(self, win):
        self.flap_frame += 1
        wing_offset = 5 * math.sin(self.flap_frame * 0.3)

        pygame.draw.circle(win, (255, 220, 0), (self.x, int(self.y)), self.size//2)
        pygame.draw.circle(win, (255, 180, 0),
                           (self.x - 8, int(self.y + wing_offset)),
                           self.size//4)

    def update(self):
        self.vel += 0.35
        self.y += self.vel

    def jump(self):
        self.vel = -7
        SND_JUMP.play()

    def get_rect(self):
        return pygame.Rect(self.x - self.size//2, self.y - self.size//2, self.size, self.size)

# ---------- Pipes ----------
class Pipe:
    def __init__(self):
        self.x = WIDTH
        self.height = random.randint(100, HEIGHT - 260)
        self.gap = 160

    def update(self):
        self.x -= 3

    def offscreen(self):
        return self.x + 70 < 0

    def draw(self, win):
        pygame.draw.rect(win, (0, 200, 0), (self.x, 0, 70, self.height))
        pygame.draw.rect(win, (0, 160, 0), (self.x + 10, 0, 10, self.height))

        bottom_top = self.height + self.gap
        pygame.draw.rect(win, (0, 200, 0), (self.x, bottom_top, 70, HEIGHT - bottom_top))
        pygame.draw.rect(win, (0, 160, 0), (self.x + 10, bottom_top, 10, HEIGHT - bottom_top))

    def get_rects(self):
        return (
            pygame.Rect(self.x, 0, 70, self.height),
            pygame.Rect(self.x, self.height + self.gap, 70, HEIGHT)
        )

# ---------- Scrolling Ground ----------
GROUND_HEIGHT = 80
ground_x = 0

def draw_ground():
    global ground_x
    ground_x -= 3
    if ground_x <= -WIDTH:
        ground_x = 0

    pygame.draw.rect(win, (222, 216, 149), (ground_x, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT))
    pygame.draw.rect(win, (222, 216, 149), (ground_x + WIDTH, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT))

# ---------- Menu Screens ----------
def draw_center_text(text, y, font=FONT):
    surf = font.render(text, True, (255, 255, 255))
    win.blit(surf, (WIDTH//2 - surf.get_width()//2, y))

def menu_screen():
    while True:
        win.fill((135, 206, 250))
        draw_center_text("FLAPPY BIRD", 150)
        draw_center_text("Press SPACE to start", 260, SMALL_FONT)
        draw_center_text(f"High Score: {HIGH_SCORE}", 330, SMALL_FONT)

        pygame.display.update()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                return

def game_over_screen(score):
    global HIGH_SCORE
    if score > HIGH_SCORE:
        HIGH_SCORE = score
        with open("highscore.txt", "w") as f:
            f.write(str(score))

    while True:
        win.fill((135, 206, 250))
        draw_center_text("GAME OVER", 150)
        draw_center_text(f"Score: {score}", 250, SMALL_FONT)
        draw_center_text(f"High Score: {HIGH_SCORE}", 300, SMALL_FONT)
        draw_center_text("Press SPACE to restart", 380, SMALL_FONT)

        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                return

# ---------- Main Game ----------
def main():
    bird = Bird()
    pipes = []
    score = 0
    frame = 0
    global ground_x

    while True:
        clock.tick(60)
        win.fill((135, 206, 250))

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                bird.jump()

        bird.update()
        if bird.y > HEIGHT - GROUND_HEIGHT or bird.y < 0:
            SND_HIT.play()
            return game_over_screen(score)

        frame += 1
        if frame % 100 == 0:
            pipes.append(Pipe())

        for p in pipes:
            p.update()
            p.draw(win)

            if bird.get_rect().colliderect(p.get_rects()[0]) or bird.get_rect().colliderect(p.get_rects()[1]):
                SND_HIT.play()
                return game_over_screen(score)

            if p.x + 70 < bird.x and not hasattr(p, "scored"):
                score += 1
                p.scored = True
                SND_SCORE.play()

        pipes = [p for p in pipes if not p.offscreen()]

        bird.draw(win)
        draw_ground()

        draw_center_text(str(score), 40)

        pygame.display.update()

# ---------- RUN ----------
menu_screen()
while True:
    main()
