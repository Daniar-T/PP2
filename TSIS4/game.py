import random
import pygame

CELL = 20
COLS = 30
ROWS = 25
HUD_H = 50

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BG = (30, 30, 30)
GRID_LINE = (45, 45, 45)
RED = (220, 50, 50)
DARK_RED = (120, 0, 0)
YELLOW = (255, 220, 0)
BLUE = (60, 150, 255)
CYAN = (50, 220, 220)
GREY = (110, 110, 110)

FOOD_TYPES = [
    {"label": "Apple", "value": 1, "colour": RED, "weight": 50, "lifetime": None},
    {"label": "Orange", "value": 2, "colour": (255, 140, 0), "weight": 30, "lifetime": 5000},
    {"label": "Grape", "value": 3, "colour": (180, 60, 200), "weight": 15, "lifetime": 3000},
    {"label": "Star", "value": 5, "colour": YELLOW, "weight": 5, "lifetime": 2000},
]

MAX_FOOD = 7
FOOD_SPAWN_MS = 2500
POWERUP_SPAWN_MS = 9000
POWERUP_LIFETIME_MS = 8000
POWERUP_DURATION_MS = 5000
LEVEL_EVERY = 5


def weighted_choice(items):
    return random.choices(items, weights=[item["weight"] for item in items], k=1)[0]


def random_free_cell(occupied):
    """Pick an unoccupied cell, or return None if the board is full."""
    free = [
        (x, y)
        for x in range(COLS)
        for y in range(ROWS)
        if (x, y) not in occupied
    ]
    return random.choice(free) if free else None


