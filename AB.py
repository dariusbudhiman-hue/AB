import pygame
import random
import os
import sys

pygame.init()

# ==========================
# AUDIO
# ==========================

try:
    pygame.mixer.init()
except:
    print("Audio tidak tersedia")

# ==========================
# KONFIGURASI
# ==========================

WIDTH = 1000
HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Meteor Shooter")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 36)
big_font = pygame.font.SysFont("Arial", 80)

ASSET = "assets"

# ==========================
# LOAD GAMBAR
# ==========================

bg = pygame.image.load(
    os.path.join(ASSET, "bg_space.png")
).convert()

bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

ship = pygame.image.load(
    os.path.join(ASSET, "spaceship.png")
).convert_alpha()

ship = pygame.transform.scale(ship, (90, 60))

# Menghadap kanan
ship = pygame.transform.flip(ship, True, False)

laser_img = pygame.image.load(
    os.path.join(ASSET, "laser.png")
).convert_alpha()

laser_img = pygame.transform.scale(
    laser_img,
    (120, 30)
)

meteor1 = pygame.image.load(
    os.path.join(ASSET, "meteor1.png")
).convert_alpha()

meteor2 = pygame.image.load(
    os.path.join(ASSET, "meteor2.png")
).convert_alpha()

meteor3 = pygame.image.load(
    os.path.join(ASSET, "meteor3.png")
).convert_alpha()

meteor_images = [
    pygame.transform.scale(meteor1, (60, 60)),
    pygame.transform.scale(meteor2, (80, 80)),
    pygame.transform.scale(meteor3, (100, 100))
]

# ==========================
# LOAD SOUND
# ==========================

laser_sound = None
explosion_sound = None
gameover_sound = None

music_file = os.path.join(
    ASSET,
    "space_music.mp3"
)

if os.path.exists(music_file):

    pygame.mixer.music.load(music_file)
    pygame.mixer.music.set_volume(0.45)
    pygame.mixer.music.play(-1)

laser_file = os.path.join(
    ASSET,
    "laser.wav"
)

if os.path.exists(laser_file):

    laser_sound = pygame.mixer.Sound(
        laser_file
    )

    laser_sound.set_volume(0.12)

explosion_file = os.path.join(
    ASSET,
    "explosion.wav"
)

if os.path.exists(explosion_file):

    explosion_sound = pygame.mixer.Sound(
        explosion_file
    )

    explosion_sound.set_volume(0.20)

gameover_file = os.path.join(
    ASSET,
    "gameover.wav"
)

if os.path.exists(gameover_file):

    gameover_sound = pygame.mixer.Sound(
        gameover_file
    )

    gameover_sound.set_volume(0.30)

# ==========================
# PLAYER
# ==========================

player_x = 120
player_y = HEIGHT // 2

velocity = 0
gravity = 0.5

# ==========================
# BACKGROUND
# ==========================

bg_x1 = 0
bg_x2 = WIDTH

# ==========================
# DATA GAME
# ==========================

lasers = []
meteors = []

score = 0
game_over = False
paused = False

spawn_timer = 0
shoot_delay = 0

# ==========================
# LOOP GAME
# ==========================

running = True

