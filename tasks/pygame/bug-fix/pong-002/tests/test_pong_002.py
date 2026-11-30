"""Tests for pong-002: each player's score is drawn on their own side."""

import os
import sys

import pytest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

game_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(game_dir, "game"))

import pygame

from main import Game, GameState, SCREEN_WIDTH


class TestBasic:
    """Basic tests to verify the game works."""

    def test_game_imports(self):
        assert Game is not None

    def test_game_initializes(self):
        game = Game(headless=True)
        assert game.state == GameState.MENU


class RecordingFont(pygame.font.Font):
    """A font that remembers the text of every surface it renders."""

    texts = {}

    def render(self, text, *args, **kwargs):
        surface = super().render(text, *args, **kwargs)
        RecordingFont.texts[id(surface)] = (str(text), surface)
        return surface


class RecordingScreen(pygame.Surface):
    """A screen-sized surface that records where each surface is blitted."""

    def __init__(self, size):
        super().__init__(size)
        self.blits = []

    def blit(self, source, dest, *args, **kwargs):
        self.blits.append((source, dest))
        return super().blit(source, dest, *args, **kwargs)


def drawn_x(game, text):
    """The left x of each blit of a surface rendered from `text`."""
    xs = []
    for source, dest in game.screen.blits:
        entry = RecordingFont.texts.get(id(source))
        if entry and entry[1] is source and entry[0] == text:
            xs.append(dest[0])
    return xs


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setattr(pygame.font, "Font", RecordingFont)
    RecordingFont.texts = {}
    game = Game(headless=True)
    game.screen = RecordingScreen(game.screen.get_size())
    game.set_state(GameState.PLAYING)
    return game


class TestScoreSides:
    """Player 1's score is on the left half, player 2's on the right half."""

    def test_player1_score_on_left(self, game):
        game.player1.score = 3
        game.player2.score = 7
        game.draw()
        xs = drawn_x(game, "3")
        assert xs, "player 1's score was not drawn"
        assert all(x < SCREEN_WIDTH // 2 for x in xs)

    def test_player2_score_on_right(self, game):
        game.player1.score = 3
        game.player2.score = 7
        game.draw()
        xs = drawn_x(game, "7")
        assert xs, "player 2's score was not drawn"
        assert all(x >= SCREEN_WIDTH // 2 for x in xs)

    def test_scores_follow_points(self, game):
        game.player1.score = 4
        game.player2.score = 9
        game.draw()
        assert all(x < SCREEN_WIDTH // 2 for x in drawn_x(game, "4"))
        assert drawn_x(game, "4")

        game.screen.blits.clear()
        game.player1.score = 10
        game.draw()
        assert drawn_x(game, "10")
        assert all(x < SCREEN_WIDTH // 2 for x in drawn_x(game, "10"))
        assert all(x >= SCREEN_WIDTH // 2 for x in drawn_x(game, "9"))
