#!/usr/bin/env python3
"""Pong - A classic arcade game implemented in Pygame.

This is the 4-player variant: a paddle on each side of the screen, three lives
each, and the last player standing wins.
"""

import argparse
import os
import random
import sys
from enum import Enum, auto
from dataclasses import dataclass
from typing import Callable

# Set up headless mode if requested before importing pygame
if "--headless" in sys.argv or os.environ.get("SDL_VIDEODRIVER") == "dummy":
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame


# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)

# Game settings
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 90
PADDLE_SPEED = 7
PADDLE_MARGIN = 50  # Distance from a paddle to its edge of the screen
BALL_SIZE = 15
BALL_SPEED = 5
STARTING_LIVES = 3

SIDES = ("left", "right", "top", "bottom")


class GameState(Enum):
    """Game state enumeration."""
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


@dataclass
class Vector2:
    """Simple 2D vector."""
    x: float
    y: float

    def __add__(self, other: "Vector2") -> "Vector2":
        return Vector2(self.x + other.x, self.y + other.y)

    def __mul__(self, scalar: float) -> "Vector2":
        return Vector2(self.x * scalar, self.y * scalar)


class Paddle:
    """Paddle entity, guarding one side of the screen."""

    def __init__(self, side: str):
        """Initialize a paddle.

        Args:
            side: "left", "right", "top" or "bottom"
        """
        self.side = side
        self.horizontal = side in ("top", "bottom")
        self.speed = PADDLE_SPEED
        self.lives = STARTING_LIVES
        if self.horizontal:
            self.rect = pygame.Rect(0, 0, PADDLE_HEIGHT, PADDLE_WIDTH)
        else:
            self.rect = pygame.Rect(0, 0, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.reset()

    @property
    def alive(self) -> bool:
        """Whether this player still has lives."""
        return self.lives > 0

    def move(self, direction: int) -> None:
        """Move along the paddle's side.

        Args:
            direction: -1 for up/left, 1 for down/right
        """
        if self.horizontal:
            self.rect.x = max(0, min(SCREEN_WIDTH - self.rect.width, self.rect.x + direction * self.speed))
        else:
            self.rect.y = max(0, min(SCREEN_HEIGHT - self.rect.height, self.rect.y + direction * self.speed))

    def reset(self) -> None:
        """Put the paddle back at the middle of its side."""
        if self.side == "left":
            self.rect.midleft = (PADDLE_MARGIN, SCREEN_HEIGHT // 2)
        elif self.side == "right":
            self.rect.midright = (SCREEN_WIDTH - PADDLE_MARGIN, SCREEN_HEIGHT // 2)
        elif self.side == "top":
            self.rect.midtop = (SCREEN_WIDTH // 2, PADDLE_MARGIN)
        else:
            self.rect.midbottom = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - PADDLE_MARGIN)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the paddle.

        Args:
            surface: Surface to draw on
        """
        pygame.draw.rect(surface, WHITE, self.rect)


class Ball:
    """Ball entity."""

    def __init__(self):
        """Initialize the ball."""
        self.rect = pygame.Rect(
            SCREEN_WIDTH // 2 - BALL_SIZE // 2,
            SCREEN_HEIGHT // 2 - BALL_SIZE // 2,
            BALL_SIZE,
            BALL_SIZE,
        )
        self.speed = BALL_SPEED
        self.velocity = Vector2(BALL_SPEED, BALL_SPEED)

    def reset(self) -> None:
        """Reset the ball to the center and serve it diagonally at random."""
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.speed = BALL_SPEED
        self.velocity = Vector2(
            self.speed * random.choice((-1, 1)),
            self.speed * random.choice((-1, 1)),
        )

    def move(self) -> None:
        """Move the ball one frame."""
        self.rect.x += int(self.velocity.x)
        self.rect.y += int(self.velocity.y)

    def side_passed(self) -> str | None:
        """The side the ball has left the screen by, if any."""
        if self.rect.right < 0:
            return "left"
        if self.rect.left > SCREEN_WIDTH:
            return "right"
        if self.rect.bottom < 0:
            return "top"
        if self.rect.top > SCREEN_HEIGHT:
            return "bottom"
        return None

    def bounce_off_wall(self, side: str) -> None:
        """Bounce off the wall of a side whose player is out.

        Args:
            side: The side whose wall the ball may be touching
        """
        if side == "left" and self.rect.left <= 0:
            self.rect.left = 0
            self.velocity.x = abs(self.velocity.x)
        elif side == "right" and self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.velocity.x = -abs(self.velocity.x)
        elif side == "top" and self.rect.top <= 0:
            self.rect.top = 0
            self.velocity.y = abs(self.velocity.y)
        elif side == "bottom" and self.rect.bottom >= SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.velocity.y = -abs(self.velocity.y)

    def check_paddle_collision(self, paddle: Paddle) -> bool:
        """Check and handle collision with a paddle.

        The ball is pushed out on the paddle's field side and sent back into the
        field, at an angle set by where it hit the paddle.

        Args:
            paddle: Paddle to check collision with

        Returns:
            True if collision occurred
        """
        if not self.rect.colliderect(paddle.rect):
            return False

        if paddle.horizontal:
            relative = (self.rect.centerx - paddle.rect.centerx) / (PADDLE_HEIGHT / 2)
            self.velocity.x = relative * self.speed
            if paddle.side == "top":
                self.rect.top = paddle.rect.bottom
                self.velocity.y = abs(self.speed)
            else:
                self.rect.bottom = paddle.rect.top
                self.velocity.y = -abs(self.speed)
        else:
            relative = (self.rect.centery - paddle.rect.centery) / (PADDLE_HEIGHT / 2)
            self.velocity.y = relative * self.speed
            if paddle.side == "left":
                self.rect.left = paddle.rect.right
                self.velocity.x = abs(self.speed)
            else:
                self.rect.right = paddle.rect.left
                self.velocity.x = -abs(self.speed)
        return True

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the ball.

        Args:
            surface: Surface to draw on
        """
        pygame.draw.rect(surface, WHITE, self.rect)


class Game:
    """Main game class."""

    # Keys per side: (move up/left, move down/right)
    CONTROLS = {
        "left": (pygame.K_w, pygame.K_s),
        "right": (pygame.K_UP, pygame.K_DOWN),
        "top": (pygame.K_q, pygame.K_e),
        "bottom": (pygame.K_z, pygame.K_c),
    }

    def __init__(self, headless: bool = False):
        """Initialize the game.

        Args:
            headless: Run without display
        """
        pygame.init()

        self.headless = headless
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pong - 4 Players")

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 74)
        self.small_font = pygame.font.Font(None, 36)

        self.state = GameState.MENU
        self.running = True
        self.frame_count = 0

        # Create game objects
        self.paddles = {side: Paddle(side) for side in SIDES}
        self.ball = Ball()
        self.winner: str | None = None

        # Callbacks for testing/automation
        self.on_life_lost: Callable[[str, int], None] | None = None
        self.on_state_change: Callable[[GameState], None] | None = None

    def alive_sides(self) -> list[str]:
        """Sides whose players still have lives."""
        return [side for side in SIDES if self.paddles[side].alive]

    def reset_game(self) -> None:
        """Reset game state for a new game."""
        for paddle in self.paddles.values():
            paddle.lives = STARTING_LIVES
            paddle.reset()
        self.winner = None
        self.ball.reset()

    def handle_menu_input(self, event: pygame.event.Event) -> None:
        """Handle input in menu state.

        Args:
            event: Pygame event
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.reset_game()
                self.set_state(GameState.PLAYING)
            elif event.key == pygame.K_ESCAPE:
                self.running = False

    def handle_playing_input(self, event: pygame.event.Event) -> None:
        """Handle input while playing.

        Args:
            event: Pygame event
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                self.set_state(GameState.PAUSED)

    def handle_paused_input(self, event: pygame.event.Event) -> None:
        """Handle input while paused.

        Args:
            event: Pygame event
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_p:
                self.set_state(GameState.PLAYING)
            elif event.key == pygame.K_ESCAPE:
                self.set_state(GameState.MENU)

    def handle_game_over_input(self, event: pygame.event.Event) -> None:
        """Handle input in game over state.

        Args:
            event: Pygame event
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.reset_game()
                self.set_state(GameState.PLAYING)
            elif event.key == pygame.K_ESCAPE:
                self.set_state(GameState.MENU)

    def handle_events(self) -> None:
        """Handle all pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if self.state == GameState.MENU:
                self.handle_menu_input(event)
            elif self.state == GameState.PLAYING:
                self.handle_playing_input(event)
            elif self.state == GameState.PAUSED:
                self.handle_paused_input(event)
            elif self.state == GameState.GAME_OVER:
                self.handle_game_over_input(event)

    def handle_continuous_input(self) -> None:
        """Handle continuous key presses for movement."""
        if self.state != GameState.PLAYING:
            return

        keys = pygame.key.get_pressed()
        for side, (back_key, forward_key) in self.CONTROLS.items():
            paddle = self.paddles[side]
            if not paddle.alive:
                continue
            if keys[back_key]:
                paddle.move(-1)
            if keys[forward_key]:
                paddle.move(1)

    def lose_life(self, side: str) -> None:
        """Take a life from the player on a side, then serve again or end the game.

        Args:
            side: The side the ball went out by
        """
        paddle = self.paddles[side]
        paddle.lives -= 1
        if self.on_life_lost:
            self.on_life_lost(side, paddle.lives)

        alive = self.alive_sides()
        if len(alive) <= 1:
            self.winner = alive[0] if alive else None
            self.set_state(GameState.GAME_OVER)
        else:
            self.ball.reset()

    def update(self) -> None:
        """Update game state."""
        if self.state != GameState.PLAYING:
            return

        self.ball.move()

        # A side whose player is out is a wall
        for side in SIDES:
            if not self.paddles[side].alive:
                self.ball.bounce_off_wall(side)

        side = self.ball.side_passed()
        if side is not None:
            self.lose_life(side)
            return

        for paddle in self.paddles.values():
            if paddle.alive and self.ball.check_paddle_collision(paddle):
                break

    def set_state(self, new_state: GameState) -> None:
        """Set the game state.

        Args:
            new_state: New state to transition to
        """
        self.state = new_state
        if self.on_state_change:
            self.on_state_change(new_state)

    def draw_lives(self) -> None:
        """Draw each player's lives by their side."""
        positions = {
            "left": (20, SCREEN_HEIGHT // 2),
            "right": (SCREEN_WIDTH - 20, SCREEN_HEIGHT // 2),
            "top": (SCREEN_WIDTH // 2, 20),
            "bottom": (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20),
        }
        for side, pos in positions.items():
            text = self.small_font.render(str(self.paddles[side].lives), True, GRAY)
            self.screen.blit(text, text.get_rect(center=pos))

    def draw_field(self) -> None:
        """Draw the paddles still in play, the lives and the ball."""
        self.draw_lives()
        for paddle in self.paddles.values():
            if paddle.alive:
                paddle.draw(self.screen)
        self.ball.draw(self.screen)

    def draw_menu(self) -> None:
        """Draw the menu screen."""
        title = self.font.render("4-PLAYER PONG", True, WHITE)
        instruction = self.small_font.render("Press SPACE to start", True, GRAY)

        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT // 2))

    def draw_paused(self) -> None:
        """Draw the paused overlay."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))

        paused_text = self.font.render("PAUSED", True, WHITE)
        self.screen.blit(paused_text, (SCREEN_WIDTH // 2 - paused_text.get_width() // 2, SCREEN_HEIGHT // 3))

    def draw_game_over(self) -> None:
        """Draw the game over screen."""
        winner = f"{self.winner.capitalize()} player wins!" if self.winner else "No winner"
        winner_text = self.font.render(winner, True, WHITE)
        instruction = self.small_font.render("Press SPACE to play again", True, GRAY)

        self.screen.blit(winner_text, (SCREEN_WIDTH // 2 - winner_text.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT // 2))

    def draw(self) -> None:
        """Draw the current frame."""
        self.screen.fill(BLACK)

        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_field()
        elif self.state == GameState.PAUSED:
            self.draw_field()
            self.draw_paused()
        elif self.state == GameState.GAME_OVER:
            self.draw_lives()
            self.draw_game_over()

        pygame.display.flip()

    def run(self, max_frames: int | None = None) -> None:
        """Run the game loop.

        Args:
            max_frames: Maximum frames to run (for headless testing)
        """
        while self.running:
            self.handle_events()
            self.handle_continuous_input()
            self.update()
            self.draw()

            self.frame_count += 1
            self.clock.tick(FPS)

            if max_frames and self.frame_count >= max_frames:
                break

        pygame.quit()

    def step(self) -> dict:
        """Execute one frame (for testing/automation).

        Returns:
            Current game state as dictionary
        """
        self.handle_events()
        self.handle_continuous_input()
        self.update()
        self.draw()
        self.frame_count += 1
        self.clock.tick(FPS)

        return {
            "state": self.state.name,
            "lives": {side: paddle.lives for side, paddle in self.paddles.items()},
            "ball_pos": (self.ball.rect.centerx, self.ball.rect.centery),
            "winner": self.winner,
            "frame": self.frame_count,
        }


def main():
    """Entry point."""
    parser = argparse.ArgumentParser(description="Pong - 4-player variant")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--frames", type=int, help="Maximum frames to run (headless only)")
    args = parser.parse_args()

    game = Game(headless=args.headless)

    if args.headless and args.frames:
        game.reset_game()
        game.set_state(GameState.PLAYING)
        game.run(max_frames=args.frames)
    else:
        game.run()


if __name__ == "__main__":
    main()
