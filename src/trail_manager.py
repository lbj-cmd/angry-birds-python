import pygame

class TrailManager:
    def __init__(self, max_length=50):
        self.max_length = max_length
        self.trail_points = []
    
    def add_point(self, point):
        self.trail_points.append(point)
        if len(self.trail_points) > self.max_length:
            self.trail_points.pop(0)
    
    def clear(self):
        self.trail_points = []
    
    def draw(self, screen, color=(255, 255, 255), radius=5):
        for point in self.trail_points:
            pygame.draw.circle(screen, color, point, radius, 0)
    
    def should_clear(self, velocity):
        return velocity.x == 0 and velocity.y == 0
