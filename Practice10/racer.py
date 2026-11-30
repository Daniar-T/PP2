"""
Practice 10 – Game 1: Racer
A top-down car racing game with scrolling road, enemy cars,
randomly appearing coins, and a HUD showing score and coin count.
"""

import pygame                                  # library for graphics, sound, and input
import random                                  # random numbers (lanes, intervals, colors)
import sys                                     # for cleanly exiting the program

pygame.init()                                  # initialize all Pygame modules

# ── Constants ────────────────────────────────────────────────────────────────
SCREEN_W, SCREEN_H = 400, 600                  # window size in pixels
FPS = 60                                       # frames per second

# Road boundaries (the playable lane strip)
ROAD_LEFT  = 60                                # road's left boundary on the X-axis
ROAD_RIGHT = 340                               # road's right boundary on the X-axis
LANE_W     = (ROAD_RIGHT - ROAD_LEFT) // 3     # width of one of the 3 lanes

# Colour palette
WHITE  = (255, 255, 255)                       # colors in RGB format
BLACK  = (0,   0,   0  )
GRAY   = (90,  90,  90 )                       # asphalt color
DKGRAY = (50,  50,  50 )
YELLOW = (255, 215, 0  )                       # coin and coin-counter color
GOLD   = (200, 160, 0  )                       # coin outline color
RED    = (210, 30,  30 )                       # GAME OVER text color
BLUE   = (30,  90,  210)                       # player's car color
LT_BLU = (160, 210, 255)                       # window color
GRASS  = (45,  120, 45 )                       # grass on the sides
GREEN  = (0,   180, 0  )

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))   # create the game window
pygame.display.set_caption("Racer")                      # window title
clock  = pygame.time.Clock()                             # timer for limiting FPS
font   = pygame.font.SysFont("Arial", 22, bold=True)     # main HUD font
big    = pygame.font.SysFont("Arial", 48, bold=True)     # large GAME OVER font
small  = pygame.font.SysFont("Arial", 14, bold=True)     # small font (coin's $ sign)


# ── Helper: lane X positions ──────────────────────────────────────────────────
def random_lane_x(obj_width: int) -> int:
    """Return the left-edge X of a randomly chosen lane."""
    lane = random.randint(0, 2)                          # random lane: 0, 1, or 2
    # X-coordinate of the object's left edge when centered in the lane
    return ROAD_LEFT + lane * LANE_W + (LANE_W - obj_width) // 2


# ── Road (scrolling lane markings) ───────────────────────────────────────────
class Road:
    LINE_H   = 55                                        # length of one road marking
    LINE_GAP = 35                                        # gap between markings
    SEGMENT  = LINE_H + LINE_GAP                         # full marking repeat period

    def __init__(self):
        self.offset = 0                                  # current scroll position
        self.speed  = 5                                  # scroll speed in pixels per frame

    def update(self):
        # Move the markings and wrap the offset around at the end of the period
        self.offset = (self.offset + self.speed) % self.SEGMENT

    def draw(self, surface):
        surface.fill(GRASS)                              # grass across the whole background
        # Asphalt within the road boundaries
        pygame.draw.rect(surface, GRAY, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, SCREEN_H))
        # Solid white road edges
        pygame.draw.rect(surface, WHITE, (ROAD_LEFT - 4, 0, 4, SCREEN_H))
        pygame.draw.rect(surface, WHITE, (ROAD_RIGHT,    0, 4, SCREEN_H))
        # Dashed lane dividers (two dividers for three lanes)
        for lane in range(1, 3):
            x = ROAD_LEFT + LANE_W * lane - 2            # divider's X-coordinate
            y = self.offset - self.SEGMENT               # start one period above the screen
            while y < SCREEN_H:                          # draw markings down to the bottom edge
                pygame.draw.rect(surface, WHITE, (x, y, 4, self.LINE_H))
                y += self.SEGMENT                        # move to the next marking


