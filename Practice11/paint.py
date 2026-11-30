import pygame
import sys
import math

pygame.init()

# ── Screen layout constants ───────────────────────────────────────────────────
SCREEN_W = 900
SCREEN_H = 650
TOOLBAR_H = 110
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
    (0, 0, 0),          # Black
    (255, 255, 255),    # White
    (220, 30, 30),      # Red
    (30, 180, 30),      # Green
    (30, 80, 220),      # Blue
    (255, 220, 0),      # Yellow
    (255, 130, 0),      # Orange
    (140, 0, 200),      # Purple
    (0, 200, 200),      # Cyan
    (255, 0, 180),      # Magenta
    (120, 80, 40),      # Brown
    (100, 100, 100),    # Gray
    (255, 160, 180),    # Pink
    (0, 100, 60),       # Dark green
]

# ── Tool identifiers ─────────────────────────────────────────────────────────
PENCIL = "pencil"
RECTANGLE = "rectangle"
CIRCLE = "circle"
ERASER = "eraser"
SQUARE = "square"
RIGHT_TRIANGLE = "right_triangle"
EQUILATERAL_TRIANGLE = "equilateral_triangle"
RHOMBUS = "rhombus"

# Tools and their toolbar labels
TOOLS = [
    PENCIL,
    RECTANGLE,
    CIRCLE,
    ERASER,
    SQUARE,
    RIGHT_TRIANGLE,
    EQUILATERAL_TRIANGLE,
    RHOMBUS,
]

ICONS = [
    "Pencil",
    "Rect",
    "Circle",
    "Eraser",
    "Square",
    "Right Tri",
    "Equi Tri",
    "Rhombus",
]

# ── Slider layout ─────────────────────────────────────────────────────────────
SLIDER_LEFT = 610
SLIDER_RIGHT = 750
SLIDER_Y = 20

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 15, bold=True)
small = pygame.font.SysFont("Arial", 13)


