# Ball Stuck After Scoring

## Problem Description

After a point is scored, the ball stops where it left the screen instead of resetting to the center and launching in a new direction, and the score keeps climbing until the game ends. This makes the game unplayable after the first point.

## Task

Fix the ball reset logic so the ball properly restarts after each score.

## Files

The main game file is `game/main.py`. Focus on the `Ball.reset()` method and how scoring is handled in `Game.update()`.

## Expected Behavior

After your fix:
- Each goal scores exactly one point
- Ball should reset to the center of the screen after each score
- Ball should launch toward the player who was scored on: left (negative `velocity.x`) when player 1 was scored on, right when player 2 was
- Ball velocity should be reset to initial speed: its horizontal speed is `BALL_SPEED`, even after a long rally sped the ball up

## Testing

```bash
pytest tests/ -v
```
