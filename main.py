"""
===========================================
  LETTER TIME!  -  A Pygame Zero Game
  For little ones learning the keyboard
===========================================

INSTALL:
    pip install pgzero

FONT (optional but looks great):
    Download "Fredoka" from:
      https://fonts.google.com/specimen/Fredoka
    Save the .ttf as:
      fonts/fredoka.ttf
    (create a  fonts/  folder next to this script)
    Without the font it still works — just looks plainer.

RUN:
    python letter_game.py

HOW TO PLAY:
    A big letter appears on screen. Press that letter on the keyboard.
    Get it right = confetti explosion + new letter!
    Wrong key = gentle shake, try again.
"""

import pgzrun
import random
import math
import pygame
from pygame import Rect

# ── Window ─────────────────────────────────────────────────────────────────
WIDTH  = 1024
HEIGHT = 768
TITLE  = "Letter Time!"

ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
FONT     = "fredoka"   # put fredokaone.ttf in fonts/ folder, or delete this to use default

# ── Color palette: (letter_color, background_color) pairs ──────────────────
PALETTE = [
    ((220,  55,  55), (255, 245, 210)),   # red letter    / warm cream
    (( 45, 125, 240), (210, 235, 255)),   # blue letter   / sky
    ((230, 140,   0), (255, 242, 210)),   # orange letter / peach
    (( 45, 180,  85), (210, 252, 225)),   # green letter  / mint
    ((160,  55, 215), (240, 215, 255)),   # purple letter / lavender
    ((215,  50, 155), (255, 215, 240)),   # pink letter   / blush
    (( 20, 170, 180), (210, 250, 252)),   # teal letter   / ice
]

# ── Dog character position ────────────────────────────────────────────────
DOG_X = 160                # center x of the doggie
DOG_Y = HEIGHT - 155       # center y of the doggie body

# ── Game state (plain globals — simple and clear) ──────────────────────────
letter       = "A"
letter_color = PALETTE[0][0]
bg_color     = PALETTE[0][1]
score        = 0
t            = 0.0          # running time in seconds
celebrate    = 0.0          # seconds remaining in celebrate anim
wrong_timer  = 0.0          # seconds remaining in wrong-key shake
shake        = (0, 0)       # current pixel shake offset
particles    = []           # list of Particle objects
_went_fullscreen = False


# ── Particle: a confetti piece ─────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = float(x), float(y)
        angle          = random.uniform(0, math.tau)
        speed          = random.uniform(150, 580)
        self.vx        = math.cos(angle) * speed
        self.vy        = math.sin(angle) * speed - 220   # bias upward
        self.life      = 1.0
        self.decay     = random.uniform(0.5, 1.05)
        self.color     = color
        self.size      = random.randint(9, 22)

    def update(self, dt):
        self.x    += self.vx * dt
        self.y    += self.vy * dt
        self.vy   += 1100 * dt          # gravity pulls down
        self.life -= self.decay * dt

    @property
    def alive(self):
        return self.life > 0


# ── Helpers ────────────────────────────────────────────────────────────────
def pick_new_letter():
    """Choose a random letter + fresh color scheme."""
    global letter, letter_color, bg_color
    lc, bc   = random.choice(PALETTE)
    letter       = random.choice(ALPHABET)
    letter_color = lc
    bg_color     = bc


def burst_confetti():
    """Spawn a big confetti explosion at screen center."""
    cx, cy = WIDTH // 2, HEIGHT // 2 - 40
    colors = [p[0] for p in PALETTE]
    for _ in range(90):
        particles.append(Particle(cx, cy, random.choice(colors)))


