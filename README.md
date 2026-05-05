# Projectile Physics Game (MVP)

A small 2D projectile game built with Python and Pygame for physics class.  
You launch a ball at targets while gravity, drag, and bounce physics affect motion.

## Features

- Adjustable launch angle and speed.
- Projectile motion with gravity and drag.
- Collision response with restitution and surface friction.
- Target hit detection, scoring, and win state.
- On-screen kinetic and potential energy readout.

## Setup

1. Create and activate a virtual environment (recommended):
   - macOS/Linux:
     - `python3 -m venv .venv`
     - `source .venv/bin/activate`
2. Install dependencies:
   - `pip install -r requirements.txt`

## Run

- `python3 main.py`

## Controls

- `Up/Down`: increase/decrease launch angle
- `Left/Right`: decrease/increase launch speed
- `Space`: launch projectile
- `R`: reset game
- `Esc`: quit

## Physics Concepts Used

- **Projectile motion**: initial velocity is decomposed into horizontal and vertical components.
- **Gravity**: constant downward acceleration each frame.
- **Drag**: quadratic drag opposes velocity to simulate air resistance.
- **Collisions**:
  - Restitution controls bounce energy on impact.
  - Surface friction damps tangential velocity after impact.
- **Energy tracking**:
  - Kinetic energy: `KE = 1/2 m v^2`
  - Potential energy: `PE = m g h` (relative to ground level)
  - Displayed values help explain how energy changes with motion and collisions.

## Notes for Class Demo

- Try a high angle with medium speed to show arc-shaped motion.
- Try a low angle with high speed to show stronger drag effects and bounces.
- Point out that total mechanical energy decreases over time because drag and inelastic collisions dissipate energy.
