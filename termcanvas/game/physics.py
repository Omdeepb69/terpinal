import math
from typing import List, Tuple, Dict, Set, Optional

class Body:
    def __init__(self, x: float, y: float, w=0, h=0, radius=0, mass=1.0, restitution=0.8, friction=0.1, static=False):
        self.position = [x, y]
        self.position_prev = [x, y]
        self.acceleration = [0.0, 0.0]
        self.w = w
        self.h = h
        self.radius = radius
        self.mass = mass
        self.restitution = restitution
        self.friction = friction
        self.static = static
        self.type = "circle" if radius > 0 else "aabb"
        
        # Stability / Sleep system
        self.is_sleeping = False
        self._sleep_timer = 0
        self._sleep_threshold = 0.4
        self._sleep_frames = 10
        
        # User metadata
        self.metadata = {}
        
    def get(self) -> 'Body':
        """Compatibility method so .get() can be called on both Body and BodyProxy."""
        return self

    @classmethod
    def circle(cls, x, y, radius, mass=1.0, restitution=0.8, friction=0.1, static=False):
        return cls(x, y, radius=radius, mass=mass, restitution=restitution, friction=friction, static=static)

    @classmethod
    def rect(cls, x, y, w, h, mass=1.0, restitution=0.8, friction=0.1, static=False):
        return cls(x, y, w=w, h=h, mass=mass, restitution=restitution, friction=friction, static=static)

    @classmethod
    def point(cls, x, y, mass=1.0, static=False):
        return cls(x, y, mass=mass, static=static)

    @property
    def velocity(self) -> Tuple[float, float]:
        return (self.position[0] - self.position_prev[0], self.position[1] - self.position_prev[1])
        
    def set_velocity(self, vx: float, vy: float, dt: float):
        self.position_prev[0] = self.position[0] - vx * dt
        self.position_prev[1] = self.position[1] - vy * dt
        self.wake()
        
    def apply_force(self, fx: float, fy: float):
        if self.mass > 0 and not self.static:
            self.acceleration[0] += fx / self.mass
            self.acceleration[1] += fy / self.mass
            self.wake()
            
    def apply_impulse(self, vx: float, vy: float):
        if self.static: return
        self.position_prev[0] -= vx * 0.01
        self.position_prev[1] -= vy * 0.01
        self.wake()

    def wake(self):
        self.is_sleeping = False
        self._sleep_timer = 0

class BodyProxy:
    def __init__(self, body: Body, world: 'PhysicsWorld'):
        self._body = body
        self._world = world
        
    def with_mass(self, m: float) -> 'BodyProxy':
        self._body.mass = m
        return self
    
    def with_bounce(self, r: float) -> 'BodyProxy':
        self._body.restitution = r
        return self
        
    def with_static(self, s: bool = True) -> 'BodyProxy':
        self._body.static = s
        return self
        
    def with_friction(self, f: float) -> 'BodyProxy':
        self._body.friction = f
        return self
        
    def with_vel(self, vx: float, vy: float, dt: float = 0.01) -> 'BodyProxy':
        self._body.set_velocity(vx, vy, dt)
        return self

    def get(self) -> Body:
        return self._body

    def __getattr__(self, name):
        return getattr(self._body, name)

class Spawner:
    def __init__(self, world: 'PhysicsWorld'):
        self.world = world
        
    def circle(self, x, y, radius) -> BodyProxy:
        b = Body.circle(x, y, radius)
        self.world.add_body(b)
        return BodyProxy(b, self.world)
        
    def rect(self, x, y, w, h) -> BodyProxy:
        b = Body.rect(x, y, w, h)
        self.world.add_body(b)
        return BodyProxy(b, self.world)

