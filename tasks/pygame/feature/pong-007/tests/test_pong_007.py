"""Tests for pong-007: the ball speeds up 5-10% per paddle hit, capped at 10."""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

from main import Game, GameState, BALL_SPEED, SCREEN_WIDTH

SPEED_CAP = 10
EPS = 1e-6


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


def speed(game):
    return abs(game.ball.velocity.x)


def hit(game):
    """Bounce the ball off player 1's paddle once; return its speed after."""
    ball, paddle = game.ball, game.player1
    ball.rect.left = paddle.rect.right - 5
    ball.rect.centery = paddle.rect.centery
    ball.velocity.x = -abs(ball.velocity.x)
    assert ball.check_paddle_collision(paddle)
    return speed(game)


class TestSpeedIncrease:
    def test_starts_at_normal_speed(self, game):
        assert speed(game) == pytest.approx(BALL_SPEED)

    def test_first_hit_speeds_up_5_to_10_percent(self, game):
        after = hit(game)
        assert BALL_SPEED * 1.05 - EPS <= after <= BALL_SPEED * 1.10 + EPS, after

    def test_every_hit_below_the_cap_speeds_up(self, game):
        before = speed(game)
        for _ in range(5):
            after = hit(game)
            increase = after - before
            # At least 5% of the starting speed, at most 10% of the speed before the hit
            assert BALL_SPEED * 0.05 - EPS <= increase <= before * 0.10 + EPS, (before, after)
            before = after

    def test_speed_capped_at_10(self, game):
        speeds = [hit(game) for _ in range(60)]
        assert max(speeds) <= SPEED_CAP + EPS
        assert speeds[-1] == pytest.approx(SPEED_CAP)

    def test_speed_resets_after_a_point(self, game):
        for _ in range(5):
            hit(game)
        game.ball.rect.right = -20
        game.ball.velocity.x = -abs(game.ball.velocity.x)
        game.update()
        assert game.player2.score == 1
        assert speed(game) == pytest.approx(BALL_SPEED)
        assert hit(game) <= BALL_SPEED * 1.10 + EPS
