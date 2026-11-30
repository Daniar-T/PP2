import pygame
import random
import sys

# ──────────────────────────────────────────────
# CONSTANTS
# ──────────────────────────────────────────────
SCREEN_W, SCREEN_H = 480, 700
FPS = 60

# Road boundaries
ROAD_LEFT = 80
ROAD_RIGHT = 400

# Colours (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_GREY = (50, 50, 50)
YELLOW = (255, 220, 0)
RED = (220, 40, 40)
BLUE = (30, 120, 255)
GREEN = (50, 200, 80)
ORANGE = (255, 160, 0)
SILVER = (192, 192, 192)

# Enemy speed-up settings
COINS_PER_SPEEDUP = 5
SPEEDUP_AMOUNT = 0.5

# Each coin's weight controls how likely it is to appear:
# a higher weight means the coin is more likely to appear.
COIN_TYPES = [
    {"label": "BRONZE", "value": 1, "colour": (180, 100, 30), "weight": 60},
    {"label": "SILVER", "value": 2, "colour": SILVER, "weight": 30},
    {"label": "GOLD", "value": 3, "colour": YELLOW, "weight": 10},
]


def weighted_choice(items):
    """Choose an item at random using its weight."""
    total = sum(item["weight"] for item in items)
    roll = random.randint(1, total)
    running_total = 0

    for item in items:
        running_total += item["weight"]
        if roll <= running_total:
            return item

    return items[-1]


class PlayerCar:
    """The car controlled by the player."""

    WIDTH = 40
    HEIGHT = 70

    def __init__(self):
        # Start centered on the road.
        start_x = (ROAD_LEFT + ROAD_RIGHT) // 2 - self.WIDTH // 2
        start_y = SCREEN_H - self.HEIGHT - 20

        self.rect = pygame.Rect(start_x, start_y, self.WIDTH, self.HEIGHT)
        self.x_position = float(start_x)
        self.colour = BLUE
        self.speed = 5.0

    def update(self, keys):
        """Move left and right using arrow keys or WASD."""
        direction = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction += 1

        # Store the position as a float so fractional speed increases work.
        self.x_position += direction * self.speed

        # Keep the player car within the road boundaries.
        self.x_position = max(
            ROAD_LEFT,
            min(self.x_position, ROAD_RIGHT - self.WIDTH),
        )

        # Pygame rectangles use integer coordinates.
        self.rect.x = int(self.x_position)

    def draw(self, surface):
        """Draw the player car, windshield, and wheels."""
        pygame.draw.rect(surface, self.colour, self.rect, border_radius=6)

        windshield = pygame.Rect(
            self.rect.x + 5,
            self.rect.y + 8,
            self.WIDTH - 10,
            18,
        )
        pygame.draw.rect(surface, (180, 220, 255), windshield, border_radius=3)

        wheel_positions = [
            (self.rect.x - 5, self.rect.y + 8),
            (self.rect.right - 5, self.rect.y + 8),
            (self.rect.x - 5, self.rect.bottom - 22),
            (self.rect.right - 5, self.rect.bottom - 22),
        ]

        for wheel_x, wheel_y in wheel_positions:
            pygame.draw.rect(
                surface,
                BLACK,
                (wheel_x, wheel_y, 10, 14),
                border_radius=3,
            )


class EnemyCar:
    """An enemy car that travels down the screen."""

    WIDTH = 40
    HEIGHT = 70

    def __init__(self, base_speed):
        # Pick a random horizontal position within the road.
        start_x = random.randint(ROAD_LEFT, ROAD_RIGHT - self.WIDTH)
        self.y_position = float(-self.HEIGHT)

        self.rect = pygame.Rect(
            start_x,
            int(self.y_position),
            self.WIDTH,
            self.HEIGHT,
        )

        self.colour = random.choice([RED, GREEN, ORANGE, (150, 50, 200)])
        self.speed = base_speed + random.uniform(-0.3, 0.3)

    def update(self):
        """Move the enemy down while retaining its fractional position."""
        self.y_position += self.speed
        self.rect.y = int(self.y_position)

    def is_off_screen(self):
        """Return True when the enemy has passed the bottom of the screen."""
        return self.y_position > SCREEN_H

    def draw(self, surface):
        """Draw the enemy car, windshield, and wheels."""
        pygame.draw.rect(surface, self.colour, self.rect, border_radius=6)

        windshield = pygame.Rect(
            self.rect.x + 5,
            self.rect.y + 8,
            self.WIDTH - 10,
            18,
        )
        pygame.draw.rect(surface, (255, 230, 180), windshield, border_radius=3)

        wheel_positions = [
            (self.rect.x - 5, self.rect.y + 8),
            (self.rect.right - 5, self.rect.y + 8),
            (self.rect.x - 5, self.rect.bottom - 22),
            (self.rect.right - 5, self.rect.bottom - 22),
        ]

        for wheel_x, wheel_y in wheel_positions:
            pygame.draw.rect(
                surface,
                BLACK,
                (wheel_x, wheel_y, 10, 14),
                border_radius=3,
            )