class Constraint:
    def __init__(self, type="distance", body_a=None, body_b=None, length=0.0, stiffness=1.0, damping=0.0):
        self.type = type
        self.body_a = body_a
        self.body_b = body_b
        self.length = length
        self.stiffness = stiffness
        self.damping = damping

    @classmethod
    def distance(cls, body_a, body_b, length):
        return cls("distance", body_a, body_b, length)

    @classmethod
    def spring(cls, body_a, body_b, rest_length, stiffness=1.0, damping=0.1):
        return cls("spring", body_a, body_b, rest_length, stiffness, damping)
        
    def apply_forces(self):
        if self.type != "spring": return
        if not self.body_a or not self.body_b: return
        if self.body_a.is_sleeping and self.body_b.is_sleeping: return
        
        dx = self.body_b.position[0] - self.body_a.position[0]
        dy = self.body_b.position[1] - self.body_a.position[1]
        dist = math.hypot(dx, dy)
        if dist == 0: return
        
        diff = dist - self.length
        force = diff * self.stiffness
        
        vx = self.body_b.velocity[0] - self.body_a.velocity[0]
        vy = self.body_b.velocity[1] - self.body_a.velocity[1]
        force += (dx * vx + dy * vy) / dist * self.damping
        
        fx = (dx / dist) * force
        fy = (dy / dist) * force
        
        self.body_a.apply_force(fx, fy)
        self.body_b.apply_force(-fx, -fy)

    def solve_position(self):
        if self.type != "distance": return
        if self.body_a.is_sleeping and self.body_b.is_sleeping: return
        
        dx = self.body_b.position[0] - self.body_a.position[0]
        dy = self.body_b.position[1] - self.body_a.position[1]
        dist = math.hypot(dx, dy)
        if dist == 0: return
        
        diff = (dist - self.length) / dist
        im1 = 1.0 / self.body_a.mass if not self.body_a.static else 0
        im2 = 1.0 / self.body_b.mass if not self.body_b.static else 0
        scalar = im1 + im2
        if scalar == 0: return
        
        push_x = dx * diff / scalar
        push_y = dy * diff / scalar
        
        if not self.body_a.static:
            self.body_a.position[0] += push_x * im1
            self.body_a.position[1] += push_y * im1
        if not self.body_b.static:
            self.body_b.position[0] -= push_x * im2
            self.body_b.position[1] -= push_y * im2