class PaintApp:
    """A simple drawing application with a toolbar and persistent canvas."""

    def __init__(self):
        # Create a persistent canvas surface with a white background.
        self.canvas = pygame.Surface((SCREEN_W, CANVAS_H))
        self.canvas.fill(WHITE)

        # Set default drawing settings.
        self.color = BLACK
        self.tool = PENCIL
        self.brush_size = 5
        self.eraser_size = 20

        # Track drawing state while the mouse is held down.
        self.drawing = False
        self.start_pos = None
        self.prev_pos = None

        # Save the canvas before previewing a shape.
        self._snapshot = None

        # Track whether the brush-size slider is being dragged.
        self.dragging_brush_slider = False

    def handle(self, event):
        """Handle mouse and window events."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # Start dragging the brush-size slider.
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

    def _set_brush_size_from_mouse(self, mx):
        """Set the brush size according to the slider's horizontal position."""
        mx = max(SLIDER_LEFT, min(SLIDER_RIGHT, mx))

        self.brush_size = 1 + round(
            (mx - SLIDER_LEFT) / (SLIDER_RIGHT - SLIDER_LEFT) * 39
        )

    def _on_press(self, pos):
        """Handle the start of a mouse click or drawing action."""
        mx, my = pos

        # Toolbar clicks select a colour, tool, or control.
        if my < TOOLBAR_H:
            self._toolbar_click(mx, my)
            return

        # Convert the screen position to canvas coordinates.
        cp = (mx, my - CANVAS_TOP)
        self.drawing = True
        self.start_pos = cp
        self.prev_pos = cp

        if self.tool == PENCIL:
            # Draw a dot where the pencil stroke starts.
            pygame.draw.circle(self.canvas, self.color, cp, self.brush_size)

        elif self.tool == ERASER:
            # Erase by drawing a white circle.
            pygame.draw.circle(self.canvas, WHITE, cp, self.eraser_size)

        elif self.tool in (
            RECTANGLE,
            CIRCLE,
            SQUARE,
            RIGHT_TRIANGLE,
            EQUILATERAL_TRIANGLE,
            RHOMBUS,
        ):
            # Save the canvas so the shape can be previewed while dragging.
            self._snapshot = self.canvas.copy()

    def _on_drag(self, pos):
        """Update the canvas while the mouse is being dragged."""
        mx, my = pos

        # Keep the pointer within the canvas bounds.
        cx = max(0, min(SCREEN_W - 1, mx))
        cy = max(CANVAS_TOP, min(SCREEN_H - 1, my))
        cp = (cx, cy - CANVAS_TOP)

        if self.tool == PENCIL:
            # Draw a line between the previous and current pointer positions.
            pygame.draw.line(
                self.canvas,
                self.color,
                self.prev_pos,
                cp,
                self.brush_size * 2,
            )
            pygame.draw.circle(self.canvas, self.color, cp, self.brush_size)
            self.prev_pos = cp

        elif self.tool == ERASER:
            # Erase along the dragged path.
            pygame.draw.circle(self.canvas, WHITE, cp, self.eraser_size)
            self.prev_pos = cp

        elif self.tool in (
            RECTANGLE,
            CIRCLE,
            SQUARE,
            RIGHT_TRIANGLE,
            EQUILATERAL_TRIANGLE,
            RHOMBUS,
        ):
            # Restore the saved canvas, then draw the current shape preview.
            self.canvas.blit(self._snapshot, (0, 0))
            self._draw_shape(self.start_pos, cp, self.canvas)

    def _on_release(self, pos):
        """Finish a drawing action when the mouse button is released."""
        if not self.drawing:
            return

        mx, my = pos

        # Keep the release position within the canvas bounds.
        cx = max(0, min(SCREEN_W - 1, mx))
        cy = max(CANVAS_TOP, min(SCREEN_H - 1, my))
        cp = (cx, cy - CANVAS_TOP)

        if self.tool in (
            RECTANGLE,
            CIRCLE,
            SQUARE,
            RIGHT_TRIANGLE,
            EQUILATERAL_TRIANGLE,
            RHOMBUS,
        ):
            # Restore the saved canvas and commit the final shape.
            self.canvas.blit(self._snapshot, (0, 0))
            self._draw_shape(self.start_pos, cp, self.canvas)

        # Reset drawing state.
        self.drawing = False
        self.start_pos = None
        self.prev_pos = None
        self._snapshot = None

    def _draw_shape(self, p1, p2, surface):
        """Draw the selected outline shape between two drag points."""
        x1, y1 = p1
        x2, y2 = p2

        if self.tool == RECTANGLE:
            # Use the drag points as opposite rectangle corners.
            rect = pygame.Rect(
                min(x1, x2),
                min(y1, y2),
                abs(x2 - x1),
                abs(y2 - y1),
            )
            pygame.draw.rect(surface, self.color, rect, 2)

        elif self.tool == SQUARE:
            # Use the shorter drag dimension so both sides are equal.
            side = min(abs(x2 - x1), abs(y2 - y1))
            left = min(x1, x2)
            top = min(y1, y2)
            rect = pygame.Rect(left, top, side, side)
            pygame.draw.rect(surface, self.color, rect, 2)

        elif self.tool == CIRCLE:
            # Treat the drag points as opposite ends of the circle's diameter.
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            radius = int(math.hypot(x2 - x1, y2 - y1) / 2)

            if radius > 0:
                pygame.draw.circle(
                    surface,
                    self.color,
                    (cx, cy),
                    radius,
                    2,
                )

        elif self.tool == RIGHT_TRIANGLE:
            # Use three corners that form a right angle at the lower-left.
            points = [
                (x1, y1),
                (x2, y2),
                (x1, y2),
            ]
            pygame.draw.polygon(surface, self.color, points, 2)

        elif self.tool == EQUILATERAL_TRIANGLE:
            # Make an equilateral triangle using the horizontal drag distance.
            width = abs(x2 - x1)
            height = int(width * math.sqrt(3) / 2)
            left = min(x1, x2)
            top = min(y1, y2)

            points = [
                (left, top + height),          # Base left
                (left + width, top + height),  # Base right
                (left + width // 2, top),      # Apex
            ]
            pygame.draw.polygon(surface, self.color, points, 2)

        elif self.tool == RHOMBUS:
            # Treat the drag points as the ends of the rhombus's diagonals.
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2

            points = [
                (cx, y1),  # Top
                (x2, cy),  # Right
                (cx, y2),  # Bottom
                (x1, cy),  # Left
            ]
            pygame.draw.polygon(surface, self.color, points, 2)

    def _toolbar_click(self, mx, my):
        """Handle clicks on toolbar colours, tools, and controls."""
        # Check whether a colour swatch was clicked.
        for i, col in enumerate(PALETTE):
            sx = 10 + i * 38
            if sx <= mx <= sx + 32 and 6 <= my <= 34:
                self.color = col
                return

        # Check whether a tool button was clicked.
        for i, tool in enumerate(TOOLS):
            tx = 10 + i * 110
            if tx <= mx <= tx + 100 and 38 <= my <= 64:
                self.tool = tool
                return

        # Decrease or increase the eraser size.
        if 628 <= mx <= 650 and 72 <= my <= 94:
            self.eraser_size = max(5, self.eraser_size - 2)
        elif 654 <= mx <= 676 and 72 <= my <= 94:
            self.eraser_size = min(60, self.eraser_size + 2)

        # Clear the canvas.
        if 810 <= mx <= 890 and 72 <= my <= 100:
            self.canvas.fill(WHITE)

    def draw(self, surface):
        """Draw the canvas, toolbar, and controls."""
        # Draw the persistent canvas.
        surface.blit(self.canvas, (0, CANVAS_TOP))

        # Show a ring to indicate the eraser size.
        mx, my = pygame.mouse.get_pos()
        if self.tool == ERASER and my >= CANVAS_TOP:
            pygame.draw.circle(
                surface,
                MID_GRY,
                (mx, my),
                self.eraser_size,
                2,
            )

        # Draw the toolbar background and its lower border.
        pygame.draw.rect(surface, LT_GRAY, (0, 0, SCREEN_W, TOOLBAR_H))
        pygame.draw.line(
            surface,
            MID_GRY,
            (0, TOOLBAR_H),
            (SCREEN_W, TOOLBAR_H),
            2,
        )

        # Draw the colour swatches.
        for i, col in enumerate(PALETTE):
            sx = 10 + i * 38
            pygame.draw.rect(surface, col, (sx, 6, 32, 28))

            # Highlight the currently selected colour.
            border = BLACK if col == self.color else DK_GRAY
            thickness = 3 if col == self.color else 1
            pygame.draw.rect(
                surface,
                border,
                (sx, 6, 32, 28),
                thickness,
            )

        # Draw the tool buttons.
        for i, (tool, icon) in enumerate(zip(TOOLS, ICONS)):
            tx = 10 + i * 110
            button_color = (
                (90, 140, 240) if tool == self.tool else (190, 190, 190)
            )
            pygame.draw.rect(
                surface,
                button_color,
                (tx, 38, 100, 26),
                border_radius=4,
            )

            text_color = WHITE if tool == self.tool else BLACK
            label = small.render(icon, True, text_color)
            surface.blit(
                label,
                (tx + 50 - label.get_width() // 2, 44),
            )

        # Draw the brush-size slider and its current value.
        brush_label = small.render(
            f"Brush: {self.brush_size}",
            True,
            DK_GRAY,
        )
        surface.blit(brush_label, (550, 8))

        pygame.draw.line(
            surface,
            MID_GRY,
            (SLIDER_LEFT, SLIDER_Y),
            (SLIDER_RIGHT, SLIDER_Y),
            4,
        )

        # Position the slider thumb according to the brush size.
        thumb_x = SLIDER_LEFT + round(
            (self.brush_size - 1)
            / 39
            * (SLIDER_RIGHT - SLIDER_LEFT)
        )
        pygame.draw.circle(
            surface,
            (90, 140, 240),
            (thumb_x, SLIDER_Y),
            8,
        )

        # Draw the eraser-size label and buttons.
        self._draw_eraser_size_control(
            surface,
            550,
            72,
            self.eraser_size,
        )

        # Show a preview of the selected colour.
        pygame.draw.rect(surface, self.color, (770, 8, 32, 32))
        pygame.draw.rect(surface, BLACK, (770, 8, 32, 32), 2)
        colour_label = small.render("colour", True, DK_GRAY)
        surface.blit(colour_label, (765, 42))

        # Draw the Clear button.
        pygame.draw.rect(
            surface,
            (210, 60, 60),
            (810, 72, 80, 28),
            border_radius=5,
        )
        clear_label = font.render("Clear", True, WHITE)
        surface.blit(
            clear_label,
            (810 + 40 - clear_label.get_width() // 2, 77),
        )

    def _draw_eraser_size_control(self, surface, x, y, value):
        """Draw the eraser-size label and minus/plus buttons."""
        label = small.render(f"Eraser: {value}", True, DK_GRAY)
        surface.blit(label, (x, y + 2))

        # Draw the minus button.
        pygame.draw.rect(
            surface,
            MID_GRY,
            (x + 78, y, 22, 22),
            border_radius=3,
        )
        surface.blit(font.render("−", True, BLACK), (x + 83, y + 2))

        # Draw the plus button.
        pygame.draw.rect(
            surface,
            MID_GRY,
            (x + 104, y, 22, 22),
            border_radius=3,
        )
        surface.blit(font.render("+", True, BLACK), (x + 108, y + 2))


def main():
    """Create the app and run the main event loop."""
    app = PaintApp()

    while True:
        clock.tick(60)

        # Handle window and mouse events.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            app.handle(event)

        # Redraw the screen each frame.
        screen.fill(WHITE)
        app.draw(screen)
        pygame.display.flip()


if __name__ == "__main__":
    main()