# ── Player Car ────────────────────────────────────────────────────────────────
class PlayerCar:
    W, H = 38, 68                                        # player's car dimensions

    def __init__(self):
        self.x    = SCREEN_W // 2 - self.W // 2          # starting X-position, centered
        self.y    = SCREEN_H - 110                       # starting position near the bottom
        self.spd  = 5                                    # movement speed in pixels per frame

    # Draw a simple top-down car silhouette
    def draw(self, surface):
        x, y, w, h = self.x, self.y, self.W, self.H
        pygame.draw.rect(surface, BLUE,   (x,      y,      w,    h   ), border_radius=6)  # body
        pygame.draw.rect(surface, LT_BLU, (x + 5,  y + 8,  w-10, 18  ))                   # windshield
        pygame.draw.rect(surface, LT_BLU, (x + 5,  y + h-22, w-10, 12))                   # rear window
        for wx, wy in [(x-6, y+6), (x+w-2, y+6), (x-6, y+h-22), (x+w-2, y+h-22)]:
            pygame.draw.rect(surface, BLACK, (wx, wy, 8, 14), border_radius=2)            # four wheels

    def move(self, keys):
        # Move with the arrow keys, constrained by the road and screen boundaries
        if keys[pygame.K_LEFT]  and self.x > ROAD_LEFT:               self.x -= self.spd
        if keys[pygame.K_RIGHT] and self.x + self.W < ROAD_RIGHT:     self.x += self.spd
        if keys[pygame.K_UP]    and self.y > 0:                        self.y -= self.spd
        if keys[pygame.K_DOWN]  and self.y + self.H < SCREEN_H:       self.y += self.spd

    def rect(self):
        # Collision rectangle, slightly smaller than the car itself
        return pygame.Rect(self.x + 4, self.y + 4, self.W - 8, self.H - 8)


# ── Enemy Car ─────────────────────────────────────────────────────────────────
class EnemyCar:
    W, H = 38, 68                                        # enemy car dimensions

    def __init__(self, speed):
        self.x   = random_lane_x(self.W)                 # random lane
        self.y   = -self.H - random.randint(0, 60)       # appears above the screen
        self.spd = speed                                 # downward speed
        self.col = random.choice([(200, 40, 40), (180, 90, 0), (140, 0, 140)])  # random color

    def draw(self, surface):
        x, y, w, h = self.x, self.y, self.W, self.H
        pygame.draw.rect(surface, self.col, (x, y, w, h), border_radius=6)     # body
        pygame.draw.rect(surface, LT_BLU,   (x+5, y+h-22, w-10, 12))           # window facing the player
        for wx, wy in [(x-6, y+6), (x+w-2, y+6), (x-6, y+h-22), (x+w-2, y+h-22)]:
            pygame.draw.rect(surface, BLACK, (wx, wy, 8, 14), border_radius=2)  # four wheels

    def update(self):
        self.y += self.spd                               # move down every frame

    def off_screen(self):
        return self.y > SCREEN_H                         # True if the car has moved past the bottom edge

    def rect(self):
        return pygame.Rect(self.x + 4, self.y + 4, self.W - 8, self.H - 8)   # collision area


