"""Main game logic for Space Invaders Epic Edition"""

import pygame
import random
import sys
from .constants import *
from .entities import *


def create_enemies():
    enemies = []
    for row in range(ENEMY_ROWS):
        for col in range(ENEMY_COLS):
            x = 80 + col * 55
            y = 60 + row * 45
            type_id = 0 if row == 0 else 1 if row < 3 else 2
            enemies.append(Enemy(x, y, type_id))
    return enemies


def draw_background(screen):
    screen.fill(BLACK)
    for _ in range(80):
        x = (_ * 13) % WIDTH
        y = (_ * 17) % HEIGHT
        brightness = 100 + (_ % 155)
        pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), 1)
    
    for x in range(0, WIDTH, 40):
        pygame.draw.line(screen, (20, 20, 40), (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(screen, (20, 20, 40), (0, y), (WIDTH, y), 1)


def run_game():
    global FONT, BIG_FONT, TITLE_FONT
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("🚀 SPACE INVADERS - EPIC EDITION by Grok")
    clock = pygame.time.Clock()
    
    FONT = pygame.font.SysFont("monospace", 24)
    BIG_FONT = pygame.font.SysFont("monospace", 48, bold=True)
    TITLE_FONT = pygame.font.SysFont("monospace", 72, bold=True)
    
    # Game objects
    player = Player()
    enemies = create_enemies()
    bullets = []
    enemy_bullets = []
    particles = []
    shields = [Shield(140, 420), Shield(280, 420), Shield(420, 420), Shield(560, 420)]
    ufo = UFO()
    
    score = 0
    level = 1
    enemy_direction = 1
    enemy_move_timer = 0
    enemy_move_speed = ENEMY_SPEED_BASE
    game_state = "title"
    high_score = 0
    wave_cleared_timer = 0
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif game_state == "title" and event.key == pygame.K_SPACE:
                    game_state = "playing"
                    player = Player()
                    enemies = create_enemies()
                    bullets = []
                    enemy_bullets = []
                    particles = []
                    shields = [Shield(140, 420), Shield(280, 420), Shield(420, 420), Shield(560, 420)]
                    ufo = UFO()
                    score = 0
                    level = 1
                elif game_state == "playing":
                    if event.key == pygame.K_p:
                        game_state = "paused"
                    elif event.key == pygame.K_SPACE:
                        bullet = player.shoot()
                        if bullet:
                            bullets.append(bullet)
                elif game_state == "paused" and event.key == pygame.K_p:
                    game_state = "playing"
                elif game_state == "gameover" and event.key == pygame.K_r:
                    game_state = "title"
        
        draw_background(screen)
        
        if game_state == "title":
            title = TITLE_FONT.render("SPACE", True, YELLOW)
            title2 = TITLE_FONT.render("INVADERS", True, CYAN)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 120))
            screen.blit(title2, (WIDTH//2 - title2.get_width()//2, 190))
            subtitle = FONT.render("EPIC EDITION", True, WHITE)
            screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 270))
            start_text = FONT.render("PRESS SPACE TO START", True, GREEN)
            screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, 380))
            controls = FONT.render("←→ MOVE  SPACE SHOOT  P PAUSE", True, (100,100,100))
            screen.blit(controls, (WIDTH//2 - controls.get_width()//2, 450))
            
        elif game_state == "playing":
            player.update()
            
            # Update bullets
            for bullet in bullets[:]:
                bullet.update()
                if bullet.y < 0:
                    bullets.remove(bullet)
            for bullet in enemy_bullets[:]:
                bullet.update()
                if bullet.y > HEIGHT:
                    enemy_bullets.remove(bullet)
            
            # Update enemies
            enemy_move_timer += 1
            drop = 0
            if enemy_move_timer > enemy_move_speed:
                enemy_move_timer = 0
                edge_hit = any((enemy.alive and 
                              ((enemy_direction > 0 and enemy.x > WIDTH - 60) or 
                               (enemy_direction < 0 and enemy.x < 60))) 
                             for enemy in enemies)
                
                if edge_hit:
                    enemy_direction *= -1
                    drop = 12
                    enemy_move_speed = max(8, enemy_move_speed - 2)
                
                for enemy in enemies:
                    enemy.update(enemy_direction, drop)
            
            # Enemy shooting
            alive = [e for e in enemies if e.alive]
            if alive and random.random() < 0.02 + level * 0.005:
                enemy_bullets.append(random.choice(alive).shoot())
            
            # Update UFO
            ufo.update()
            if ufo.active and random.random() < 0.015:
                enemy_bullets.append(Bullet(ufo.x + 25, ufo.y + 15, 5, YELLOW, False))
            
            # === COLLISION DETECTION ===
            # Player bullets vs enemies
            for b_idx in range(len(bullets)-1, -1, -1):
                b = bullets[b_idx]
                hit = False
                for enemy in enemies:
                    if not enemy.alive: continue
                    if (b.x > enemy.x and b.x < enemy.x + enemy.width and 
                        b.y > enemy.y and b.y < enemy.y + enemy.height):
                        enemy.alive = False
                        enemy.hit_flash = 8
                        score += enemy.points * level
                        del bullets[b_idx]
                        for _ in range(18):
                            particles.append(Particle(b.x, b.y, ORANGE))
                        hit = True
                        break
                if hit: continue

            # Player bullets vs shields
            for b_idx in range(len(bullets)-1, -1, -1):
                b = bullets[b_idx]
                hit = False
                for shield in shields:
                    if shield.hit(b.x, b.y):
                        del bullets[b_idx]
                        for _ in range(6):
                            particles.append(Particle(b.x, b.y, GREEN))
                        hit = True
                        break
                if hit: continue

            # Enemy bullets vs player
            for b_idx in range(len(enemy_bullets)-1, -1, -1):
                b = enemy_bullets[b_idx]
                if (abs(b.x - player.x) < 30 and b.y > player.y - 15 and b.y < player.y + 30):
                    if player.invulnerable <= 0:
                        player.lives -= 1
                        player.invulnerable = 60
                        del enemy_bullets[b_idx]
                        for _ in range(25):
                            particles.append(Particle(player.x, player.y + 10, RED))
                        if player.lives <= 0:
                            game_state = "gameover"
                    break

            # Enemy bullets vs shields
            for b_idx in range(len(enemy_bullets)-1, -1, -1):
                b = enemy_bullets[b_idx]
                hit = False
                for shield in shields:
                    if shield.hit(b.x, b.y):
                        del enemy_bullets[b_idx]
                        for _ in range(6):
                            particles.append(Particle(b.x, b.y, GREEN))
                        hit = True
                        break
                if hit: continue

            # Enemies touching shields
            for enemy in enemies:
                if not enemy.alive: continue
                for shield in shields:
                    if shield.health > 0 and abs(enemy.x - shield.x) < 55 and abs(enemy.y - shield.y) < 45:
                        if enemy.y > shield.y - 10:
                            shield.health = 0

            # Player vs enemies (game over)
            for enemy in enemies:
                if not enemy.alive: continue
                if abs(enemy.x - player.x) < 35 and abs(enemy.y - player.y) < 35:
                    player.lives = 0
                    game_state = "gameover"

            # UFO hit by player bullet
            if ufo.active:
                for b_idx in range(len(bullets)-1, -1, -1):
                    b = bullets[b_idx]
                    if abs(b.x - (ufo.x + 25)) < 30 and abs(b.y - (ufo.y + 10)) < 20:
                        del bullets[b_idx]
                        score += ufo.points
                        for _ in range(35):
                            particles.append(Particle(ufo.x + 25, ufo.y + 10, YELLOW))
                        ufo.reset()
                        break

            # Update and clean particles
            for p_idx in range(len(particles)-1, -1, -1):
                particles[p_idx].update()
                if particles[p_idx].life <= 0:
                    del particles[p_idx]
            
            # Draw
            for shield in shields:
                shield.draw(screen)
            for enemy in enemies:
                enemy.draw(screen)
            ufo.draw(screen)
            player.draw(screen)
            for b in bullets + enemy_bullets:
                b.draw(screen)
            for p in particles:
                p.draw(screen)
            
            # HUD
            score_text = FONT.render(f"SCORE: {score:06d}", True, WHITE)
            screen.blit(score_text, (20, 15))
            level_text = FONT.render(f"LEVEL: {level}", True, CYAN)
            screen.blit(level_text, (WIDTH//2 - 50, 15))
            
            for i in range(player.lives):
                pts = [(30 + i*45, 45), (20 + i*45, 65), (40 + i*45, 65)]
                pygame.draw.polygon(screen, WHITE, pts)
            
            if player.lives <= 0:
                game_state = "gameover"
            if not any(e.alive for e in enemies):
                wave_cleared_timer += 1
                if wave_cleared_timer > 45:
                    level += 1
                    enemies = create_enemies()
                    enemy_move_speed = max(8, 35 - level * 3)
                    wave_cleared_timer = 0
        
        elif game_state == "paused":
            pause_text = BIG_FONT.render("PAUSED", True, YELLOW)
            screen.blit(pause_text, (WIDTH//2 - pause_text.get_width()//2, HEIGHT//2 - 50))
            resume = FONT.render("PRESS P TO RESUME", True, WHITE)
            screen.blit(resume, (WIDTH//2 - resume.get_width()//2, HEIGHT//2 + 20))
        
        elif game_state == "gameover":
            go_text = BIG_FONT.render("GAME OVER", True, RED)
            screen.blit(go_text, (WIDTH//2 - go_text.get_width()//2, 180))
            final = FONT.render(f"FINAL SCORE: {score}", True, WHITE)
            screen.blit(final, (WIDTH//2 - final.get_width()//2, 260))
            restart = FONT.render("PRESS R TO RESTART", True, GREEN)
            screen.blit(restart, (WIDTH//2 - restart.get_width()//2, 380))
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    return score
