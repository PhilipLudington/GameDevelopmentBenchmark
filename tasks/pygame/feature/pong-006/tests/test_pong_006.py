"""Tests for pong-006: the P key pauses and resumes the game."""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

import pygame

from main import Game, GameState


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


class RecordingFont(pygame.font.Font):
    """A font that remembers every text it renders."""

    texts = []

    def render(self, text, *args, **kwargs):
        RecordingFont.texts.append(str(text))
        return super().render(text, *args, **kwargs)


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setattr(pygame.font, "Font", RecordingFont)
    RecordingFont.texts = []
    game = Game(headless=True)
    game.reset_game()
    game.set_state(GameState.PLAYING)
    pygame.event.clear()
    return game


def press(game, key):
    """Send one key press through the game's event handling."""
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode="", scancode=0))
    game.handle_events()


def snapshot(game):
    return (game.ball.rect.topleft, game.player1.rect.topleft, game.player2.rect.topleft)


class TestPause:
    def test_paused_state_exists(self):
        assert hasattr(GameState, "PAUSED")

    def test_p_pauses(self, game):
        press(game, pygame.K_p)
        assert game.state == GameState.PAUSED

    def test_paused_game_is_frozen(self, game):
        press(game, pygame.K_p)
        before = snapshot(game)
        for _ in range(30):
            game.update()
        assert snapshot(game) == before

    def test_p_resumes(self, game):
        press(game, pygame.K_p)
        assert game.state == GameState.PAUSED
        press(game, pygame.K_p)
        assert game.state == GameState.PLAYING

    def test_space_resumes(self, game):
        press(game, pygame.K_p)
        assert game.state == GameState.PAUSED
        press(game, pygame.K_SPACE)
        assert game.state == GameState.PLAYING

    def test_play_continues_after_resume(self, game):
        press(game, pygame.K_p)
        assert game.state == GameState.PAUSED
        press(game, pygame.K_p)
        before = game.ball.rect.topleft
        game.update()
        assert game.ball.rect.topleft != before

    def test_paused_message_drawn(self, game):
        press(game, pygame.K_p)
        RecordingFont.texts = []
        game.draw()
        assert any("PAUSED" in text.upper() for text in RecordingFont.texts), RecordingFont.texts
