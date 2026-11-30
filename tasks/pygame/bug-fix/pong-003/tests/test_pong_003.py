"""Tests for pong-003: after a point the ball is served again from the center."""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

from main import Game, GameState, BALL_SPEED, SCREEN_WIDTH, SCREEN_HEIGHT


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


@pytest.fixture
def game():
    game = Game(headless=True)
    game.reset_game()
    game.set_state(GameState.PLAYING)
    return game


def score_off(game, side):
    """Put the ball past one side of the screen and run one frame."""
    if side == "left":
        game.ball.rect.right = -20
        game.ball.velocity.x = -abs(game.ball.velocity.x)
    else:
        game.ball.rect.left = SCREEN_WIDTH + 20
        game.ball.velocity.x = abs(game.ball.velocity.x)
    game.update()


class TestServeAfterPoint:
    def test_one_point_per_goal(self, game):
        score_off(game, "left")
        for _ in range(5):
            game.update()
        assert game.player2.score == 1
        assert game.player1.score == 0

    def test_ball_back_at_center(self, game):
        score_off(game, "left")
        assert game.ball.rect.center == (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    def test_ball_moves_after_point(self, game):
        score_off(game, "right")
        start = game.ball.rect.center
        game.update()
        assert game.ball.rect.center != start

    def test_serve_toward_player1_when_player1_scored_on(self, game):
        score_off(game, "left")
        assert game.ball.velocity.x < 0

    def test_serve_toward_player2_when_player2_scored_on(self, game):
        score_off(game, "right")
        assert game.ball.velocity.x > 0

    def test_serve_at_starting_speed(self, game):
        # As if a long rally had sped the ball up
        game.ball.speed = BALL_SPEED + 4
        game.ball.velocity.x = -(BALL_SPEED + 4)
        score_off(game, "left")
        assert abs(game.ball.velocity.x) == pytest.approx(BALL_SPEED)