def draw_dog(x, y, time):
    """Draw a cute cartoon puppy using basic shapes.

    x, y = center of the dog's body.  Everything is relative to that.
    """
    # Gentle breathing/bobbing
    breathe = math.sin(time * 2.0) * 3

    # Tail wag (more vigorous when celebrating)
    wag_speed = 12 if celebrate > 0 else 4
    wag = math.sin(time * wag_speed) * 18

    # ── Tail ──────────────────────────────────────────────────────────────
    tail_base_x = x + 52
    tail_base_y = y - 5 + breathe
    tail_tip_x  = tail_base_x + 28
    tail_tip_y  = tail_base_y - 30 + wag
    # Draw tail as a thick line (multiple circles along path)
    for i in range(8):
        frac = i / 7
        tx = tail_base_x + (tail_tip_x - tail_base_x) * frac
        ty = tail_base_y + (tail_tip_y - tail_base_y) * frac
        r  = int(8 - frac * 4)
        screen.draw.filled_circle((int(tx), int(ty)), r, (180, 130, 70))
        screen.draw.filled_circle((int(tx), int(ty)), r + 2, (90, 60, 30))
    for i in range(8):
        frac = i / 7
        tx = tail_base_x + (tail_tip_x - tail_base_x) * frac
        ty = tail_base_y + (tail_tip_y - tail_base_y) * frac
        r  = int(7 - frac * 4)
        screen.draw.filled_circle((int(tx), int(ty)), r, (180, 130, 70))

    # ── Body (big oval = wide circle) ─────────────────────────────────────
    by = y + breathe
    # Outline
    screen.draw.filled_circle((x, int(by)), 50, (90, 60, 30))
    # Fill – warm golden-brown
    screen.draw.filled_circle((x, int(by)), 47, (210, 165, 90))
    # Tummy patch (lighter)
    screen.draw.filled_circle((x - 5, int(by) + 12), 28, (240, 210, 160))

    # ── Back legs (peep out behind body) ──────────────────────────────────
    for sx in (-30, 30):
        lx = x + sx
        ly = int(by + 40)
        screen.draw.filled_circle((lx, ly), 16, (90, 60, 30))
        screen.draw.filled_circle((lx, ly), 14, (190, 145, 75))

    # ── Front legs ────────────────────────────────────────────────────────
    for sx in (-22, 22):
        lx = x + sx
        ly = int(by + 42)
        # Leg outline
        screen.draw.filled_rect(Rect((lx - 11, ly - 10), (22, 34)), (90, 60, 30))
        # Leg fill
        screen.draw.filled_rect(Rect((lx - 9, ly - 8), (18, 32)), (210, 165, 90))
        # Paw
        screen.draw.filled_circle((lx, ly + 24), 12, (90, 60, 30))
        screen.draw.filled_circle((lx, ly + 24), 10, (240, 210, 160))

    # ── Head ──────────────────────────────────────────────────────────────
    hx = x
    hy = int(by - 52)
    # Outline
    screen.draw.filled_circle((hx, hy), 40, (90, 60, 30))
    # Fill
    screen.draw.filled_circle((hx, hy), 37, (210, 165, 90))

    # ── Ears (floppy!) ────────────────────────────────────────────────────
    ear_droop = math.sin(time * 2.0 + 1) * 2
    for sx, flip in ((-1, -1), (1, 1)):
        ex = hx + sx * 34
        ey = hy - 8 + ear_droop * flip
        # Outer ear
        screen.draw.filled_circle((ex, int(ey)), 22, (90, 60, 30))
        screen.draw.filled_circle((ex, int(ey)), 19, (170, 115, 55))
        # Inner ear
        screen.draw.filled_circle((ex, int(ey) + 2), 12, (210, 150, 100))

    # Redraw head circle on top of ears so ears look behind
    screen.draw.filled_circle((hx, hy), 37, (210, 165, 90))

    # ── Muzzle (snout area) ───────────────────────────────────────────────
    screen.draw.filled_circle((hx, hy + 10), 20, (240, 210, 160))

    # ── Eyes ──────────────────────────────────────────────────────────────
    for sx in (-13, 13):
        # White
        screen.draw.filled_circle((hx + sx, hy - 5), 10, (255, 255, 255))
        # Pupil
        screen.draw.filled_circle((hx + sx + 2, hy - 5), 6, (40, 25, 15))
        # Shine
        screen.draw.filled_circle((hx + sx + 4, hy - 8), 3, (255, 255, 255))

    # ── Eyebrows (cute expressive arcs) ───────────────────────────────────
    if wrong_timer > 0:
        # Worried brows
        for sx in (-13, 13):
            bx = hx + sx
            by2 = hy - 18
            screen.draw.line((bx - 6, by2 - 2 if sx < 0 else by2 + 2),
                             (bx + 6, by2 + 2 if sx < 0 else by2 - 2), (90, 60, 30))
            screen.draw.line((bx - 6, by2 - 3 if sx < 0 else by2 + 1),
                             (bx + 6, by2 + 1 if sx < 0 else by2 - 3), (90, 60, 30))

    # ── Nose ──────────────────────────────────────────────────────────────
    screen.draw.filled_circle((hx, hy + 5), 7, (50, 30, 20))
    screen.draw.filled_circle((hx - 1, hy + 3), 3, (90, 60, 50))  # shine

    # ── Mouth ─────────────────────────────────────────────────────────────
    if celebrate > 0:
        # Big happy open mouth
        screen.draw.filled_circle((hx, hy + 16), 10, (90, 60, 30))
        screen.draw.filled_circle((hx, hy + 16), 8, (190, 80, 80))
        # Tongue!
        screen.draw.filled_circle((hx + 2, hy + 22), 6, (220, 100, 100))
    else:
        # Gentle smile (two short arcs approximated with lines)
        screen.draw.line((hx - 8, hy + 14), (hx, hy + 17), (90, 60, 30))
        screen.draw.line((hx, hy + 17), (hx + 8, hy + 14), (90, 60, 30))
        screen.draw.line((hx - 8, hy + 15), (hx, hy + 18), (90, 60, 30))
        screen.draw.line((hx, hy + 18), (hx + 8, hy + 15), (90, 60, 30))


