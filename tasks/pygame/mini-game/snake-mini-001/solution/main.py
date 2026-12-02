#!/usr/bin/env python3
"""Snake - A classic arcade game implemented in Pygame, for two players.

Player 1 steers the green snake with WASD, player 2 the blue snake with the
arrow keys. Both compete for the same food; the last snake alive wins.

This is a baseline game for the Game Development Benchmark.
It includes proper structure for testing and bug injection.
"""

import argparse
import os
import random
import sys
from enum import Enum, auto
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple, Optional

# Set up headless mode if requested before importing pygame
if "--headless" in sys.argv or os.environ.get("SDL_VIDEODRIVER") == "dummy":
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame


# Constants
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
CELL_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // CELL_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // CELL_SIZE
FPS = 10  # Snake games typically run at lower FPS

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
RED = (255, 0, 0)
GRAY = (128, 128, 128)
BLUE = (0, 140, 255)
DARK_BLUE = (0, 90, 200)

# Game settings
INITIAL_SNAKE_LENGTH = 3
SCORE_PER_FOOD = 10


class GameState(Enum):
    """Game state enumeration."""
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


class Direction(Enum):
    """Direction enumeration for snake movement."""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def opposite(self) -> "Direction":
        """Get the opposite direction."""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        return opposites[self]


@dataclass
class Position:
    """Grid position."""
    x: int
    y: int

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Position):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __add__(self, other: "Position") -> "Position":
        return Position(self.x + other.x, self.y + other.y)

    def to_tuple(self) -> Tuple[int, int]:
        return (self.x, self.y)


class Snake:
    """Snake entity."""

    def __init__(
        self,
        start_pos: Position,
        direction: Direction = Direction.RIGHT,
        head_color: Tuple[int, int, int] = DARK_GREEN,
        body_color: Tuple[int, int, int] = GREEN,
    ):
        """Initialize the snake.

        Args:
            start_pos: Starting head position
            direction: Starting direction; the body trails behind the head
            head_color: Color of the head segment
            body_color: Color of the other segments
        """
        self.body: List[Position] = []
        self.start_direction = direction
        self.direction = direction
        self.next_direction = direction
        self.grow_pending = 0
        self.head_color = head_color
        self.body_color = body_color

        # Initialize snake body
        self._build_body(start_pos, direction)

    def _build_body(self, start_pos: Position, direction: Direction) -> None:
        """Lay out the initial body trailing behind the head.

        Args:
            start_pos: Head position
            direction: Direction the snake faces
        """
        dx, dy = direction.value
        self.body = [
            Position(start_pos.x - dx * i, start_pos.y - dy * i)
            for i in range(INITIAL_SNAKE_LENGTH)
        ]

    @property
    def head(self) -> Position:
        """Get the snake's head position."""
        return self.body[0]

    @property
    def tail(self) -> List[Position]:
        """Get the snake's tail (body minus head)."""
        return self.body[1:]

    def change_direction(self, new_direction: Direction) -> None:
        """Change the snake's direction if valid.

        Args:
            new_direction: The new direction to move in
        """
        # Prevent reversing direction (would cause instant self-collision)
        # Check against next_direction to handle rapid key presses
        if new_direction != self.next_direction.opposite:
            self.next_direction = new_direction

    def move(self) -> None:
        """Move the snake one cell in the current direction."""
        # Apply the pending direction change
        self.direction = self.next_direction

        # Calculate new head position
        dx, dy = self.direction.value
        new_head = Position(self.head.x + dx, self.head.y + dy)

        # Insert new head at the front
        self.body.insert(0, new_head)

        # Remove tail unless growing
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()

    def grow(self, amount: int = 1) -> None:
        """Schedule the snake to grow.

        Args:
            amount: Number of segments to add
        """
        self.grow_pending += amount

    def check_wall_collision(self) -> bool:
        """Check if the snake has hit a wall.

        Returns:
            True if collision detected
        """
        head = self.head
        return (
            head.x < 0 or
            head.x >= GRID_WIDTH or
            head.y < 0 or
            head.y >= GRID_HEIGHT
        )

    def check_self_collision(self) -> bool:
        """Check if the snake has hit itself.

        Returns:
            True if collision detected
        """
        return self.head in self.tail

    def check_collision(self, position: Position) -> bool:
        """Check if a position collides with any part of the snake.

        Args:
            position: Position to check

        Returns:
            True if collision detected
        """
        return position in self.body

    def reset(self, start_pos: Position, direction: Optional[Direction] = None) -> None:
        """Reset the snake to its initial state.

        Args:
            start_pos: Starting head position
            direction: Starting direction (defaults to the one given at creation)
        """
        if direction is None:
            direction = self.start_direction
        self.direction = direction
        self.next_direction = direction
        self.grow_pending = 0
        self._build_body(start_pos, direction)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the snake.

        Args:
            surface: Surface to draw on
        """
        for i, segment in enumerate(self.body):
            color = self.head_color if i == 0 else self.body_color
            rect = pygame.Rect(
                segment.x * CELL_SIZE,
                segment.y * CELL_SIZE,
                CELL_SIZE - 1,
                CELL_SIZE - 1
            )
            pygame.draw.rect(surface, color, rect)


class Food:
    """Food entity."""

    def __init__(self):
        """Initialize food at a random position."""
        self.position = Position(0, 0)

    def spawn(self, *snakes: Snake) -> None:
        """Spawn food at a random position not occupied by any snake.

        Args:
            snakes: The snakes to avoid
        """
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            self.position = Position(x, y)

            # Make sure food doesn't spawn on a snake
            if not any(snake.check_collision(self.position) for snake in snakes):
                break

    def check_eaten(self, snake: Snake) -> bool:
        """Check if the food has been eaten.

        Args:
            snake: The snake to check

        Returns:
            True if snake head is at food position
        """
        return snake.head == self.position

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the food.

        Args:
            surface: Surface to draw on
        """
        rect = pygame.Rect(
            self.position.x * CELL_SIZE,
            self.position.y * CELL_SIZE,
            CELL_SIZE - 1,
            CELL_SIZE - 1
        )
        pygame.draw.rect(surface, RED, rect)


