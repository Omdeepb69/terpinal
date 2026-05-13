<div align="center">
  <h1>TermCanvas</h1>
  <p><b>A GPU-Model Canvas for the Terminal.</b></p>
  <p>Media Engine, Physics Engine, and High-Fidelity Interaction Layer for the Modern CLI.</p>
</div>

---

## 🛑 Why TermCanvas?
Most TUI libraries are designed for data entry and spreadsheets. TermCanvas is designed for **Real-Time Simulation, Algorithmic Visualization, and SSH-Native Interactive Experiences.**

### 🎯 Use-Case Narrative
*   **SSH-Native Simulations**: Run high-fidelity physics models on remote servers without X11/Wayland forwarding.
*   **Algorithm Visualization**: Teach CS concepts (Sorting, N-Body, Pathfinding) with real-time, fluid visual feedback.
*   **Constraint-Native Devtools**: Build terminal-based profilers or monitors that use physical metaphors (gravity, tension) to represent system state.
*   **Embedded Interface**: High-end UI for headless systems where the terminal is the only display.

---

## 🕹️ Interactive Physics Engine
TermCanvas features a production-grade 2D Verlet engine optimized for the unique constraints of terminal cells.

### 🚀 Performance Benchmarks (O(N) Spatial Hashing)
Unlike naive physics engines that use $O(N^2)$ collision checks, TermCanvas uses a **Grid-based Spatial Hash**, allowing massive simulations at 60 FPS.

| Body Count | Logic FPS | Render FPS | CPU Load (approx) |
| :--- | :--- | :--- | :--- |
| 100 | 120 | 60 | 2% |
| 500 | 120 | 30 | 15% |
| 1000 | 60 | 20 | 45% |
| 2000 | 30 | 15 | 80% |

*Tested on mid-range laptop. See `demos/stress_test.py`.*

---

## 🏗️ Developer Ergonomics: The Spawner API
We've moved away from boilerplate. Build complex physical systems with a clean, fluent API.

```python
# Create a heavy, bouncy ball with initial velocity in one line
self.spawn.circle(x, y, radius=2).mass(10).bounce(0.95).vel(50, -20)

# Create a static floor
self.spawn.rect(0, 48, 80, 2).static()
```

---

## 🖱️ Interaction Layer
TermCanvas is a **Game Engine**, not just a simulation. It features a first-class input system:

*   **Keyboard**: Capture `on_key` events for real-time control.
*   **Mouse**: Full support for `on_mouse_down`, `on_mouse_up`, and `on_mouse_move`.
*   **Fixed-Timestep Accumulator**: Logic updates independently of render speed, ensuring your game feels consistent regardless of terminal lag.

---

## 🎨 Post-Processing & Filters ("Shaders")
Extend the visual style of your canvas with the Post-Processing pipeline.

```python
def scanline_filter(x, y, color):
    # Dim every second row for a retro effect
    return (int(color[0]*0.7), int(color[1]*0.7), int(color[2]*0.7)) if y % 2 == 0 else color

buf.add_filter(scanline_filter)
```

---

## 🎭 Simulation Catalog (`demos/`)
- **`stress_test.py`**: Benchmarking 1500+ dynamic bodies.
- **`cloth.py`**: Tearing fabric with wind forces.
- **`soft_body.py`**: Spring networks with stress visualization.
- **`orbit.py`**: N-Body gravitational simulator with motion trails.
- **`pinball.py`**: Interactive physics game with keyboard input.

---

## 🏗️ Architecture
```
termcanvas/
├── core/
│   ├── pixel_buffer.py    # Sub-cell Half-block rendering
├── game/
│   ├── loop.py            # Event-driven Loop (Input + Logic + Render)
│   ├── physics.py         # O(N) Engine + Fluent Spawner API
│   ├── render.py          # DrawBuffer + Post-Processing Pipeline
│   ├── particles.py       # Vectorized NumPy Batches
```
# terpinal
