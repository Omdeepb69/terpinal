try:
    import numpy as np
except ImportError:
    np = None

class ParticleBatch:
    def __init__(self, max_particles=1000):
        if np is None:
            raise ImportError("NumPy is required for ParticleBatch.")
        
        self.MAX = max_particles
        self.count = 0
        
        self.positions = np.zeros((self.MAX, 2), dtype=np.float32)
        self.prev_pos = np.zeros((self.MAX, 2), dtype=np.float32)
        self.forces = np.zeros((self.MAX, 2), dtype=np.float32)
        self.masses = np.ones(self.MAX, dtype=np.float32)
        self.radii = np.ones(self.MAX, dtype=np.float32)
        self.restitution = np.full(self.MAX, 0.5, dtype=np.float32)
        self.lifetimes = np.zeros(self.MAX, dtype=np.float32)
        self.alive = np.zeros(self.MAX, dtype=bool)

    def spawn(self, x, y, vx, vy, lifetime, radius=1.0, mass=1.0, restitution=0.5):
        if self.count >= self.MAX: return
        
        # Find first dead slot
        idx = np.argmin(self.alive)
        if self.alive[idx]: return # No room
        
        self.positions[idx] = [x, y]
        # Prev pos calculated backwards via vx, vy
        # (Assuming dt=0.01 for spawn velocity simulation)
        self.prev_pos[idx] = [x - vx * 0.01, y - vy * 0.01]
        self.forces[idx] = [0.0, 0.0]
        self.masses[idx] = mass
        self.radii[idx] = radius
        self.restitution[idx] = restitution
        self.lifetimes[idx] = lifetime
        self.alive[idx] = True
        self.count += 1
        
    def step(self, dt: float, damping=0.999):
        if self.count == 0: return
        
        mask = self.alive
        self.lifetimes[mask] -= dt
        dead = self.lifetimes <= 0
        self.alive[dead] = False
        self.count -= np.sum(dead)
        
        # Re-mask
        mask = self.alive
        if not np.any(mask): return
        
        # Verlet
        acc = self.forces[mask] / self.masses[mask][:, None]
        new_pos = self.positions[mask] + (self.positions[mask] - self.prev_pos[mask]) * damping + acc * (dt * dt)
        
        self.prev_pos[mask] = self.positions[mask].copy()
        self.positions[mask] = new_pos
        self.forces[mask] = 0.0
        
    def boundary_collide(self, world_width: float, world_height: float):
        mask = self.alive
        if not np.any(mask): return
        
        pos = self.positions[mask]
        ppos = self.prev_pos[mask]
        rad = self.radii[mask]
        rest = self.restitution[mask]
        
        # Bottom floor
        over_y = pos[:, 1] + rad > world_height
        pos[over_y, 1] = world_height - rad[over_y]
        
        vel_y = pos[over_y, 1] - ppos[over_y, 1]
        ppos[over_y, 1] = pos[over_y, 1] + vel_y * rest[over_y]
        
        # Right wall
        over_x = pos[:, 0] + rad > world_width
        pos[over_x, 0] = world_width - rad[over_x]
        vel_x = pos[over_x, 0] - ppos[over_x, 0]
        ppos[over_x, 0] = pos[over_x, 0] + vel_x * rest[over_x]
        
        self.positions[mask] = pos
        self.prev_pos[mask] = ppos