class Coin:
    """A collectible coin with a weighted random type."""

    RADIUS = 12

    def __init__(self, speed):
        # Choose a coin type using the weights in COIN_TYPES.
        self.coin_type = weighted_choice(COIN_TYPES)
        self.colour = self.coin_type["colour"]
        self.value = self.coin_type["value"]
        self.label = self.coin_type["label"]
        self.speed = speed

        # Choose a random horizontal position inside the road.
        x_position = random.randint(
            ROAD_LEFT + self.RADIUS,
            ROAD_RIGHT - self.RADIUS,
        )
        self.y_position = float(-self.RADIUS * 2)

        self.rect = pygame.Rect(
            x_position,
            int(self.y_position),
            self.RADIUS * 2,
            self.RADIUS * 2,
        )

    def update(self):
        """Move the coin down while retaining its fractional position."""
        self.y_position += self.speed
        self.rect.y = int(self.y_position)

    def is_off_screen(self):
        """Return True when the coin has passed the bottom of the screen."""
        return self.rect.top > SCREEN_H

    def draw(self, surface, font):
        """Draw the coin and its value."""
        center = self.rect.center

        pygame.draw.circle(surface, self.colour, center, self.RADIUS)
        pygame.draw.circle(surface, BLACK, center, self.RADIUS, 2)

        value_text = font.render(str(self.value), True, BLACK)
        surface.blit(value_text, value_text.get_rect(center=center))


class Road:
    """Scrolling road background."""

    STRIPE_W = 8
    STRIPE_H = 40
    GAP = 30

    def __init__(self):
        self.offset = 0.0
        self.speed = 4.0

    def update(self):
        """Scroll the road markings downward."""
        self.offset = (
            self.offset + self.speed
        ) % (self.STRIPE_H + self.GAP)

    def draw(self, surface):
        """Draw the road, edge lines, and scrolling center dashes."""
        pygame.draw.rect(
            surface,
            DARK_GREY,
            (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, SCREEN_H),
        )

        pygame.draw.line(
            surface,
            YELLOW,
            (ROAD_LEFT, 0),
            (ROAD_LEFT, SCREEN_H),
            4,
        )
        pygame.draw.line(
            surface,
            YELLOW,
            (ROAD_RIGHT, 0),
            (ROAD_RIGHT, SCREEN_H),
            4,
        )

        center_x = (ROAD_LEFT + ROAD_RIGHT) // 2
        y = -self.STRIPE_H + self.offset

        while y < SCREEN_H:
            # Convert the scrolling position to an integer for Pygame drawing.
            pygame.draw.rect(
                surface,
                WHITE,
                (
                    center_x - self.STRIPE_W // 2,
                    int(y),
                    self.STRIPE_W,
                    self.STRIPE_H,
                ),
            )
            y += self.STRIPE_H + self.GAP


