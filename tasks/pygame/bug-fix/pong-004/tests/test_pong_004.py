"""Tests for pong-004: the AI paddle settles instead of jittering."""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

from main import Game, GameState, Ball, Paddle, PADDLE_HEIGHT, SCREEN_HEIGHT, SCREEN_WIDTH


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


@pytest.fixture
def setup():
    Game(headless=True)  # initialises pygame
    paddle = Paddle(SCREEN_WIDTH - 65, SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2, is_ai=True)
    ball = Ball()
    return paddle, ball


def track(paddle, ball, frames):
    """Run the AI against a still ball and return the paddle's y each frame."""
    ys = []
    for _ in range(frames):
        paddle.update_ai(ball)
        ys.append(paddle.rect.y)
    return ys


class TestNoJitter:
    @pytest.mark.parametrize("offset", [-3, -1, 0, 1, 3])
    def test_still_when_ball_is_level(self, setup, offset):
        paddle, ball = setup
        ball.rect.centery = paddle.rect.centery + offset
        start = paddle.rect.y
        assert track(paddle, ball, 30) == [start] * 30

    @pytest.mark.parametrize("offset", list(range(-30, 31, 3)))
    def test_settles_near_ball(self, setup, offset):
        paddle, ball = setup
        ball.rect.centery = paddle.rect.centery + offset
        ys = track(paddle, ball, 60)
        assert len(set(ys[-30:])) == 1, f"paddle still moving: {ys[-30:]}"

    @pytest.mark.parametrize("ball_y", [0, 5, 20, SCREEN_HEIGHT - 20, SCREEN_HEIGHT - 5, SCREEN_HEIGHT])
    def test_settles_at_screen_edges(self, setup, ball_y):
        paddle, ball = setup
        ball.rect.centery = ball_y
        ys = track(paddle, ball, 200)
        assert len(set(ys[-30:])) == 1, f"paddle still moving: {ys[-30:]}"

    def test_still_follows_a_far_ball(self, setup):
        paddle, ball = setup
        ball.rect.centery = 60
        track(paddle, ball, 200)
        assert abs(paddle.rect.centery - ball.rect.centery) <= PADDLE_HEIGHT // 2
