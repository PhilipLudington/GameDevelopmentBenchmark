"""Tests for pong-009: the main loop does no wasted work per frame.

These tests count work instead of timing it: a timing test would pass or fail with the
machine's load.
"""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

import pygame

from main import Game, GameState, FPS

FRAMES = 30


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


class CountingClock:
    """Stands in for pygame.time.Clock and records each tick."""

    def __init__(self):
        self.ticks = []

    def tick(self, framerate=0):
        self.ticks.append(framerate)
        return 1000 // FPS

    def get_fps(self):
        return float(FPS)


class Counter:
    def __init__(self):
        self.count = 0

    def wrap(self, function):
        def counted(*args, **kwargs):
            self.count += 1
            return function(*args, **kwargs)
        return counted


@pytest.fixture
def game():
    game = Game(headless=True)
    game.reset_game()
    game.set_state(GameState.PLAYING)
    game.clock = CountingClock()
    return game


class TestFrameLimiting:
    def test_each_step_ticks_the_clock_once_at_fps(self, game):
        for _ in range(FRAMES):
            game.step()
        assert game.clock.ticks == [FPS] * FRAMES

    def test_run_ticks_the_clock_once_per_frame(self, game):
        game.run(max_frames=FRAMES)
        assert game.clock.ticks == [FPS] * FRAMES

    def test_no_busy_wait(self, game, monkeypatch):
        counter = Counter()
        monkeypatch.setattr(pygame.time, "get_ticks", counter.wrap(pygame.time.get_ticks))
        for _ in range(FRAMES):
            game.step()
        assert counter.count <= FRAMES, f"{counter.count} clock reads in {FRAMES} frames"


class TestWorkPerFrame:
    def test_one_display_update_per_frame(self, game, monkeypatch):
        counter = Counter()
        monkeypatch.setattr(pygame.display, "flip", counter.wrap(pygame.display.flip))
        monkeypatch.setattr(pygame.display, "update", counter.wrap(pygame.display.update))
        for _ in range(FRAMES):
            game.step()
        assert counter.count == FRAMES

    @pytest.mark.parametrize("state", [GameState.PLAYING, GameState.MENU])
    def test_no_fonts_built_per_frame(self, game, monkeypatch, state):
        created = []

        class CountingFont(pygame.font.Font):
            def __init__(self, *args, **kwargs):
                created.append(args)
                super().__init__(*args, **kwargs)

        monkeypatch.setattr(pygame.font, "Font", CountingFont)
        game.set_state(state)
        for _ in range(FRAMES):
            game.draw()
        assert created == [], f"{len(created)} fonts built in {FRAMES} frames"


class TestGameplayUnchanged:
    def test_ball_still_moves(self, game):
        start = game.ball.rect.center
        for _ in range(5):
            game.step()
        assert game.ball.rect.center != start

    def test_scores_still_drawn(self, game):
        game.player1.score = 2
        game.draw()
