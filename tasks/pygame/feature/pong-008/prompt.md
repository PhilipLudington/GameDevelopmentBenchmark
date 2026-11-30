# Add Power-ups

## Problem Description

The game needs more variety and excitement. Add power-up items that spawn during gameplay.

## Task

Implement a power-up system with at least 3 different power-up types.

## Files

The main game file is `game/main.py`.

## Expected Behavior

After your implementation:
- Power-ups should spawn randomly during gameplay: one power-up every 300 frames of play, of a random type, at a random position at least 100 pixels from the left and right edges of the screen
- Power-ups stay on the field until the ball collects them
- Collecting a power-up (ball hitting it) should activate its effect for the player the ball is moving away from: player 1 when `ball.velocity.x > 0`, player 2 otherwise
- Power-up effects should last for a limited time: 300 frames, after which the effect is undone
- At least 3 power-up types:
  - `"speed"` — Speed boost: Makes your paddle faster (its `speed` doubles)
  - `"size"` — Paddle size: Makes your paddle larger (its height grows by half, to 135, keeping its center; it still stays on screen)
  - `"slow"` — Slow ball: Slows down the ball temporarily (its velocity halves)

## Interface the tests use

- A `PowerUp` class: `PowerUp(kind, x, y)`, with `kind` (one of the type names above) and a `pygame.Rect` `rect` whose top-left is `(x, y)`
- `Game.powerups`: the list of power-ups on the field, empty when a game starts
- `Game.update_powerups()`: one frame of the power-up system (spawning, collecting and timing effects); `Game.update()` calls it once per frame of play

## Hints

- Create a PowerUp class to represent power-ups
- Track active power-ups and their remaining duration
- Render power-ups with different colors for each type

## Testing

```bash
pytest tests/ -v
```
