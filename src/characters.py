import pymunk as pm
from pymunk import Vec2d


class Bird():
    def __init__(self, distance, angle, x, y, space):
        self.life = 20
        mass = 5
        radius = 12
        inertia = pm.moment_for_circle(mass, 0, radius, (0, 0))
        body = pm.Body(mass, inertia)
        body.position = x, y
        power = distance * 53
        impulse = power * Vec2d(1, 0)
        angle = -angle
        body.apply_impulse_at_local_point(impulse.rotated(angle))
        shape = pm.Circle(body, radius, (0, 0))
        shape.elasticity = 0.95  # 恢复鸟类弹性，确保正常反弹
        shape.friction = 0.3     # 减小鸟类摩擦力，让飞行更顺畅
        shape.collision_type = 0
        space.add(body, shape)
        self.body = body
        self.shape = shape


class Pig():
    def __init__(self, x, y, space):
        self.life = 20
        mass = 5
        radius = 14
        inertia = pm.moment_for_circle(mass, 0, radius, (0, 0))
        body = pm.Body(mass, inertia)
        body.position = x, y
        shape = pm.Circle(body, radius, (0, 0))
        shape.elasticity = 0.5  # 降低猪的弹性
        shape.friction = 0.8     # 增加猪的摩擦力
        shape.collision_type = 1
        space.add(body, shape)
        self.body = body
        self.shape = shape
