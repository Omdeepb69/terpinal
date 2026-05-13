from .physics import PhysicsWorld, Body, Constraint
from .loop import GameLoop, GameScene
from .render import DrawBuffer
from .particles import ParticleBatch

# ECS Stubs for Backward Compatibility with examples/
class Component:
    pass

class Position(Component):
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Velocity(Component):
    def __init__(self, vx, vy):
        self.vx = vx
        self.vy = vy

class CircleCollider(Component):
    def __init__(self, radius):
        self.radius = radius

class RectCollider(Component):
    def __init__(self, w, h):
        self.w = w
        self.h = h

class Entity(Body):
    def __init__(self):
        # Default initialization for Body
        super().__init__(0, 0)
        self.components = {}
    
    def add(self, component):
        self.components[type(component)] = component
        if isinstance(component, Position):
            self.position = [component.x, component.y]
            self.position_prev = [component.x, component.y]
        if isinstance(component, Velocity):
            # Estimate velocity for physics engine
            self.position_prev = [self.position[0] - component.vx * 0.01, self.position[1] - component.vy * 0.01]
        if isinstance(component, CircleCollider):
            self.type = "circle"
            self.radius = component.radius
        if isinstance(component, RectCollider):
            self.type = "aabb"
            self.w = component.w
            self.h = component.h
        return self
        
    def get(self, component_type):
        return self.components.get(component_type)
