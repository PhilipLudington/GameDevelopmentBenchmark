# Create 4-Player Variant

## Problem Description

Create an exciting 4-player variant of Pong where paddles are on all four sides of the screen.

## Task

Transform the standard 2-player Pong into a 4-player game.

## Files

The main game file is `game/main.py`.

## Expected Behavior

After your implementation:
- 4 paddles: top, bottom, left, and right sides of screen
- Player 1: Left paddle (W/S keys)
- Player 2: Right paddle (Up/Down arrows)
- Player 3: Top paddle (Q moves left, E moves right)
- Player 4: Bottom paddle (Z moves left, C moves right)
- Paddles stay on screen
- Ball bounces off all paddles
- Each player starts with 3 lives
- Players lose a life when ball passes their paddle and leaves the screen by their side; the ball is then served again from the center
- A player with no lives left is out: their paddle is gone and their side becomes a wall the ball bounces off
- Last player standing wins

## Interface the tests use

- `Game.paddles`: a dict from `"left"`, `"right"`, `"top"` and `"bottom"` to that side's paddle; each paddle has a `pygame.Rect` `rect` (upright on the left and right, flat on the top and bottom) and `lives`
- `Game.winner`: `None` while the game is on; when one player is left, the game goes to `GameState.GAME_OVER` and `winner` is that player's side name
- `Game.ball` keeps its `rect` and `velocity`, and `Game.update()` runs one frame of play
- `Game.handle_continuous_input()` keeps reading the held keys from `pygame.key.get_pressed()` and moves every player's paddle

## Hints

- You'll need to modify the Paddle class for horizontal paddles
- Update collision detection for all four sides
- Add life/score tracking for each player
- Consider the ball angle when hitting horizontal vs vertical paddles

## Testing

```bash
pytest tests/ -v
```
