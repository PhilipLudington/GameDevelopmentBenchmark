"""Tests for pong-005: the bounce angle depends on where the ball hits the paddle."""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

from main import Game, GameState, Ball, Paddle, BALL_SPEED, PADDLE_HEIGHT, SCREEN_HEIGHT


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


@pytest.fixture(autouse=True)
def pygame_ready():
    Game(headless=True)  # initialises pygame


def bounce(offset, incoming_vy=3):
    """Hit the left paddle `offset` pixels below its center; return the ball's new vertical speed."""
    paddle = Paddle(50, SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2)
    ball = Ball()
    ball.rect.left = paddle.rect.right - 5
    ball.rect.centery = paddle.rect.centery + offset
    ball.velocity.x = -BALL_SPEED
    ball.velocity.y = incoming_vy
    assert ball.check_paddle_collision(paddle)
    return ball.velocity.y


class TestBounceAngle:
    @pytest.mark.parametrize("incoming_vy", [-3, 0, 3])
    def test_top_hit_goes_up(self, incoming_vy):
        assert bounce(-35, incoming_vy) < 0

    @pytest.mark.parametrize("incoming_vy", [-3, 0, 3])
    def test_bottom_hit_goes_down(self, incoming_vy):
        assert bounce(35, incoming_vy) > 0

    @pytest.mark.parametrize("incoming_vy", [-3, 3])
    def test_center_hit_is_nearly_straight(self, incoming_vy):
        assert abs(bounce(0, incoming_vy)) < 1

    @pytest.mark.parametrize("incoming_vy", [-3, 3])
    def test_angle_grows_with_distance_from_center(self, incoming_vy):
        speeds = [abs(bounce(offset, incoming_vy)) for offset in (10, 20, 30, 40)]
        assert speeds == sorted(speeds) and len(set(speeds)) == len(speeds), speeds

    def test_same_distance_same_angle_either_side(self):
        assert abs(bounce(-25)) == pytest.approx(abs(bounce(25)), abs=0.5)
