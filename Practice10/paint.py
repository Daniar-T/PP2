import pygame
import sys
import math

pygame.init()

# ── Screen layout constants ───────────────────────────────────────────────────
SCREEN_W = 900
SCREEN_H = 650
TOOLBAR_H = 70
CANVAS_TOP = TOOLBAR_H
CANVAS_H = SCREEN_H - TOOLBAR_H

# ── Colours ───────────────────────────────────────────────────────────────────
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
LT_GRAY = (230, 230, 230)
MID_GRY = (160, 160, 160)
DK_GRAY = (80, 80, 80)

# Colour palette shown as swatches in the toolbar
PALETTE = [
    (0, 0, 0),          # black
    (255, 255, 255),    # white
    (220, 30, 30),      # red
    (30, 180, 30),      # green
    (30, 80, 220),      # blue
    (255, 220, 0),      # yellow
    (255, 130, 0),      # orange
    (140, 0, 200),      # purple
    (0, 200, 200),      # cyan
    (255, 0, 180),      # magenta
    (120, 80, 40),      # brown
    (100, 100, 100),    # gray
    (255, 160, 180),    # pink
    (0, 100, 60),       # dark green
]

# ── Tool identifiers ─────────────────────────────────────────────────────────
PENCIL = "pencil"
RECTANGLE = "rectangle"
CIRCLE = "circle"
ERASER = "eraser"

TOOLS = [PENCIL, RECTANGLE, CIRCLE, ERASER]
ICONS = ["Pencil", "Rect", "Circle", "Eraser"]

# ── Slider layout ─────────────────────────────────────────────────────────────
SLIDER_LEFT = 610
SLIDER_RIGHT = 750
SLIDER_Y = 20

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 15, bold=True)
small = pygame.font.SysFont("Arial", 13)