class Food:
    def __init__(self, pos, food_type):
        self.pos = pos
        self.label = food_type["label"]
        self.value = food_type["value"]
        self.colour = food_type["colour"]
        self.lifetime = food_type["lifetime"]
        self.created_at = pygame.time.get_ticks()

    def expired(self, now):
        return self.lifetime is not None and now - self.created_at >= self.lifetime

    def draw(self, screen, font):
        x, y = self.pos
        center = (x * CELL + CELL // 2, HUD_H + y * CELL + CELL // 2)
        pygame.draw.circle(screen, self.colour, center, CELL // 2 - 2)
        text = font.render(str(self.value), True, BLACK if self.colour == YELLOW else WHITE)
        screen.blit(text, text.get_rect(center=center))


class Snake:
    def __init__(self):
        x, y = COLS // 2, ROWS // 2
        self.body = [(x, y), (x - 1, y), (x - 2, y)]
        self.direction = RIGHT
        self.grow_next = False

    def turn(self, direction):
        if direction != (-self.direction[0], -self.direction[1]):
            self.direction = direction

    def move(self):
        x, y = self.body[0]
        new_head = (x + self.direction[0], y + self.direction[1])
        self.body.insert(0, new_head)
        if self.grow_next:
            self.grow_next = False
        else:
            self.body.pop()

    def head(self):
        return self.body[0]


def run_game(screen, settings, personal_best):
    """Run one game. Return (score, level); return (None, None) if window closes."""
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 20, bold=True)
    small_font = pygame.font.SysFont("arial", 14)

    snake = Snake()
    score = 0
    level = 1
    eaten = 0
    obstacles = set()
    foods = []
    powerup = None
    shield = False

    active_effect = None
    effect_end = 0
    started_at = pygame.time.get_ticks()
    last_food_spawn = started_at
    last_powerup_spawn = started_at

    snake_color = tuple(settings.get("snake_color", [0, 255, 0]))
    grid_on = settings.get("grid_overlay", True)
    sound_on = settings.get("sound", True)
    eat_sound = None
    game_over_sound = None

    if sound_on:
        try:
            pygame.mixer.init()
            eat_sound = pygame.mixer.Sound("assets/eat.mp3")
            game_over_sound = pygame.mixer.Sound("assets/game_over.mp3")
        except pygame.error as error:
            print(f"Sound disabled: {error}")

    def occupied_cells():
        occupied = set(snake.body) | obstacles | {food.pos for food in foods}
        if powerup:
            occupied.add(powerup["pos"])
        return occupied

    def make_obstacles():
        """Place level obstacles away from the snake and its nearby escape cells."""
        safe = set(snake.body)
        hx, hy = snake.head()
        # Keep the head's immediate neighborhood clear to avoid trapping it.
        safe.update({
            (hx + 1, hy), (hx - 1, hy), (hx, hy + 1), (hx, hy - 1),
            (hx + 2, hy), (hx - 2, hy), (hx, hy + 2), (hx, hy - 2),
        })
        candidates = [
            (x, y) for x in range(COLS) for y in range(ROWS)
            if (x, y) not in safe
        ]
        random.shuffle(candidates)
        return set(candidates[:min(8 + level, 30)])



    running = True
    can_turn = True
    while running:
        now = pygame.time.get_ticks()
        clock.tick(max(5, min(25, 8 + level * 2 + (
            3 if active_effect == "speed" and now < effect_end else 0
        ) - (
            3 if active_effect == "slow" and now < effect_end else 0
        ))))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None, None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None, None

                if can_turn:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        snake.turn(UP)
                        can_turn = False
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        snake.turn(DOWN)
                        can_turn = False
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        snake.turn(LEFT)
                        can_turn = False
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        snake.turn(RIGHT)
                        can_turn = False

        if active_effect in ("speed", "slow") and now >= effect_end:
            active_effect = None

        snake.move()
        can_turn = True
        head = snake.head()

        hit_wall = not (0 <= head[0] < COLS and 0 <= head[1] < ROWS)
        hit_self = head in snake.body[1:]
        hit_obstacle = head in obstacles

        if hit_wall or hit_self or hit_obstacle:
            if shield:
                shield = False
                snake.body.pop(0)
                snake.direction = (-snake.direction[0], -snake.direction[1])
            else:
                if hit_wall:
                    reason = "Hit the arena border"
                elif hit_self:
                    reason = "Ran into yourself"
                else:
                    reason = "Hit a grey obstacle"

                if game_over_sound:
                    game_over_sound.play()

                screen.fill(BG)
                message = font.render(reason, True, RED)
                screen.blit(
                    message,
                    message.get_rect(
                        center=(screen.get_width() // 2, screen.get_height() // 2)
                    )
                )
                pygame.display.flip()
                pygame.time.wait(1200)
                return score, level

        # Handle normal food and poison.
        for food in foods[:]:
            if food.pos == snake.head():
                foods.remove(food)

                if food.label == "Poison":
                    snake.body = snake.body[:-2]
                    if len(snake.body) <= 1:
                        return score, level
                else:
                    score += food.value
                    if eat_sound:
                        eat_sound.play()

                    eaten += 1
                    snake.grow_next = True

                    if eaten % LEVEL_EVERY == 0:
                        level += 1
                        if level >= 3:
                            obstacles = make_obstacles()

                break


        # Poison appears occasionally and can reduce the snake's length.
        if random.random() < 0.002 and len(snake.body) > 1:
            poison_pos = random_free_cell(occupied_cells())
            if poison_pos is not None:
                foods.append(Food(
                    poison_pos,
                    {"label": "Poison", "value": 0, "colour": DARK_RED,
                     "weight": 1, "lifetime": 7000},
                ))

        for food in foods[:]:
            if food.expired(now):
                foods.remove(food)

        # Food respawn
        if now - last_food_spawn >= FOOD_SPAWN_MS:
            if len(foods) < MAX_FOOD:
                pos = random_free_cell(occupied_cells())
                if pos is not None:
                    foods.append(Food(pos, weighted_choice(FOOD_TYPES)))

            last_food_spawn = now

        # At most one power-up is on the board at a time.
        if powerup is None and now - last_powerup_spawn >= POWERUP_SPAWN_MS:
            pos = random_free_cell(occupied_cells())
            if pos is not None:
                kind = random.choice(("speed", "slow", "shield"))
                powerup = {"kind": kind, "pos": pos, "created_at": now}
            last_powerup_spawn = now

        if powerup:
            if now - powerup["created_at"] >= POWERUP_LIFETIME_MS:
                powerup = None
            elif powerup["pos"] == snake.head():
                kind = powerup["kind"]
                if kind == "shield":
                    shield = True
                else:
                    active_effect = kind
                    effect_end = now + POWERUP_DURATION_MS
                powerup = None

        # Draw field.
        screen.fill(BG)
        if grid_on:
            for x in range(COLS):
                for y in range(ROWS):
                    pygame.draw.rect(
                        screen, GRID_LINE,
                        (x * CELL, HUD_H + y * CELL, CELL, CELL), 1
                    )

        for x, y in obstacles:
            rect = pygame.Rect(x * CELL, HUD_H + y * CELL, CELL, CELL)
            pygame.draw.rect(screen, (230, 110, 30), rect)
            pygame.draw.rect(screen, WHITE, rect, 2)

        for food in foods:
            food.draw(screen, small_font)

        if powerup:
            colors = {"speed": BLUE, "slow": CYAN, "shield": YELLOW}
            labels = {"speed": "S", "slow": "L", "shield": "H"}
            x, y = powerup["pos"]
            rect = pygame.Rect(x * CELL + 2, HUD_H + y * CELL + 2, CELL - 4, CELL - 4)
            pygame.draw.rect(screen, colors[powerup["kind"]], rect, border_radius=5)
            text = small_font.render(labels[powerup["kind"]], True, BLACK)
            screen.blit(text, text.get_rect(center=rect.center))

        for i, (x, y) in enumerate(snake.body):
            color = snake_color if i == 0 else tuple(max(0, c - 50) for c in snake_color)
            pygame.draw.rect(
                screen, color,
                (x * CELL + 1, HUD_H + y * CELL + 1, CELL - 2, CELL - 2),
                border_radius=4,
            )

        pygame.draw.rect(screen, (20, 20, 20), (0, 0, screen.get_width(), HUD_H))
        hud = (
            f"Score: {score}   Level: {level}   Best: {personal_best}   "
            f"Length: {len(snake.body)}"
        )
        screen.blit(font.render(hud, True, WHITE), (10, 8))

        effect_text = "Shield ready" if shield else (
            f"Power-up: {active_effect}" if active_effect and now < effect_end else ""
        )
        if effect_text:
            screen.blit(small_font.render(effect_text, True, YELLOW), (10, 32))

        pygame.display.flip()
        clock.tick(60)