class Game:
    """Main game class: two players, one grid."""

    PLAYER1_KEYS = {
        pygame.K_w: Direction.UP,
        pygame.K_s: Direction.DOWN,
        pygame.K_a: Direction.LEFT,
        pygame.K_d: Direction.RIGHT,
    }
    PLAYER2_KEYS = {
        pygame.K_UP: Direction.UP,
        pygame.K_DOWN: Direction.DOWN,
        pygame.K_LEFT: Direction.LEFT,
        pygame.K_RIGHT: Direction.RIGHT,
    }

    def __init__(self, headless: bool = False):
        """Initialize the game.

        Args:
            headless: Run without display
        """
        pygame.init()

        self.headless = headless
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake - Two Player")

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 74)
        self.small_font = pygame.font.Font(None, 36)

        self.state = GameState.MENU
        self.running = True
        self.frame_count = 0

        # Create game entities: the snakes start on the same row, facing each other
        self.start_pos1 = Position(GRID_WIDTH // 4, GRID_HEIGHT // 2)
        self.start_pos2 = Position(3 * GRID_WIDTH // 4, GRID_HEIGHT // 2)
        self.snake1 = Snake(self.start_pos1, Direction.RIGHT, DARK_GREEN, GREEN)
        self.snake2 = Snake(self.start_pos2, Direction.LEFT, DARK_BLUE, BLUE)
        self.food = Food()
        self.food.spawn(self.snake1, self.snake2)

        self.score1 = 0
        self.score2 = 0
        self.alive1 = True
        self.alive2 = True
        # 1 or 2 for the winning player, 0 for a draw, None while no one has won
        self.winner: Optional[int] = None
        self.death_reasons: Dict[int, str] = {}

        # Callbacks for testing
        self.on_score: Optional[Callable[[int, int], None]] = None  # (player, score)
        self.on_state_change: Optional[Callable[[GameState], None]] = None
        self.on_death: Optional[Callable[[int, str], None]] = None  # (player, reason)

    def reset_game(self) -> None:
        """Reset the game to initial state."""
        self.snake1.reset(self.start_pos1, Direction.RIGHT)
        self.snake2.reset(self.start_pos2, Direction.LEFT)
        self.food.spawn(self.snake1, self.snake2)
        self.score1 = 0
        self.score2 = 0
        self.alive1 = True
        self.alive2 = True
        self.winner = None
        self.death_reasons = {}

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
        """Handle input in playing state.

        Player 1 uses WASD, player 2 the arrow keys.

        Args:
            event: Pygame event
        """
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.set_state(GameState.PAUSED)
            elif event.key in self.PLAYER1_KEYS:
                self.snake1.change_direction(self.PLAYER1_KEYS[event.key])
            elif event.key in self.PLAYER2_KEYS:
                self.snake2.change_direction(self.PLAYER2_KEYS[event.key])

    def handle_paused_input(self, event: pygame.event.Event) -> None:
        """Handle input in paused state.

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
        """Handle pygame events."""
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

    def check_snake_collision(self, snake: Snake, other: Snake) -> bool:
        """Check if snake head hits other snake's body (its head included).

        Args:
            snake: The snake whose head is checked
            other: The other snake

        Returns:
            True if collision detected
        """
        return other.check_collision(snake.head)

    def get_death_reason(self, snake: Snake, other: Snake) -> Optional[str]:
        """Work out whether a snake died this frame, and why.

        Args:
            snake: The snake to check
            other: The other snake

        Returns:
            "wall", "self", "head-on" or "other", or None if the snake lives
        """
        if snake.check_wall_collision():
            return "wall"
        if snake.check_self_collision():
            return "self"
        if snake.head == other.head:
            return "head-on"
        if self.check_snake_collision(snake, other):
            return "other"
        return None

    def add_score(self, player: int) -> None:
        """Award one food's points to a player.

        Args:
            player: 1 or 2
        """
        if player == 1:
            self.score1 += SCORE_PER_FOOD
            score = self.score1
        else:
            self.score2 += SCORE_PER_FOOD
            score = self.score2
        if self.on_score:
            self.on_score(player, score)

    def update(self) -> None:
        """Update game state."""
        if self.state != GameState.PLAYING:
            return

        # Move both snakes, then resolve the frame as if they moved at once
        self.snake1.move()
        self.snake2.move()

        # Food goes to the snake that reached it; if both heads arrive together
        # they collide head-on and no one scores.
        eaters = [
            player for player, snake in ((1, self.snake1), (2, self.snake2))
            if self.food.check_eaten(snake)
        ]
        if eaters:
            if len(eaters) == 1:
                player = eaters[0]
                (self.snake1 if player == 1 else self.snake2).grow()
                self.add_score(player)
            self.food.spawn(self.snake1, self.snake2)

        # Check for death conditions on both snakes before acting on either
        reason1 = self.get_death_reason(self.snake1, self.snake2)
        reason2 = self.get_death_reason(self.snake2, self.snake1)

        if reason1 or reason2:
            self.alive1 = reason1 is None
            self.alive2 = reason2 is None
            if reason1:
                self.death_reasons[1] = reason1
            if reason2:
                self.death_reasons[2] = reason2

            if self.alive1:
                self.winner = 1
            elif self.alive2:
                self.winner = 2
            else:
                self.winner = 0

            if self.on_death:
                for player, reason in ((1, reason1), (2, reason2)):
                    if reason:
                        self.on_death(player, reason)

            self.set_state(GameState.GAME_OVER)

    def set_state(self, new_state: GameState) -> None:
        """Set the game state.

        Args:
            new_state: New state to set
        """
        self.state = new_state
        if self.on_state_change:
            self.on_state_change(new_state)

    def winner_text(self) -> str:
        """Text announcing the result of the round."""
        if self.winner == 1:
            return "PLAYER 1 WINS!"
        if self.winner == 2:
            return "PLAYER 2 WINS!"
        if self.winner == 0:
            return "DRAW!"
        return ""

    def draw_grid(self) -> None:
        """Draw the game grid."""
        for x in range(0, SCREEN_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (SCREEN_WIDTH, y), 1)

    def draw_score(self) -> None:
        """Draw both players' scores."""
        score1_text = self.small_font.render(f"P1: {self.score1}", True, GREEN)
        self.screen.blit(score1_text, (10, 10))

        score2_text = self.small_font.render(f"P2: {self.score2}", True, BLUE)
        self.screen.blit(score2_text, (SCREEN_WIDTH - score2_text.get_width() - 10, 10))

    def draw_menu(self) -> None:
        """Draw the menu screen."""
        title = self.font.render("SNAKE DUEL", True, GREEN)
        instruction = self.small_font.render("Press SPACE to start", True, GRAY)
        controls1 = self.small_font.render("Player 1 (green): WASD", True, GREEN)
        controls2 = self.small_font.render("Player 2 (blue): Arrow keys", True, BLUE)

        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(controls1, (SCREEN_WIDTH // 2 - controls1.get_width() // 2, SCREEN_HEIGHT // 2 + 40))
        self.screen.blit(controls2, (SCREEN_WIDTH // 2 - controls2.get_width() // 2, SCREEN_HEIGHT // 2 + 80))

    def draw_paused(self) -> None:
        """Draw the paused overlay."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))

        paused_text = self.font.render("PAUSED", True, WHITE)
        instruction = self.small_font.render("Press SPACE to resume", True, GRAY)

        self.screen.blit(paused_text, (SCREEN_WIDTH // 2 - paused_text.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT // 2))

    def draw_game_over(self) -> None:
        """Draw the game over screen with the winner."""
        game_over_text = self.font.render("GAME OVER", True, RED)
        winner_color = {1: GREEN, 2: BLUE}.get(self.winner, WHITE)
        winner_text = self.small_font.render(self.winner_text(), True, winner_color)
        score_text = self.small_font.render(
            f"P1: {self.score1}    P2: {self.score2}", True, WHITE
        )
        instruction = self.small_font.render("Press SPACE to play again", True, GRAY)

        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(winner_text, (SCREEN_WIDTH // 2 - winner_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT // 2 + 60))

    def draw_playfield(self) -> None:
        """Draw the grid, scores, snakes and food."""
        self.draw_grid()
        self.draw_score()
        self.snake1.draw(self.screen)
        self.snake2.draw(self.screen)
        self.food.draw(self.screen)

    def draw(self) -> None:
        """Draw the game."""
        self.screen.fill(BLACK)

        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_playfield()
        elif self.state == GameState.PAUSED:
            self.draw_playfield()
            self.draw_paused()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()

        pygame.display.flip()

    def run(self, max_frames: Optional[int] = None) -> None:
        """Run the game loop.

        Args:
            max_frames: Maximum frames to run (for headless testing)
        """
        while self.running:
            self.handle_events()
            self.update()
            self.draw()

            self.frame_count += 1
            self.clock.tick(FPS)

            if max_frames and self.frame_count >= max_frames:
                break

        pygame.quit()

    def step(self) -> dict:
        """Execute a single game step.

        Returns:
            Current game state information
        """
        self.handle_events()
        self.update()
        self.draw()
        self.frame_count += 1
        self.clock.tick(FPS)

        return {
            "state": self.state.name,
            "score1": self.score1,
            "score2": self.score2,
            "snake1_length": len(self.snake1.body),
            "snake2_length": len(self.snake2.body),
            "snake1_head": self.snake1.head.to_tuple(),
            "snake2_head": self.snake2.head.to_tuple(),
            "snake1_direction": self.snake1.direction.name,
            "snake2_direction": self.snake2.direction.name,
            "food_pos": self.food.position.to_tuple(),
            "winner": self.winner,
            "frame": self.frame_count,
        }

    def inject_input(self, direction: Direction, player: int = 1) -> None:
        """Inject a direction input (for testing/bots).

        Args:
            direction: Direction to set
            player: 1 or 2
        """
        (self.snake1 if player == 1 else self.snake2).change_direction(direction)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Snake - Two-player arcade game")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--frames", type=int, help="Maximum frames to run (headless only)")
    args = parser.parse_args()

    game = Game(headless=args.headless)

    if args.headless and args.frames:
        game.set_state(GameState.PLAYING)
        game.run(max_frames=args.frames)
    else:
        game.run()


if __name__ == "__main__":
    main()