# ── PaintApp ──────────────────────────────────────────────────────────────────
class PaintApp:
    def __init__(self):
        # Persistent canvas surface with a white background
        self.canvas = pygame.Surface((SCREEN_W, CANVAS_H))
        self.canvas.fill(WHITE)

        self.color = BLACK
        self.tool = PENCIL
        self.brush_size = 5
        self.eraser_size = 20

        # Shape drawing state
        self.drawing = False
        self.start_pos = None
        self.prev_pos = None

        # Snapshot used to preview shapes while dragging
        self._snapshot = None

        # True while the brush-size slider is being dragged
        self.dragging_brush_slider = False

    # ── Event dispatcher ──────────────────────────────────────────────────────
    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # Start dragging the brush-size slider
            if 600 <= mx <= 760 and 6 <= my <= 34:
                self.dragging_brush_slider = True
                self._set_brush_size_from_mouse(mx)
                return

            self._on_press(event.pos)

        elif event.type == pygame.MOUSEMOTION:
            if self.dragging_brush_slider:
                self._set_brush_size_from_mouse(event.pos[0])
            elif self.drawing:
                self._on_drag(event.pos)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging_brush_slider:
                self.dragging_brush_slider = False
            else:
                self._on_release(event.pos)

    # ── Brush-size slider ─────────────────────────────────────────────────────
    def _set_brush_size_from_mouse(self, mx):
        mx = max(SLIDER_LEFT, min(SLIDER_RIGHT, mx))

        self.brush_size = 1 + round(
            (mx - SLIDER_LEFT) / (SLIDER_RIGHT - SLIDER_LEFT) * 39
        )

    # ── Press ─────────────────────────────────────────────────────────────────
    def _on_press(self, pos):
        mx, my = pos

        if my < TOOLBAR_H:
            self._toolbar_click(mx, my)
            return

        # Convert screen coordinates to canvas coordinates
        cp = (mx, my - CANVAS_TOP)
        self.drawing = True
        self.start_pos = cp
        self.prev_pos = cp

        if self.tool == PENCIL:
            pygame.draw.circle(
                self.canvas, self.color, cp, self.brush_size
            )

        elif self.tool == ERASER:
            pygame.draw.circle(
                self.canvas, WHITE, cp, self.eraser_size
            )

        elif self.tool in (RECTANGLE, CIRCLE):
            self._snapshot = self.canvas.copy()

    # ── Drag ──────────────────────────────────────────────────────────────────
    def _on_drag(self, pos):
        mx, my = pos

        # Clamp the mouse position to the canvas area
        cx = max(0, min(SCREEN_W - 1, mx))
        cy = max(CANVAS_TOP, min(SCREEN_H - 1, my))
        cp = (cx, cy - CANVAS_TOP)

        if self.tool == PENCIL:
            pygame.draw.line(
                self.canvas,
                self.color,
                self.prev_pos,
                cp,
                self.brush_size * 2
            )
            pygame.draw.circle(
                self.canvas, self.color, cp, self.brush_size
            )
            self.prev_pos = cp

        elif self.tool == ERASER:
            pygame.draw.circle(
                self.canvas, WHITE, cp, self.eraser_size
            )
            self.prev_pos = cp

        elif self.tool in (RECTANGLE, CIRCLE):
            # Restore the original canvas, then draw the current preview
            self.canvas.blit(self._snapshot, (0, 0))
            self._draw_shape(self.start_pos, cp, self.canvas)

    # ── Release ───────────────────────────────────────────────────────────────
    def _on_release(self, pos):
        if not self.drawing:
            return

        mx, my = pos
        cx = max(0, min(SCREEN_W - 1, mx))
        cy = max(CANVAS_TOP, min(SCREEN_H - 1, my))
        cp = (cx, cy - CANVAS_TOP)

        if self.tool in (RECTANGLE, CIRCLE):
            # Restore the original canvas and commit the final shape
            self.canvas.blit(self._snapshot, (0, 0))
            self._draw_shape(self.start_pos, cp, self.canvas)

        self.drawing = False
        self.start_pos = None
        self.prev_pos = None
        self._snapshot = None

    # ── Shape drawing helper ──────────────────────────────────────────────────
    def _draw_shape(self, p1, p2, surface):
        """Draw a rectangle or circle from p1 to p2."""
        x1, y1 = p1
        x2, y2 = p2

        if self.tool == RECTANGLE:
            rect = pygame.Rect(
                min(x1, x2),
                min(y1, y2),
                abs(x2 - x1),
                abs(y2 - y1)
            )
            pygame.draw.rect(surface, self.color, rect, 2)

        elif self.tool == CIRCLE:
            # Centre is the midpoint of the drag diagonal.
            # Radius is half the diagonal's length.
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            radius = int(math.hypot(x2 - x1, y2 - y1) / 2)

            if radius > 0:
                pygame.draw.circle(
                    surface, self.color, (cx, cy), radius, 2
                )

    # ── Toolbar click ─────────────────────────────────────────────────────────
    def _toolbar_click(self, mx, my):
        # Colour swatches
        for i, col in enumerate(PALETTE):
            sx = 10 + i * 38
            if sx <= mx <= sx + 32 and 6 <= my <= 34:
                self.color = col
                return

        # Tool buttons
        for i, tool in enumerate(TOOLS):
            tx = 10 + i * 100
            if tx <= mx <= tx + 92 and 38 <= my <= 64:
                self.tool = tool
                return

        # Eraser-size minus and plus buttons
        if 628 <= mx <= 650 and 36 <= my <= 58:
            self.eraser_size = max(5, self.eraser_size - 2)
        elif 654 <= mx <= 676 and 36 <= my <= 58:
            self.eraser_size = min(60, self.eraser_size + 2)

        # Clear button
        if 810 <= mx <= 890 and 20 <= my <= 48:
            self.canvas.fill(WHITE)

    # ── Full draw ─────────────────────────────────────────────────────────────
    def draw(self, surface):
        # Canvas
        surface.blit(self.canvas, (0, CANVAS_TOP))

        # Eraser cursor ring
        mx, my = pygame.mouse.get_pos()
        if self.tool == ERASER and my >= CANVAS_TOP:
            pygame.draw.circle(
                surface, MID_GRY, (mx, my), self.eraser_size, 2
            )

        # Toolbar background
        pygame.draw.rect(
            surface, LT_GRAY, (0, 0, SCREEN_W, TOOLBAR_H)
        )
        pygame.draw.line(
            surface,
            MID_GRY,
            (0, TOOLBAR_H),
            (SCREEN_W, TOOLBAR_H),
            2
        )

        # Colour swatches
        for i, col in enumerate(PALETTE):
            sx = 10 + i * 38
            pygame.draw.rect(surface, col, (sx, 6, 32, 28))

            border = BLACK if col == self.color else DK_GRAY
            thickness = 3 if col == self.color else 1
            pygame.draw.rect(
                surface, border, (sx, 6, 32, 28), thickness
            )

        # Tool buttons
        for i, (tool, icon) in enumerate(zip(TOOLS, ICONS)):
            tx = 10 + i * 100
            button_color = (
                (90, 140, 240) if tool == self.tool
                else (190, 190, 190)
            )
            pygame.draw.rect(
                surface, button_color,
                (tx, 38, 92, 26),
                border_radius=4
            )

            text_color = WHITE if tool == self.tool else BLACK
            label = font.render(icon, True, text_color)
            surface.blit(
                label,
                (tx + 46 - label.get_width() // 2, 44)
            )

        # Brush-size slider
        brush_label = small.render(
            f"Brush: {self.brush_size}", True, DK_GRAY
        )
        surface.blit(brush_label, (550, 8))

        pygame.draw.line(
            surface,
            MID_GRY,
            (SLIDER_LEFT, SLIDER_Y),
            (SLIDER_RIGHT, SLIDER_Y),
            4
        )

        thumb_x = SLIDER_LEFT + round(
            (self.brush_size - 1) / 39
            * (SLIDER_RIGHT - SLIDER_LEFT)
        )
        pygame.draw.circle(
            surface, (90, 140, 240), (thumb_x, SLIDER_Y), 8
        )

        # Eraser-size controls
        self._draw_eraser_size_control(
            surface, 550, 36, self.eraser_size
        )

        # Active-colour preview
        pygame.draw.rect(surface, self.color, (770, 8, 32, 32))
        pygame.draw.rect(surface, BLACK, (770, 8, 32, 32), 2)
        colour_label = small.render("colour", True, DK_GRAY)
        surface.blit(colour_label, (765, 42))

        # Clear button
        pygame.draw.rect(
            surface, (210, 60, 60),
            (810, 20, 80, 28),
            border_radius=5
        )
        clear_label = font.render("Clear", True, WHITE)
        surface.blit(
            clear_label,
            (810 + 40 - clear_label.get_width() // 2, 25)
        )

    def _draw_eraser_size_control(self, surface, x, y, value):
        """Draw the eraser-size label and minus/plus buttons."""
        label = small.render(f"Eraser: {value}", True, DK_GRAY)
        surface.blit(label, (x, y + 2))

        pygame.draw.rect(
            surface, MID_GRY, (x + 78, y, 22, 22),
            border_radius=3
        )
        surface.blit(font.render("−", True, BLACK), (x + 83, y + 2))

        pygame.draw.rect(
            surface, MID_GRY, (x + 104, y, 22, 22),
            border_radius=3
        )
        surface.blit(font.render("+", True, BLACK), (x + 108, y + 2))


# ── Main loop ─────────────────────────────────────────────────────────────────
def main():
    app = PaintApp()

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            app.handle(event)

        screen.fill(WHITE)
        app.draw(screen)
        pygame.display.flip()


if __name__ == "__main__":
    main()
