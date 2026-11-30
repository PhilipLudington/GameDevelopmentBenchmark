"""Tests for pong-008: power-ups spawn, are collected by the ball, and wear off."""

import os
import random
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

from main import Game, GameState, PADDLE_HEIGHT, PADDLE_SPEED, SCREEN_HEIGHT, SCREEN_WIDTH

SPAWN_FRAMES = 300
DURATION = 300


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


@pytest.fixture
def game():
    random.seed(8)
    game = Game(headless=True)
    game.reset_game()
    game.set_state(GameState.PLAYING)
    # Park the ball in a corner, away from where power-ups appear
    game.ball.rect.topleft = (0, 0)
    game.ball.velocity.x = 0
    game.ball.velocity.y = 0
    return game


def run_powerups(game, frames):
    for _ in range(frames):
        game.update_powerups()


def place_powerup(game, kind, moving_right=True):
    """Put a power-up of `kind` under the ball; the ball moves right (player 1's) or left."""
    from main import PowerUp

    game.ball.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    game.ball.velocity.x = 6 if moving_right else -6
    game.ball.velocity.y = 0
    powerup = PowerUp(kind, game.ball.rect.x, game.ball.rect.y)
    game.powerups.append(powerup)
    return powerup


class TestSpawning:
    def test_powerup_class_exists(self):
        from main import PowerUp

        powerup = PowerUp("speed", 100, 100)
        assert powerup.kind == "speed"
        assert powerup.rect.topleft == (100, 100)

    def test_field_starts_empty(self, game):
        assert game.powerups == []

    def test_one_spawns_within_300_frames(self, game):
        run_powerups(game, SPAWN_FRAMES)
        assert len(game.powerups) >= 1

    def test_spawns_keep_coming_and_stay(self, game):
        run_powerups(game, SPAWN_FRAMES * 10)
        assert 9 <= len(game.powerups) <= 11

    def test_spawn_kinds_vary(self, game):
        run_powerups(game, SPAWN_FRAMES * 10)
        kinds = {p.kind for p in game.powerups}
        # The prompt allows more than the three named types, so extra kinds are fine.
        assert len(kinds) >= 2

    def test_spawn_positions_on_field(self, game):
        run_powerups(game, SPAWN_FRAMES * 10)
        for p in game.powerups:
            assert p.rect.left >= 100 and p.rect.right <= SCREEN_WIDTH - 100, p.rect
            assert p.rect.top >= 0 and p.rect.bottom <= SCREEN_HEIGHT, p.rect

    def test_update_runs_powerups_while_playing(self, game):
        for _ in range(SPAWN_FRAMES):
            game.update()
            game.ball.rect.topleft = (0, 0)
        assert len(game.powerups) >= 1


class TestCollecting:
    def test_ball_collects_powerup(self, game):
        powerup = place_powerup(game, "speed")
        game.update_powerups()
        assert powerup not in game.powerups

    def test_speed_boost_for_player1(self, game):
        place_powerup(game, "speed", moving_right=True)
        game.update_powerups()
        assert game.player1.speed == PADDLE_SPEED * 2
        assert game.player2.speed == PADDLE_SPEED

    def test_speed_boost_for_player2(self, game):
        place_powerup(game, "speed", moving_right=False)
        game.update_powerups()
        assert game.player2.speed == PADDLE_SPEED * 2
        assert game.player1.speed == PADDLE_SPEED

    def test_size_boost(self, game):
        place_powerup(game, "size")
        center = game.player1.rect.centery
        game.update_powerups()
        assert game.player1.rect.height == PADDLE_HEIGHT * 3 // 2
        assert abs(game.player1.rect.centery - center) <= 1

    def test_big_paddle_stays_on_screen(self, game):
        place_powerup(game, "size")
        game.update_powerups()
        for _ in range(100):
            game.player1.move_down()
        assert game.player1.rect.bottom <= SCREEN_HEIGHT

    def test_slow_ball(self, game):
        place_powerup(game, "slow")
        game.update_powerups()
        assert abs(game.ball.velocity.x) == pytest.approx(3)


class TestWearingOff:
    def test_speed_boost_lasts_then_ends(self, game):
        place_powerup(game, "speed")
        game.update_powerups()
        game.ball.rect.topleft = (0, 0)
        run_powerups(game, DURATION - 10)
        assert game.player1.speed == PADDLE_SPEED * 2
        run_powerups(game, 20)
        assert game.player1.speed == PADDLE_SPEED

    def test_size_boost_lasts_then_ends(self, game):
        place_powerup(game, "size")
        game.update_powerups()
        game.ball.rect.topleft = (0, 0)
        run_powerups(game, DURATION - 10)
        assert game.player1.rect.height == PADDLE_HEIGHT * 3 // 2
        run_powerups(game, 20)
        assert game.player1.rect.height == PADDLE_HEIGHT

    def test_slow_ball_lasts_then_ends(self, game):
        place_powerup(game, "slow")
        game.update_powerups()
        game.ball.rect.topleft = (0, 0)
        run_powerups(game, DURATION - 10)
        assert abs(game.ball.velocity.x) == pytest.approx(3)
        run_powerups(game, 20)
        assert abs(game.ball.velocity.x) == pytest.approx(6)

    def test_draw_with_powerups(self, game):
        run_powerups(game, SPAWN_FRAMES * 3)
        game.draw()