class PhysicsWorld:
    def __init__(self, width: float, height: float, gravity=(0, 50.0), damping=0.99, substeps=4):
        self.width = width
        self.height = height
        self.gravity = gravity
        self.damping = damping
        self.substeps = substeps
        self.bodies: List[Body] = []
        self.constraints: List[Constraint] = []
        self.cell_size = 12
        self.grid: Dict[Tuple[int, int], List[Body]] = {}
        self.spawn = Spawner(self)
        
    def add_body(self, body: Body) -> Body:
        self.bodies.append(body)
        return body

    def add_constraint(self, constraint: Constraint) -> Constraint:
        self.constraints.append(constraint)
        return constraint
        
    def remove_body(self, body: Body):
        if body in self.bodies:
            self.bodies.remove(body)
            self.constraints = [c for c in self.constraints if c.body_a != body and c.body_b != body]

    def _update_grid(self):
        self.grid = {}
        for b in self.bodies:
            if b.is_sleeping: continue
            bx, by = b.position
            if b.type == "circle":
                r = b.radius
                min_x, max_x = bx - r, bx + r
                min_y, max_y = by - r, by + r
            else:
                min_x, max_x = bx, bx + b.w
                min_y, max_y = by, by + b.h
                
            for gx in range(int(min_x // self.cell_size), int(max_x // self.cell_size) + 1):
                for gy in range(int(min_y // self.cell_size), int(max_y // self.cell_size) + 1):
                    key = (gx, gy)
                    if key not in self.grid: self.grid[key] = []
                    self.grid[key].append(b)

    def _get_potential_collisions(self) -> Set[Tuple[int, int]]:
        pairs = set()
        for cell in self.grid.values():
            if len(cell) < 2: continue
            for i in range(len(cell)):
                b1 = cell[i]
                for j in range(i + 1, len(cell)):
                    b2 = cell[j]
                    id1, id2 = id(b1), id(b2)
                    if id1 < id2: pairs.add((b1, b2))
                    else: pairs.add((b2, b1))
        return pairs

    def _resolve_collision(self, b1: Body, b2: Body):
        if b1.static and b2.static: return
        
        if b1.type == "circle" and b2.type == "circle":
            dx, dy = b2.position[0] - b1.position[0], b2.position[1] - b1.position[1]
            dist_sq = dx*dx + dy*dy
            min_dist = b1.radius + b2.radius
            if dist_sq < min_dist*min_dist and dist_sq > 0:
                dist = math.sqrt(dist_sq)
                self._apply_collision_response(b1, b2, dx/dist, dy/dist, min_dist - dist)

        elif (b1.type == "circle" and b2.type == "aabb") or (b1.type == "aabb" and b2.type == "circle"):
            c = b1 if b1.type == "circle" else b2
            r = b2 if b2.type == "aabb" else b1
            closest_x = max(r.position[0], min(c.position[0], r.position[0] + r.w))
            closest_y = max(r.position[1], min(c.position[1], r.position[1] + r.h))
            dx, dy = c.position[0] - closest_x, c.position[1] - closest_y
            dist_sq = dx*dx + dy*dy
            if dist_sq < c.radius * c.radius:
                dist = math.sqrt(dist_sq) if dist_sq > 0 else 0.001
                nx, ny = dx/dist, dy/dist
                if b1.type == "circle": self._apply_collision_response(b1, b2, nx, ny, c.radius - dist)
                else: self._apply_collision_response(b1, b2, -nx, -ny, c.radius - dist)

    def _apply_collision_response(self, b1: Body, b2: Body, nx: float, ny: float, overlap: float):
        im1 = 1.0 / b1.mass if not b1.static else 0
        im2 = 1.0 / b2.mass if not b2.static else 0
        total_im = im1 + im2
        if total_im == 0: return
        
        b1.position[0] -= nx * overlap * (im1 / total_im)
        b1.position[1] -= ny * overlap * (im1 / total_im)
        b2.position[0] += nx * overlap * (im2 / total_im)
        b2.position[1] += ny * overlap * (im2 / total_im)
        
        b1.wake(); b2.wake()
        
        v1, v2 = b1.velocity, b2.velocity
        rel_v = (v2[0] - v1[0]) * nx + (v2[1] - v1[1]) * ny
        if rel_v < 0:
            e = min(b1.restitution, b2.restitution)
            j = -(1 + e) * rel_v / total_im
            b1.position_prev[0] -= nx * j * im1 * 0.05
            b1.position_prev[1] -= ny * j * im1 * 0.05
            b2.position_prev[0] += nx * j * im2 * 0.05
            b2.position_prev[1] += ny * j * im2 * 0.05

    def step(self, dt: float):
        gx, gy = self.gravity
        for c in self.constraints: c.apply_forces()
        
        for b in self.bodies:
            if b.static or b.is_sleeping: continue
            px, py = b.position
            ppx, ppy = b.position_prev
            b.apply_force(gx * b.mass, gy * b.mass)
            
            new_x = px + (px - ppx) * self.damping + b.acceleration[0] * dt * dt
            new_y = py + (py - ppy) * self.damping + b.acceleration[1] * dt * dt
            
            if (new_x - px)**2 + (new_y - py)**2 < b._sleep_threshold:
                b._sleep_timer += 1
                if b._sleep_timer > b._sleep_frames: b.is_sleeping = True
            else:
                b._sleep_timer = 0
            
            b.position_prev = [px, py]
            b.position = [new_x, new_y]
            b.acceleration = [0.0, 0.0]
            
        for _ in range(self.substeps):
            for c in self.constraints: c.solve_position()
            self._update_grid()
            pairs = self._get_potential_collisions()
            for b1, b2 in pairs: self._resolve_collision(b1, b2)
            
            w, h = self.width, self.height
            for b in self.bodies:
                if b.static or b.is_sleeping: continue
                bx, by = b.position
                if b.type == "circle":
                    r = b.radius
                    if by + r > h:
                        b.position[1] = h - r
                        b.position_prev[1] = b.position[1] + (b.position[1] - b.position_prev[1]) * b.restitution
                        b.wake()
                    elif by - r < 0:
                        b.position[1] = r
                        b.position_prev[1] = b.position[1] + (b.position[1] - b.position_prev[1]) * b.restitution
                        b.wake()
                    if bx + r > w:
                        b.position[0] = w - r
                        b.position_prev[0] = b.position[0] + (b.position[0] - b.position_prev[0]) * b.restitution
                        b.wake()
                    elif bx - r < 0:
                        b.position[0] = r
                        b.position_prev[0] = b.position[0] + (b.position[0] - b.position_prev[0]) * b.restitution
                        b.wake()
                else:
                    if by + b.h > h:
                        b.position[1] = h - b.h
                        b.position_prev[1] = b.position[1] + (b.position[1] - b.position_prev[1]) * b.restitution
                        b.wake()
                    elif by < 0:
                        b.position[1] = 0
                        b.position_prev[1] = b.position[1] + (b.position[1] - b.position_prev[1]) * b.restitution
                        b.wake()
                    if bx + b.w > w:
                        b.position[0] = w - b.w
                        b.position_prev[0] = b.position[0] + (b.position[0] - b.position_prev[0]) * b.restitution
                        b.wake()
                    elif bx < 0:
                        b.position[0] = 0
                        b.position_prev[0] = b.position[0] + (b.position[0] - b.position_prev[0]) * b.restitution
                        b.wake()

    def resize(self, new_width: float, new_height: float, dt: float):
        dw, dh = new_width - self.width, new_height - self.height
        vx_wall, vy_wall = dw / dt, dh / dt
        self.width, self.height = new_width, new_height
        for b in self.bodies:
            if b.static: continue
            b.wake()
            if dw < 0 and b.position[0] + (b.radius or b.w) >= self.width: b.position_prev[0] += vx_wall * (1.0 + b.restitution)
            if dh < 0 and b.position[1] + (b.radius or b.h) >= self.height: b.position_prev[1] += vy_wall * (1.0 + b.restitution)
