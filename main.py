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

    # ─ Instruction prompt (bottom) ─
    screen.draw.text(
        f"Press the letter  {letter}  on your keyboard!",
        center=(WIDTH // 2, HEIGHT - 68),
        fontsize=36,
        color=(70, 50, 90),
        fontname=FONT,
    )

    # ─ Celebrate banner ─
    if celebrate > 0:
        screen.draw.text(
            "Amazing! Well done!",
            center=(WIDTH // 2, 96),
            fontsize=62,
            color=(255, 165, 0),
            fontname=FONT,
        )

    # ─ Wrong-key hint (shows briefly) ─
    elif wrong_timer > 0.2:
        screen.draw.text(
            f"Oops!  Find the  {letter}  key!",
            center=(WIDTH // 2, 96),
            fontsize=48,
            color=(210, 55, 55),
            fontname=FONT,
        )

    # ─ Confetti particles ─
    for p in particles:
        if p.alive:
            radius = max(2, int(p.size * p.life))
            screen.draw.filled_circle((int(p.x), int(p.y)), radius, p.color)


# ── Pygame Zero update hook (called every frame with delta time) ───────────
def update(dt):
    global t, celebrate, wrong_timer, shake, particles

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
