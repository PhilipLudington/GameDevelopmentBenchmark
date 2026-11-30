# Add Ball Speed Increase

## Problem Description

The game feels static because the ball moves at the same speed throughout. The game should become more exciting as the rally continues.

## Task

Make the ball speed increase slightly after each paddle hit.

## Files

The main game file is `game/main.py`. Focus on the `Ball` class.

## Expected Behavior

After your implementation:
Speed here is the ball's horizontal speed, `abs(ball.velocity.x)`.

- Ball should start at normal speed (`BALL_SPEED`)
- Each paddle hit should increase ball speed by 5-10%: any amount in that range is accepted
- Speed should reset to normal after a point is scored
- There should be a maximum speed cap of 10 (twice `BALL_SPEED`) to keep the game playable: the speed rises to 10 and stays there

## Testing

```bash
pytest tests/ -v
```