while running:

    clock.tick(FPS)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            # PAUSE
            if event.key == pygame.K_p:

                paused = not paused

                if paused:
                    pygame.mixer.music.pause()
                else:
                    pygame.mixer.music.unpause()

            if not game_over and not paused:

                if event.key == pygame.K_SPACE:
                    velocity = -10

                if event.key in (
                    pygame.K_f,
                    pygame.K_LCTRL,
                    pygame.K_RCTRL
                ):

                    lasers.append([
                        player_x +
                        ship.get_width() - 5,
                        player_y + 20
                    ])

                    if laser_sound:
                        laser_sound.stop()
                        laser_sound.play()

            elif game_over:

                if event.key == pygame.K_r:

                    player_x = 120
                    player_y = HEIGHT // 2

                    velocity = 0

                    lasers.clear()
                    meteors.clear()

                    score = 0
                    game_over = False
                    paused = False

                    if os.path.exists(music_file):
                        pygame.mixer.music.play(-1)

    # ======================
    # UPDATE GAME
    # ======================

    if not game_over and not paused:

        keys = pygame.key.get_pressed()

        shoot_delay += 1

        if keys[pygame.K_f] and shoot_delay > 8:

            shoot_delay = 0

            lasers.append([
                player_x +
                ship.get_width() - 5,
                player_y + 20
            ])

            if laser_sound:
                laser_sound.stop()
                laser_sound.play()

        velocity += gravity
        player_y += velocity

        if player_y < 0:
            player_y = 0

        if player_y > HEIGHT - ship.get_height():
            player_y = HEIGHT - ship.get_height()

        spawn_timer += 1

        if spawn_timer > 45:

            spawn_timer = 0

            img = random.choice(meteor_images)

            meteors.append({

                "x": WIDTH + 50,

                "y": random.randint(
                    0,
                    HEIGHT - img.get_height()
                ),

                "img": img,

                "speed": random.randint(
                    5,
                    10
                )
            })

        # UPDATE LASER

        for laser in lasers[:]:

            laser[0] += 25

            if laser[0] > WIDTH + 150:
                lasers.remove(laser)

        # UPDATE METEOR

        for meteor in meteors[:]:

            meteor["x"] -= meteor["speed"]

            if meteor["x"] < -150:
                meteors.remove(meteor)

        # TABRAKAN LASER

        for laser in lasers[:]:

            laser_rect = pygame.Rect(
                laser[0],
                laser[1],
                120,
                30
            )

            for meteor in meteors[:]:

                meteor_rect = pygame.Rect(
                    meteor["x"],
                    meteor["y"],
                    meteor["img"].get_width(),
                    meteor["img"].get_height()
                )

                if laser_rect.colliderect(
                    meteor_rect
                ):

                    if explosion_sound:
                        explosion_sound.play()

                    if laser in lasers:
                        lasers.remove(laser)

                    if meteor in meteors:
                        meteors.remove(meteor)

                    score += 1
                    break

        # TABRAKAN PESAWAT

        player_rect = pygame.Rect(
            player_x,
            player_y,
            ship.get_width(),
            ship.get_height()
        )

        for meteor in meteors:

            meteor_rect = pygame.Rect(
                meteor["x"],
                meteor["y"],
                meteor["img"].get_width(),
                meteor["img"].get_height()
            )

            if player_rect.colliderect(
                meteor_rect
            ):

                pygame.mixer.music.fadeout(1500)

                if gameover_sound:
                    gameover_sound.play()

                game_over = True

    # ======================
    # BACKGROUND
    # ======================

    bg_x1 -= 2
    bg_x2 -= 2

    if bg_x1 <= -WIDTH:
        bg_x1 = WIDTH

    if bg_x2 <= -WIDTH:
        bg_x2 = WIDTH

    screen.blit(bg, (bg_x1, 0))
    screen.blit(bg, (bg_x2, 0))

    # PLAYER

    screen.blit(
        ship,
        (player_x, player_y)
    )

    # LASER

    for laser in lasers:

        screen.blit(
            laser_img,
            (
                laser[0],
                laser[1] - 10
            )
        )

    # METEOR

    for meteor in meteors:

        screen.blit(
            meteor["img"],
            (
                meteor["x"],
                meteor["y"]
            )
        )

    # SCORE

    score_text = font.render(
        f"Score : {score}",
        True,
        (255, 255, 255)
    )

    screen.blit(
        score_text,
        (20, 20)
    )

    # PAUSE

    if paused:

        pause_text = big_font.render(
            "PAUSED",
            True,
            (255, 255, 0)
        )

        screen.blit(
            pause_text,
            (
                WIDTH // 2 - pause_text.get_width() // 2,
                HEIGHT // 2 - 50
            )
        )

        info_text = font.render(
            "Tekan P untuk melanjutkan",
            True,
            (255, 255, 255)
        )

        screen.blit(
            info_text,
            (
                WIDTH // 2 - info_text.get_width() // 2,
                HEIGHT // 2 + 30
            )
        )

    # GAME OVER

    if game_over:

        over_text = big_font.render(
            "GAME OVER",
            True,
            (255, 50, 50)
        )

        screen.blit(
            over_text,
            (
                WIDTH // 2 - over_text.get_width() // 2,
                HEIGHT // 2 - 80
            )
        )

        restart_text = font.render(
            "Tekan R untuk restart",
            True,
            (255, 255, 255)
        )

        screen.blit(
            restart_text,
            (
                WIDTH // 2 - restart_text.get_width() // 2,
                HEIGHT // 2 + 20
            )
        )

    pygame.display.flip()

pygame.quit()
sys.exit()