class RacerGame:
    """Main game controller."""

    ENEMY_BASE_SPEED = 3.0
    SPAWN_ENEMY_EVERY = 90
    SPAWN_COIN_EVERY = 60

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Racer – Practice 11")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("arial", 22, bold=True)
        self.small_font = pygame.font.SysFont("arial", 14, bold=True)
        self.big_font = pygame.font.SysFont("arial", 48, bold=True)

        self.reset()

    def reset(self):
        """Set or reset the game variables."""
        self.player = PlayerCar()
        self.road = Road()
        self.enemies = []
        self.coins = []

        self.score = 0
        self.coins_total = 0
        self.enemy_speed = self.ENEMY_BASE_SPEED
        self.frame = 0

        self.running = True
        self.game_over = False
        self.next_speedup = COINS_PER_SPEEDUP

    def run(self):
        """Run the main game loop."""
        while self.running:
            self.clock.tick(FPS)
            self._handle_events()

            if not self.game_over:
                self._update()

            self._draw()

        pygame.quit()
        sys.exit()

    def _handle_events(self):
        """Handle window close and keyboard events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.reset()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False

    def _update(self):
        """Update game objects, spawn new objects, and check collisions."""
        self.frame += 1
        keys = pygame.key.get_pressed()

        self.road.update()
        self.player.update(keys)

        # Spawn enemies at regular frame intervals.
        if self.frame % self.SPAWN_ENEMY_EVERY == 0:
            self.enemies.append(EnemyCar(self.enemy_speed))

        # Spawn coins at regular frame intervals.
        if self.frame % self.SPAWN_COIN_EVERY == 0:
            self.coins.append(Coin(self.enemy_speed))

        # Move enemies and check for collisions with the player.
        for enemy in self.enemies[:]:
            enemy.update()

            if enemy.is_off_screen():
                self.enemies.remove(enemy)
            elif self.player.rect.colliderect(enemy.rect):
                self.game_over = True

        # Move coins and check whether the player collects them.
        for coin in self.coins[:]:
            coin.update()

            if coin.is_off_screen():
                self.coins.remove(coin)
            elif self.player.rect.colliderect(coin.rect):
                self.score += coin.value
                self.coins_total += 1
                self.coins.remove(coin)

                # Increase enemy and road speed every N coins collected.
                if self.coins_total >= self.next_speedup:
                    self.enemy_speed += SPEEDUP_AMOUNT
                    self.road.speed += SPEEDUP_AMOUNT
                    self.player.speed += 0.3
                    self.next_speedup += COINS_PER_SPEEDUP

    def _draw(self):
        """Draw the background, game objects, HUD, and game-over panel."""
        self.screen.fill(GREEN)
        self.road.draw(self.screen)

        for coin in self.coins:
            coin.draw(self.screen, self.small_font)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        self.player.draw(self.screen)
        self._draw_hud()

        if self.game_over:
            self._draw_game_over()

        pygame.display.flip()

    def _draw_hud(self):
        """Draw the score, coin count, and current speeds."""
        hud = pygame.Surface((260, 100), pygame.SRCALPHA)
        hud.fill((0, 0, 0, 140))
        self.screen.blit(hud, (5, 5))

        coins_text = self.font.render(
            f"Coins: {self.coins_total}  Next: {self.next_speedup}",
            True,
            SILVER,
        )
        score_text = self.font.render(f"Score: {self.score}", True, YELLOW)
        enemy_text = self.font.render(
            f"Enemy: {self.enemy_speed:.1f} px/frame",
            True,
            (255, 100, 100),
        )
        player_text = self.font.render(
            f"You: {self.player.speed:.1f} px/frame",
            True,
            (100, 200, 255),
        )

        self.screen.blit(coins_text, (10, 8))
        self.screen.blit(score_text, (10, 30))
        self.screen.blit(enemy_text, (10, 52))
        self.screen.blit(player_text, (10, 74))

        # Show the available coin types in the bottom-right corner.
        legend_x = SCREEN_W - 150
        legend_y = SCREEN_H - 80

        for coin_type in COIN_TYPES:
            pygame.draw.circle(
                self.screen,
                coin_type["colour"],
                (legend_x + 10, legend_y + 8),
                8,
            )
            pygame.draw.circle(
                self.screen,
                BLACK,
                (legend_x + 10, legend_y + 8),
                8,
                1,
            )

            label = self.small_font.render(
                f"{coin_type['label']} +{coin_type['value']}",
                True,
                coin_type["colour"],
            )
            self.screen.blit(label, (legend_x + 24, legend_y))
            legend_y += 24

    def _draw_game_over(self):
        """Draw the game-over overlay and restart instructions."""
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        game_over_text = self.big_font.render("GAME OVER", True, RED)
        score_text = self.font.render(
            f"Final Score: {self.score}",
            True,
            YELLOW,
        )
        restart_text = self.font.render(
            "Press R to Restart  |  ESC to Quit",
            True,
            WHITE,
        )

        self.screen.blit(
            game_over_text,
            game_over_text.get_rect(
                center=(SCREEN_W // 2, SCREEN_H // 2 - 50)
            ),
        )
        self.screen.blit(
            score_text,
            score_text.get_rect(
                center=(SCREEN_W // 2, SCREEN_H // 2 + 10)
            ),
        )
        self.screen.blit(
            restart_text,
            restart_text.get_rect(
                center=(SCREEN_W // 2, SCREEN_H // 2 + 50)
            ),
        )


# Start the game when this file is run.
if __name__ == "__main__":
    game = RacerGame()
    game.run()
