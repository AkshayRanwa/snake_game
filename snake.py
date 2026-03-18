"""
🐍 Snake Game — A polished, classic Snake game built with Pygame.
Controls: Arrow keys or WASD to move. Press SPACE to restart after game over.
"""

import pygame
import random
import sys
import math

# ─── Initialization ───────────────────────────────────────────────
pygame.init()
pygame.mixer.init()

# ─── Constants ────────────────────────────────────────────────────
CELL_SIZE = 28
GRID_WIDTH = 22
GRID_HEIGHT = 18
HEADER_HEIGHT = 60

WINDOW_WIDTH = CELL_SIZE * GRID_WIDTH
WINDOW_HEIGHT = CELL_SIZE * GRID_HEIGHT + HEADER_HEIGHT

FPS = 12

# ─── Colors (Modern Dark Palette) ────────────────────────────────
BG_DARK       = (15, 15, 26)
BG_GRID_1     = (22, 22, 38)
BG_GRID_2     = (26, 26, 44)
HEADER_BG     = (12, 12, 22)

SNAKE_HEAD    = (0, 230, 118)       # Vibrant green
SNAKE_BODY_1  = (0, 200, 83)
SNAKE_BODY_2  = (0, 170, 60)
SNAKE_OUTLINE = (0, 100, 40)

FOOD_COLOR    = (255, 82, 82)       # Vibrant red
FOOD_GLOW     = (255, 82, 82, 60)

TEXT_PRIMARY   = (230, 230, 255)
TEXT_SECONDARY = (140, 140, 180)
TEXT_SCORE     = (0, 230, 118)
TEXT_GAMEOVER  = (255, 82, 82)

BORDER_COLOR   = (50, 50, 80)

# ─── Directions ───────────────────────────────────────────────────
UP    = (0, -1)
DOWN  = (0, 1)
LEFT  = (-1, 0)
RIGHT = (1, 0)

OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


class Particle:
    """Small particle for visual effects."""
    def __init__(self, x, y, color):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1.5, 4.5)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.uniform(0.4, 1.0)
        self.decay = random.uniform(0.02, 0.05)
        self.radius = random.uniform(2, 5)
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= self.decay
        self.radius *= 0.96

    def draw(self, surface):
        if self.life > 0:
            alpha = max(0, int(255 * self.life))
            r, g, b = self.color
            surf = pygame.Surface((int(self.radius * 2), int(self.radius * 2)), pygame.SRCALPHA)
            pygame.draw.circle(surf, (r, g, b, alpha), (int(self.radius), int(self.radius)), int(self.radius))
            surface.blit(surf, (self.x - self.radius, self.y - self.radius))

    @property
    def alive(self):
        return self.life > 0


class SnakeGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🐍 Snake Game")
        self.clock = pygame.time.Clock()

        # Fonts
        self.font_title = pygame.font.SysFont("Helvetica", 22, bold=True)
        self.font_score = pygame.font.SysFont("Helvetica", 26, bold=True)
        self.font_small = pygame.font.SysFont("Helvetica", 14)
        self.font_large = pygame.font.SysFont("Helvetica", 52, bold=True)
        self.font_medium = pygame.font.SysFont("Helvetica", 20)

        self.particles = []
        self.reset()

    def reset(self):
        """Reset the game state."""
        cx, cy = GRID_WIDTH // 2, GRID_HEIGHT // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.food = None
        self.spawn_food()
        self.score = 0
        self.high_score = getattr(self, 'high_score', 0)
        self.game_over = False
        self.particles = []
        self.food_pulse = 0  # animation counter

    def spawn_food(self):
        """Place food on a random empty cell."""
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in self.snake:
                self.food = pos
                break

    def handle_input(self):
        """Process keyboard events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.reset()
                    continue

                key_map = {
                    pygame.K_UP: UP, pygame.K_w: UP,
                    pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
                    pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
                    pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
                }
                new_dir = key_map.get(event.key)
                if new_dir and new_dir != OPPOSITE.get(self.direction):
                    self.next_direction = new_dir

    def update(self):
        """Update game logic."""
        if self.game_over:
            # Update remaining particles
            self.particles = [p for p in self.particles if p.alive]
            for p in self.particles:
                p.update()
            return

        self.food_pulse += 1
        self.direction = self.next_direction

        # Move snake
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Check wall collision
        if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
            self.trigger_game_over()
            return

        # Check self collision
        if new_head in self.snake:
            self.trigger_game_over()
            return

        self.snake.insert(0, new_head)

        # Check food collision
        if new_head == self.food:
            self.score += 10
            if self.score > self.high_score:
                self.high_score = self.score
            # Spawn particles at food location
            fx = self.food[0] * CELL_SIZE + CELL_SIZE // 2
            fy = self.food[1] * CELL_SIZE + CELL_SIZE // 2 + HEADER_HEIGHT
            for _ in range(15):
                self.particles.append(Particle(fx, fy, FOOD_COLOR))
            self.spawn_food()
        else:
            self.snake.pop()

        # Update particles
        self.particles = [p for p in self.particles if p.alive]
        for p in self.particles:
            p.update()

    def trigger_game_over(self):
        """Handle game over with effects."""
        self.game_over = True
        # Spawn particles at each snake segment
        for (sx, sy) in self.snake:
            px = sx * CELL_SIZE + CELL_SIZE // 2
            py = sy * CELL_SIZE + CELL_SIZE // 2 + HEADER_HEIGHT
            for _ in range(4):
                self.particles.append(Particle(px, py, SNAKE_HEAD))

    # ─── Drawing ──────────────────────────────────────────────────

    def draw_header(self):
        """Draw the score bar at the top."""
        # Header background
        pygame.draw.rect(self.screen, HEADER_BG, (0, 0, WINDOW_WIDTH, HEADER_HEIGHT))
        pygame.draw.line(self.screen, BORDER_COLOR, (0, HEADER_HEIGHT - 1), (WINDOW_WIDTH, HEADER_HEIGHT - 1), 2)

        # Title
        title_surf = self.font_title.render("SNAKE", True, TEXT_PRIMARY)
        self.screen.blit(title_surf, (16, HEADER_HEIGHT // 2 - title_surf.get_height() // 2))

        # Score
        score_label = self.font_small.render("SCORE", True, TEXT_SECONDARY)
        score_value = self.font_score.render(str(self.score), True, TEXT_SCORE)
        sx = WINDOW_WIDTH // 2
        self.screen.blit(score_label, (sx - score_label.get_width() // 2, 8))
        self.screen.blit(score_value, (sx - score_value.get_width() // 2, 26))

        # High score
        hi_label = self.font_small.render("BEST", True, TEXT_SECONDARY)
        hi_value = self.font_score.render(str(self.high_score), True, TEXT_SECONDARY)
        hx = WINDOW_WIDTH - 16
        self.screen.blit(hi_label, (hx - hi_label.get_width(), 8))
        self.screen.blit(hi_value, (hx - hi_value.get_width(), 26))

    def draw_grid(self):
        """Draw the checkerboard grid background."""
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                color = BG_GRID_1 if (x + y) % 2 == 0 else BG_GRID_2
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + HEADER_HEIGHT, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, color, rect)

    def draw_snake(self):
        """Draw the snake with gradient body and rounded segments."""
        for i, (sx, sy) in enumerate(self.snake):
            rect = pygame.Rect(sx * CELL_SIZE, sy * CELL_SIZE + HEADER_HEIGHT, CELL_SIZE, CELL_SIZE)

            if i == 0:
                # Head
                pygame.draw.rect(self.screen, SNAKE_HEAD, rect, border_radius=8)
                # Eyes
                dx, dy = self.direction
                eye_size = 4
                cx_cell = rect.centerx
                cy_cell = rect.centery
                if dx == 0:  # vertical
                    e1 = (cx_cell - 5, cy_cell + dy * 4)
                    e2 = (cx_cell + 5, cy_cell + dy * 4)
                else:  # horizontal
                    e1 = (cx_cell + dx * 4, cy_cell - 5)
                    e2 = (cx_cell + dx * 4, cy_cell + 5)
                pygame.draw.circle(self.screen, BG_DARK, e1, eye_size)
                pygame.draw.circle(self.screen, BG_DARK, e2, eye_size)
            else:
                # Body — gradient from BODY_1 to BODY_2
                t = min(i / max(len(self.snake) - 1, 1), 1.0)
                r = int(SNAKE_BODY_1[0] + (SNAKE_BODY_2[0] - SNAKE_BODY_1[0]) * t)
                g = int(SNAKE_BODY_1[1] + (SNAKE_BODY_2[1] - SNAKE_BODY_1[1]) * t)
                b = int(SNAKE_BODY_1[2] + (SNAKE_BODY_2[2] - SNAKE_BODY_1[2]) * t)
                body_color = (r, g, b)
                inset = rect.inflate(-2, -2)
                pygame.draw.rect(self.screen, body_color, inset, border_radius=6)
                pygame.draw.rect(self.screen, SNAKE_OUTLINE, inset, width=1, border_radius=6)

    def draw_food(self):
        """Draw food with a pulsing glow effect."""
        fx = self.food[0] * CELL_SIZE + CELL_SIZE // 2
        fy = self.food[1] * CELL_SIZE + CELL_SIZE // 2 + HEADER_HEIGHT

        # Pulsing glow
        pulse = 1.0 + 0.25 * math.sin(self.food_pulse * 0.15)
        glow_radius = int(CELL_SIZE * 0.7 * pulse)
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 82, 82, 40), (glow_radius, glow_radius), glow_radius)
        self.screen.blit(glow_surf, (fx - glow_radius, fy - glow_radius))

        # Core food circle
        core_radius = CELL_SIZE // 2 - 3
        pygame.draw.circle(self.screen, FOOD_COLOR, (fx, fy), core_radius)
        # Highlight
        highlight_pos = (fx - core_radius // 3, fy - core_radius // 3)
        pygame.draw.circle(self.screen, (255, 150, 150), highlight_pos, core_radius // 3)

    def draw_game_over(self):
        """Draw game over overlay."""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        # Game Over text
        go_surf = self.font_large.render("GAME OVER", True, TEXT_GAMEOVER)
        go_rect = go_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30))
        self.screen.blit(go_surf, go_rect)

        # Final score
        score_text = self.font_medium.render(f"Score: {self.score}", True, TEXT_PRIMARY)
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)

        # Restart hint
        hint_text = self.font_small.render("Press SPACE to play again", True, TEXT_SECONDARY)
        hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 55))
        self.screen.blit(hint_text, hint_rect)

    def draw(self):
        """Main render pass."""
        self.screen.fill(BG_DARK)
        self.draw_header()
        self.draw_grid()
        self.draw_food()
        self.draw_snake()

        # Particles
        for p in self.particles:
            p.draw(self.screen)

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    # ─── Main Loop ────────────────────────────────────────────────

    def run(self):
        """Run the game loop."""
        while True:
            self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = SnakeGame()
    game.run()