# ── Coin ──────────────────────────────────────────────────────────────────────
class Coin:
    R = 11                                               # coin radius

    def __init__(self, speed):
        # Random X-coordinate within the road, with a margin from the edges
        self.x   = random.randint(ROAD_LEFT + self.R + 2, ROAD_RIGHT - self.R - 2)
        self.y   = -self.R                               # appears above the screen
        self.spd = speed                                 # falling speed

    def draw(self, surface):
        pygame.draw.circle(surface, YELLOW, (self.x, self.y), self.R)        # coin fill
        pygame.draw.circle(surface, GOLD,   (self.x, self.y), self.R, 2)     # coin outline
        lbl = small.render("$", True, GOLD)                                  # dollar sign
        surface.blit(lbl, (self.x - lbl.get_width()//2, self.y - lbl.get_height()//2))  # center the sign

    def update(self):
        self.y += self.spd                               # fall downward

    def off_screen(self):
        return self.y - self.R > SCREEN_H                # True if the coin has fully moved off-screen

    def rect(self):
        # Square collision area around the coin
        return pygame.Rect(self.x - self.R, self.y - self.R, self.R*2, self.R*2)


# ── Overlay helpers ───────────────────────────────────────────────────────────
def draw_hud(surface, score: int, coins: int):
    """Draw score (top-left) and coin count (top-right)."""
    s = font.render(f"Score: {score}", True, WHITE)     # score text
    c = font.render(f"Coins: {coins}", True, YELLOW)    # coin-count text
    surface.blit(s, (10, 8))                            # score in the top-left corner
    surface.blit(c, (SCREEN_W - c.get_width() - 10, 8)) # coins in the top-right corner


def draw_game_over(surface, score: int, coins: int):
    """Semi-transparent game-over panel."""
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)  # layer with transparency support
    overlay.fill((0, 0, 0, 160))                        # semi-transparent black layer
    surface.blit(overlay, (0, 0))                       # place the dark overlay on the screen

    lines = [                                           # panel lines: (font, text, color)
        (big,  "GAME OVER",                    RED   ),
        (font, f"Score : {score}",              WHITE ),
        (font, f"Coins : {coins}",              YELLOW),
        (font, "R – restart   Q – quit",        WHITE ),
    ]
    y = 190                                             # starting vertical position of the first line
    for f_, text, col in lines:
        surf = f_.render(text, True, col)               # render the text
        surface.blit(surf, (SCREEN_W//2 - surf.get_width()//2, y))  # center it horizontally
        y += surf.get_height() + 14                     # spacing before the next line


# ── Main game loop ────────────────────────────────────────────────────────────
def main():
    road   = Road()                                     # create the road
    player = PlayerCar()                                # create the player's car

    enemies: list[EnemyCar] = []                        # list of enemy cars
    coins:   list[Coin]     = []                        # list of coins on the road

    score       = 0                                     # score (points for passing cars)
    coin_count  = 0                                     # number of coins collected
    base_speed  = 4                                     # starting speed of enemies and coins
    game_over   = False                                 # game-over flag

    # Spawn timers (in frames)
    enemy_timer    = 0                                  # enemy spawn frame counter
    enemy_interval = 80                                 # interval between enemy spawns, in frames
    coin_timer     = 0                                  # coin spawn frame counter
    coin_interval  = random.randint(100, 180)           # first random interval for a coin

    while True:                                         # main game loop
        clock.tick(FPS)                                 # limit the frame rate

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():                # handle events (key presses, window close)
            if event.type == pygame.QUIT:               # close the window using the close button
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_r: main(); return   # R – restart the game
                if event.key == pygame.K_q: pygame.quit(); sys.exit()  # Q – quit

        # ── Update (only when alive) ──────────────────────────────────────────
        if not game_over:                               # update the game only while the player is alive
            keys = pygame.key.get_pressed()             # current key states
            player.move(keys)                           # move the player
            road.update()                               # scroll the road

            # Difficulty scales with score (faster every 5 points)
            speed = base_speed + score // 5             # speed increases every 5 points
            road.speed = 5 + score // 8                 # road speeds up every 8 points

            # Spawn enemies on a timer
            enemy_timer += 1                            # increment the enemy timer
            if enemy_timer >= enemy_interval:           # time to create a new enemy
                enemies.append(EnemyCar(speed))         # add an enemy to the list
                enemy_timer    = 0                      # reset the timer
                enemy_interval = random.randint(55, 110)  # choose a new random interval

            # Spawn coins randomly (independent timer)
            coin_timer += 1                             # increment the coin timer
            if coin_timer >= coin_interval:             # time to create a coin
                coins.append(Coin(speed))               # add a coin to the list
                coin_timer    = 0                       # reset the timer
                coin_interval = random.randint(90, 200) # choose a new random interval

            # Move enemies; check collisions
            for en in enemies[:]:                       # use a copy of the list so items can be safely removed
                en.update()                             # move the enemy
                if en.off_screen():                     # enemy has moved off-screen
                    enemies.remove(en)                  # remove it
                    score += 1                          # +1 point for passing an enemy
                elif en.rect().colliderect(player.rect()):  # collision with the player
                    game_over = True                    # end the game

            # Move coins; check collection
            for co in coins[:]:                         # use a copy of the list so items can be safely removed
                co.update()                             # move the coin
                if co.off_screen():                     # coin has moved off-screen without being collected
                    coins.remove(co)                    # remove it
                elif co.rect().colliderect(player.rect()):  # player collected the coin
                    coins.remove(co)                    # remove the coin
                    coin_count += 1                     # add 1 to the coin counter

        # ── Draw ──────────────────────────────────────────────────────────────
        road.draw(screen)                               # draw the road and background

        for en in enemies:  en.draw(screen)             # draw enemy cars
        for co in coins:    co.draw(screen)             # draw coins
        player.draw(screen)                             # draw the player's car on top of the others

        draw_hud(screen, score, coin_count)             # draw the score and coin count

        if game_over:                                   # show the panel when the game is over
            draw_game_over(screen, score, coin_count)

        pygame.display.flip()                           # display the completed frame


if __name__ == "__main__":                              # run only when the file is executed directly
    main()
