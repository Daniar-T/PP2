import random
import pygame

# The x-coordinates for the three lanes cars can be in.
LANES = [200, 300, 400]
SPEED_BASE = 5

ROAD_LEFT = 150
ROAD_RIGHT = 450
SCREEN_HEIGHT = 600

CAR_COLORS = {
    "red": (220, 40, 40),
    "blue": (30, 120, 255),
    "green": (50, 200, 80),
    "yellow": (255, 220, 0),
    "orange": (255, 160, 0),
    "purple": (150, 50, 200),
    "white": (235, 235, 235),
    "black": (35, 35, 35),
}


def draw_car(surface, rect, body_color, windshield_color):
    """Draw a simple car using rectangles."""
    # Wheels
    wheel_width, wheel_height = 8, 16
    wheel_positions = [
        (rect.left - 4, rect.top + 10),
        (rect.right - 4, rect.top + 10),
        (rect.left - 4, rect.bottom - 26),
        (rect.right - 4, rect.bottom - 26),
    ]
    for x, y in wheel_positions:
        pygame.draw.rect(
            surface, (15, 15, 15),
            (x, y, wheel_width, wheel_height),
            border_radius=3,
        )

    # Car body
    pygame.draw.rect(surface, body_color, rect, border_radius=7)

    # Windshield and rear window
    windshield = pygame.Rect(rect.x + 6, rect.y + 10, rect.width - 12, 17)
    rear_window = pygame.Rect(rect.x + 7, rect.y + 43, rect.width - 14, 12)
    pygame.draw.rect(surface, windshield_color, windshield, border_radius=4)
    pygame.draw.rect(surface, (35, 45, 55), rear_window, border_radius=3)

    # Headlights
    pygame.draw.rect(surface, (255, 245, 170), (rect.x + 5, rect.y + 2, 8, 4))
    pygame.draw.rect(surface, (255, 245, 170), (rect.right - 13, rect.y + 2, 8, 4))


class Player(pygame.sprite.Sprite):
    def __init__(self, color_name):
        super().__init__()

        self.image = pygame.Surface((40, 70), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(300, 500))

        self.color = CAR_COLORS.get(str(color_name).lower(), (30, 120, 255))
        self.speed = 6
        self.shield_active = False
        self.nitro_active = False
        self.powerup_timer = 0
        self.crashes_allowed = 0

        self._draw()

    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        draw_car(self.image, self.image.get_rect(), self.color, (180, 220, 255))

    def update(self):
        keys = pygame.key.get_pressed()
        current_speed = self.speed * 1.5 if self.nitro_active else self.speed

        if keys[pygame.K_LEFT] and self.rect.left > ROAD_LEFT:
            self.rect.x -= current_speed
        if keys[pygame.K_RIGHT] and self.rect.right < ROAD_RIGHT:
            self.rect.x += current_speed

        # Keep the car within the road.
        self.rect.left = max(self.rect.left, ROAD_LEFT)
        self.rect.right = min(self.rect.right, ROAD_RIGHT)

        # Check whether power-ups have expired.
        if (
            (self.nitro_active or self.shield_active)
            and pygame.time.get_ticks() > self.powerup_timer
        ):
            self.nitro_active = False
            self.shield_active = False


class Enemy(pygame.sprite.Sprite):
    def __init__(self, difficulty):
        super().__init__()

        self.image = pygame.Surface((40, 70), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(random.choice(LANES), -100))
        self.speed = SPEED_BASE + (2 if difficulty == "hard" else 0)

        color = random.choice([
            (220, 40, 40),
            (50, 200, 80),
            (255, 160, 0),
            (150, 50, 200),
        ])
        draw_car(self.image, self.image.get_rect(), color, (255, 230, 180))

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Obstacle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(random.choice(LANES), -50))

        pygame.draw.rect(self.image, (145, 85, 35), self.image.get_rect(), border_radius=5)
        pygame.draw.rect(self.image, (230, 190, 120), self.image.get_rect(), 3, border_radius=5)
        pygame.draw.line(self.image, (230, 190, 120), (7, 20), (33, 20), 3)

    def update(self):
        self.rect.y += SPEED_BASE
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class PowerUp(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.type = random.choice(["Nitro", "Shield", "Repair"])
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(random.choice(LANES), -50))

        colors = {
            "Nitro": (30, 210, 240),
            "Shield": (255, 210, 30),
            "Repair": (60, 220, 90),
        }
        symbols = {
            "Nitro": "N",
            "Shield": "S",
            "Repair": "R",
        }

        pygame.draw.circle(self.image, colors[self.type], (15, 15), 14)
        pygame.draw.circle(self.image, (255, 255, 255), (15, 15), 14, 2)

        font = pygame.font.Font(None, 22)
        label = font.render(symbols[self.type], True, (25, 25, 25))
        self.image.blit(label, label.get_rect(center=(15, 15)))

    def update(self):
        self.rect.y += SPEED_BASE
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
