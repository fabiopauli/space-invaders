"""Game entity classes for Space Invaders"""

import pygame
import random
import math
from .constants import *


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.life = random.randint(20, 40)
        self.size = random.randint(2, 5)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1
        self.size = max(1, int(self.life / 8))
    
    def draw(self, screen):
        if self.life > 0:
            s = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, int(255*self.life/40)), (self.size, self.size), self.size)
            screen.blit(s, (int(self.x - self.size), int(self.y - self.size)))


class Bullet:
    def __init__(self, x, y, vy, color, is_player=True):
        self.x = x
        self.y = y
        self.vy = vy
        self.color = color
        self.width = 4
        self.height = 12
        self.is_player = is_player
    
    def update(self):
        self.y += self.vy
    
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (int(self.x - self.width//2), int(self.y), self.width, self.height))
        if self.is_player:
            pygame.draw.rect(screen, YELLOW, (int(self.x - self.width//2 - 2), int(self.y - 2), self.width + 4, self.height + 4), 1)


class Enemy:
    def __init__(self, x, y, type_id):
        self.x = x
        self.y = y
        self.type_id = type_id
        self.width = 40
        self.height = 30
        self.alive = True
        self.shoot_timer = random.randint(60, 180)
        self.points = [30, 20, 10][type_id]
        self.animation_frame = 0
        self.hit_flash = 0
    
    def update(self, direction, drop):
        if not self.alive:
            return
        self.x += direction * 1.5
        self.y += drop
        self.animation_frame = (self.animation_frame + 0.2) % 2
        if self.hit_flash > 0:
            self.hit_flash -= 1
    
    def draw(self, screen):
        if not self.alive:
            return
        color = [CYAN, PURPLE, ORANGE][self.type_id]
        if self.hit_flash > 0:
            color = WHITE
        
        x, y = int(self.x), int(self.y)
        frame = int(self.animation_frame)
        
        if self.type_id == 0:  # Small
            pygame.draw.rect(screen, color, (x+8, y+5, 24, 20))
            pygame.draw.rect(screen, BLACK, (x+12, y+10, 4, 6))
            pygame.draw.rect(screen, BLACK, (x+24, y+10, 4, 6))
            pygame.draw.line(screen, WHITE, (x+10, y+15), (x+30, y+15), 2)
        elif self.type_id == 1:
            pygame.draw.polygon(screen, color, [(x+20,y+5), (x+5,y+25), (x+35,y+25)])
            pygame.draw.circle(screen, BLACK, (x+13, y+15), 4)
            pygame.draw.circle(screen, BLACK, (x+27, y+15), 4)
        else:  # Large
            pygame.draw.rect(screen, color, (x+5, y+8, 30, 18))
            pygame.draw.rect(screen, WHITE, (x+10, y+12, 8, 6))
            pygame.draw.rect(screen, WHITE, (x+22, y+12, 8, 6))
        
        leg_offset = math.sin(self.animation_frame * 3) * 2
        pygame.draw.line(screen, color, (x+10, y+25), (x+5, y+30 + leg_offset), 3)
        pygame.draw.line(screen, color, (x+30, y+25), (x+35, y+30 - leg_offset), 3)
    
    def shoot(self):
        return Bullet(self.x + self.width//2, self.y + self.height, 4, RED, False)


class Shield:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 40
        self.health = 8
        self.segments = [[3 for _ in range(6)] for _ in range(4)]
    
    def hit(self, bx, by):
        if self.health <= 0:
            return False
        relx = int((bx - self.x) / 10)
        rely = int((by - self.y) / 10)
        if 0 <= relx < 6 and 0 <= rely < 4:
            if self.segments[rely][relx] > 0:
                self.segments[rely][relx] -= 1
                self.health -= 1
                return True
        return False
    
    def draw(self, screen):
        if self.health <= 0:
            return
        for ry in range(4):
            for rx in range(6):
                if self.segments[ry][rx] > 0:
                    alpha = int(255 * (self.segments[ry][rx] / 3))
                    color = (*GREEN[:3], min(255, alpha + 80))
                    s = pygame.Surface((10, 10), pygame.SRCALPHA)
                    pygame.draw.rect(s, color, (0, 0, 10, 10))
                    screen.blit(s, (self.x + rx*10, self.y + ry*10))


class UFO:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.x = -60
        self.y = 50
        self.active = False
        self.speed = 3
        self.points = 100
        self.timer = random.randint(400, 800)
    
    def update(self):
        if not self.active:
            self.timer -= 1
            if self.timer <= 0:
                self.active = True
                self.x = -60 if random.random() > 0.5 else WIDTH + 60
                self.speed = 3 if self.x < 0 else -3
            return False
        
        self.x += self.speed
        if (self.speed > 0 and self.x > WIDTH + 60) or (self.speed < 0 and self.x < -60):
            self.reset()
            return False
        return True
    
    def draw(self, screen):
        if not self.active: return
        x, y = int(self.x), int(self.y)
        pygame.draw.ellipse(screen, YELLOW, (x, y, 50, 20))
        pygame.draw.rect(screen, YELLOW, (x+10, y-5, 30, 15))
        pygame.draw.circle(screen, RED, (x+15, y+10), 5)
        pygame.draw.circle(screen, RED, (x+35, y+10), 5)


class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 50
        self.speed = PLAYER_SPEED
        self.width = 50
        self.height = 30
        self.lives = 3
        self.shoot_cooldown = 0
        self.invulnerable = 0
    
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        self.x = max(20, min(WIDTH - 20, self.x))
        
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.invulnerable > 0:
            self.invulnerable -= 1
    
    def shoot(self):
        if self.shoot_cooldown <= 0:
            self.shoot_cooldown = BULLET_COOLDOWN
            return Bullet(self.x, self.y - 10, -8, CYAN, True)
        return None
    
    def draw(self, screen):
        x, y = int(self.x), int(self.y)
        color = WHITE if self.invulnerable % 6 < 3 else (100, 100, 100)
        points = [(x, y), (x-25, y+25), (x+25, y+25)]
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, CYAN, points, 3)
        pygame.draw.rect(screen, ORANGE, (x-8, y+22, 6, 8))
        pygame.draw.rect(screen, ORANGE, (x+2, y+22, 6, 8))
        pygame.draw.circle(screen, YELLOW, (x, y+10), 8)
