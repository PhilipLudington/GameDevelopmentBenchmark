"""Tests for pong-010: the 4-player variant."""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

import pygame

from main import Game, GameState, SCREEN_HEIGHT, SCREEN_WIDTH

SIDES = ("left", "right", "top", "bottom")
LIVES = 3


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


class Pressed:
    """Stands in for pygame.key.get_pressed(): only the given keys are down."""

    def __init__(self, *keys):
        self.keys = set(keys)

    def __getitem__(self, key):
        return key in self.keys


@pytest.fixture
def game():
    game = Game(headless=True)
    game.reset_game()
    game.set_state(GameState.PLAYING)
    return game


def hold(game, monkeypatch, key, frames=5):
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: Pressed(key))
    for _ in range(frames):
        game.handle_continuous_input()


class TestLayout:
    def test_four_paddles(self, game):
        assert set(game.paddles) == set(SIDES)

    def test_paddles_on_their_sides(self, game):
        p = game.paddles
        assert p["left"].rect.centerx < SCREEN_WIDTH // 4
        assert p["right"].rect.centerx > 3 * SCREEN_WIDTH // 4
        assert p["top"].rect.centery < SCREEN_HEIGHT // 4
        assert p["bottom"].rect.centery > 3 * SCREEN_HEIGHT // 4

    def test_side_paddles_upright_and_end_paddles_flat(self, game):
        p = game.paddles
        for side in ("left", "right"):
            assert p[side].rect.height > p[side].rect.width
        for side in ("top", "bottom"):
            assert p[side].rect.width > p[side].rect.height

    def test_everyone_starts_with_three_lives(self, game):
        assert all(game.paddles[side].lives == LIVES for side in SIDES)


class TestControls:
    @pytest.mark.parametrize("side,key,axis,sign", [
        ("left", pygame.K_w, "y", -1),
        ("left", pygame.K_s, "y", 1),
        ("right", pygame.K_UP, "y", -1),
        ("right", pygame.K_DOWN, "y", 1),
        ("top", pygame.K_q, "x", -1),
        ("top", pygame.K_e, "x", 1),
        ("bottom", pygame.K_z, "x", -1),
        ("bottom", pygame.K_c, "x", 1),
    ])
    def test_key_moves_its_paddle(self, game, monkeypatch, side, key, axis, sign):
        before = {s: game.paddles[s].rect.topleft for s in SIDES}
        hold(game, monkeypatch, key)
        moved = getattr(game.paddles[side].rect, axis) - getattr(pygame.Rect(before[side], (1, 1)), axis)
        assert moved * sign > 0
        for other in SIDES:
            if other != side:
                assert game.paddles[other].rect.topleft == before[other], other

    def test_paddles_stay_on_screen(self, game, monkeypatch):
        for key in (pygame.K_w, pygame.K_DOWN, pygame.K_q, pygame.K_c):
            hold(game, monkeypatch, key, frames=200)
        screen = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        for side in SIDES:
            assert screen.contains(game.paddles[side].rect), side


def aim_at(game, side, offset=8):
    """Put the ball just overlapping the field face of a side's paddle, moving into it."""
    ball, paddle = game.ball, game.paddles[side].rect
    if side == "left":
        ball.rect.center = (paddle.right + ball.rect.width // 2 - offset, paddle.centery)
        ball.velocity.x, ball.velocity.y = -5, 1
    elif side == "right":
        ball.rect.center = (paddle.left - ball.rect.width // 2 + offset, paddle.centery)
        ball.velocity.x, ball.velocity.y = 5, 1
    elif side == "top":
        ball.rect.center = (paddle.centerx, paddle.bottom + ball.rect.height // 2 - offset)
        ball.velocity.x, ball.velocity.y = 1, -5
    else:
        ball.rect.center = (paddle.centerx, paddle.top - ball.rect.height // 2 + offset)
        ball.velocity.x, ball.velocity.y = 1, 5


class TestBounces:
    @pytest.mark.parametrize("side", SIDES)
    def test_ball_bounces_off_each_paddle(self, game, side):
        aim_at(game, side)
        game.update()
        ball, paddle = game.ball, game.paddles[side].rect
        assert not ball.rect.colliderect(paddle)
        if side == "left":
            assert ball.velocity.x > 0
        elif side == "right":
            assert ball.velocity.x < 0
        elif side == "top":
            assert ball.velocity.y > 0
        else:
            assert ball.velocity.y < 0
        assert all(game.paddles[s].lives == LIVES for s in SIDES)


def send_out(game, side):
    """Put the ball past a side's edge, moving away from the field, and run one frame."""
    ball = game.ball
    if side == "left":
        ball.rect.midright = (-20, SCREEN_HEIGHT // 2)
        ball.velocity.x, ball.velocity.y = -5, 0
    elif side == "right":
        ball.rect.midleft = (SCREEN_WIDTH + 20, SCREEN_HEIGHT // 2)
        ball.velocity.x, ball.velocity.y = 5, 0
    elif side == "top":
        ball.rect.midbottom = (SCREEN_WIDTH // 2, -20)
        ball.velocity.x, ball.velocity.y = 0, -5
    else:
        ball.rect.midtop = (SCREEN_WIDTH // 2, SCREEN_HEIGHT + 20)
        ball.velocity.x, ball.velocity.y = 0, 5
    game.update()


class TestLives:
    @pytest.mark.parametrize("side", SIDES)
    def test_missing_the_ball_costs_a_life(self, game, side):
        send_out(game, side)
        assert game.paddles[side].lives == LIVES - 1
        for other in SIDES:
            if other != side:
                assert game.paddles[other].lives == LIVES

    def test_ball_served_from_center_after_a_life_lost(self, game):
        send_out(game, "top")
        assert game.ball.rect.center == (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        assert game.state == GameState.PLAYING

    def test_side_of_a_player_who_is_out_is_a_wall(self, game):
        game.paddles["top"].lives = 0
        ball = game.ball
        ball.rect.midtop = (SCREEN_WIDTH // 4, 2)
        ball.velocity.x, ball.velocity.y = 1, -5
        for _ in range(3):
            game.update()
        assert ball.velocity.y > 0
        assert ball.rect.top >= 0
        assert game.paddles["top"].lives == 0
        assert game.state == GameState.PLAYING


class TestWinning:
    def test_last_player_standing_wins(self, game):
        game.paddles["top"].lives = 0
        game.paddles["bottom"].lives = 0
        game.paddles["left"].lives = 1
        send_out(game, "left")
        assert game.state == GameState.GAME_OVER
        assert game.winner == "right"

    def test_game_goes_on_while_two_remain(self, game):
        game.paddles["top"].lives = 0
        game.paddles["left"].lives = 1
        send_out(game, "left")
        assert game.state == GameState.PLAYING
        assert game.winner is None

    def test_draws_in_every_state(self, game):
        game.draw()
        game.paddles["top"].lives = 0
        game.paddles["bottom"].lives = 0
        game.paddles["left"].lives = 1
        send_out(game, "left")
        game.draw()