def draw_speech_bubble(x, y, text, text_color, time):
    """Draw a rounded speech bubble with a triangular pointer toward the dog."""
    # Measure approximate text width (rough: 14px per char at fontsize 34)
    tw = max(len(text) * 16, 200)
    th = 52
    bx = x          # left edge of bubble
    by = y          # top edge of bubble
    bw = tw + 40    # bubble width
    bh = th + 20    # bubble height
    r  = 20         # corner radius

    # Clamp bubble so it doesn't go off-screen
    if bx + bw > WIDTH - 20:
        bw = WIDTH - 20 - bx

    # ── Bubble outline ────────────────────────────────────────────────────
    outline = (90, 60, 30)
    fill    = (255, 255, 255)

    # Draw rounded rect: body + corner circles
    screen.draw.filled_rect(Rect((bx + r, by), (bw - 2*r, bh)), fill)
    screen.draw.filled_rect(Rect((bx, by + r), (bw, bh - 2*r)), fill)
    for cx, cy in [(bx+r, by+r), (bx+bw-r, by+r),
                   (bx+r, by+bh-r), (bx+bw-r, by+bh-r)]:
        screen.draw.filled_circle((cx, cy), r, fill)

    # Outline edges
    screen.draw.line((bx + r, by - 1), (bx + bw - r, by - 1), outline)
    screen.draw.line((bx + r, by + bh), (bx + bw - r, by + bh), outline)
    screen.draw.line((bx - 1, by + r), (bx - 1, by + bh - r), outline)
    screen.draw.line((bx + bw, by + r), (bx + bw, by + bh - r), outline)

    # ── Pointer triangle (pointing down-left toward dog) ──────────────────
    px = bx + 40
    py = by + bh
    # White fill triangle
    for i in range(18):
        screen.draw.line((px - i//2, py + i), (px + 12 - i//3, py + i), fill)
    # Outline edges of triangle
    screen.draw.line((px - 2, py), (px - 10, py + 18), outline)
    screen.draw.line((px + 12, py), (px - 10, py + 18), outline)
    # Cover the top edge of triangle with fill so it merges with bubble
    screen.draw.line((px - 1, py), (px + 11, py), fill)

    # ── Text ──────────────────────────────────────────────────────────────
    screen.draw.text(
        text,
        center=(bx + bw // 2, by + bh // 2),
        fontsize=34,
        color=text_color,
        fontname=FONT,
    )


# ── Pygame Zero draw hook (called every frame) ─────────────────────────────
def draw():
    screen.fill(bg_color)

    # ─ Polka-dot background texture ─
    dot_color = tuple(max(0, c - 20) for c in bg_color)
    for row in range(0, HEIGHT + 60, 60):
        x_offset = 30 if (row // 60) % 2 else 0
        for col in range(x_offset, WIDTH + 60, 60):
            screen.draw.filled_circle((col, row), 4, dot_color)

    # ─ Letter position: floating bob + shake ─
    bob = math.sin(t * 2.2) * 18
    cx  = WIDTH  // 2 + shake[0]
    cy  = HEIGHT // 2 + bob + shake[1] - 40

    # ─ Celebrate: letter pulses slightly bigger ─
    pulse = 1.0 + (0.07 * math.sin(t * 22) if celebrate > 0 else 0.0)
    fs    = int(262 * pulse)           # font size

    # ─ Drop shadow ─
    screen.draw.text(
        letter,
        center=(cx + 10, cy + 10),
        fontsize=fs,
        color=(20, 10, 30),
        fontname=FONT,
    )

    # ─ Thick cartoon outline (draw letter 8× in dark color, offset) ─
    for ox, oy in [(-6,0),(6,0),(0,-6),(0,6),(-5,-5),(5,-5),(-5,5),(5,5)]:
        screen.draw.text(
            letter,
            center=(cx + ox, cy + oy),
            fontsize=fs,
            color=(20, 10, 30),
            fontname=FONT,
        )

    # ─ Main letter (bright, on top) ─
    screen.draw.text(
        letter,
        center=(cx, cy),
        fontsize=fs,
        color=letter_color,
        fontname=FONT,
    )

    # ─ Score (top-left) ─
    screen.draw.text(
        f"Score: {score}",
        topleft=(24, 20),
        fontsize=44,
        color=(70, 50, 90),
        fontname=FONT,
    )

    # ─ Dog character ─
    draw_dog(DOG_X, DOG_Y, t)

    # ─ Speech bubble with contextual message ─
    bubble_x = DOG_X + 60
    bubble_y = DOG_Y - 155
    if celebrate > 0:
        draw_speech_bubble(bubble_x, bubble_y,
                           "YAY! Great job!  Woof woof!",
                           (220, 130, 0), t)
    elif wrong_timer > 0.2:
        draw_speech_bubble(bubble_x, bubble_y,
                           f"Hmm, try finding  {letter} !",
                           (200, 55, 55), t)
    else:
        draw_speech_bubble(bubble_x, bubble_y,
                           f"Can you press  {letter}  for me?",
                           (70, 50, 90), t)

    # ─ Confetti particles ─
    for p in particles:
        if p.alive:
            radius = max(2, int(p.size * p.life))
            screen.draw.filled_circle((int(p.x), int(p.y)), radius, p.color)


# ── Pygame Zero update hook (called every frame with delta time) ───────────
def update(dt):
    global t, celebrate, wrong_timer, shake, particles, _went_fullscreen

    if not _went_fullscreen:
        _went_fullscreen = True
        pygame.display.toggle_fullscreen()

    t           += dt
    celebrate    = max(0.0, celebrate   - dt)
    wrong_timer  = max(0.0, wrong_timer - dt)

    # Recalculate shake offset while wrong timer is running
    if wrong_timer > 0:
        intensity = int(wrong_timer * 15)
        shake = (
            random.randint(-intensity, intensity),
            random.randint(-intensity, intensity),
        )
    else:
        shake = (0, 0)

    # Clean up dead particles, update live ones
    particles = [p for p in particles if p.alive]
    for p in particles:
        p.update(dt)


# ── Pygame Zero key hook ───────────────────────────────────────────────────
def on_key_down(key):
    global score, celebrate, wrong_timer

    try:
        k = key.name.upper()
    except AttributeError:
        return

    if k == letter:
        # ✅ Correct!
        score      += 1
        celebrate   = 1.8
        burst_confetti()
        pick_new_letter()

    elif len(k) == 1 and k.isalpha():
        # ❌ Wrong letter key (ignore non-alpha keys like shift, enter, etc.)
        wrong_timer = 0.6


# ── Start ──────────────────────────────────────────────────────────────────
pick_new_letter()
pgzrun.go()
