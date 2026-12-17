import pygame
import math
from player import Fighter

ARENA = pygame.Rect(60, 80, 780, 440)

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.reset()

    def reset(self):
        self.player = Fighter(150, 280, (80, 160, 255), is_player=True)
        self.bot = Fighter(650, 280, (255, 80, 120), is_player=False)
        self.frame = 0
        self.done = False
        self.winner = None
        self.particles = []

    def get_state(self):
        dx = self.bot.x - self.player.x
        dy = self.bot.y - self.player.y
        dist = math.hypot(dx, dy)
        # direction: 0=right, 1=left, 2=up, 3=down (dominant axis)
        if abs(dx) >= abs(dy):
            direction = 0 if dx > 0 else 1
        else:
            direction = 2 if dy < 0 else 3
        return (dist, direction, self.player.hp, self.bot.hp, int(self.player.is_attacking))

    def step(self, bot_action):
        """Apply bot action, return reward."""
        reward = 0
        prev_dist = math.hypot(self.bot.x - self.player.x, self.bot.y - self.player.y)

        bot_attacked = self.bot.apply_action(bot_action, ARENA)

        # Check bot attack hits player
        if bot_attacked and self.bot.attack_rect.colliderect(self.player.rect):
            self.player.take_hit(10)
            reward += 10
            self._spawn_particles(self.player.x, self.player.y, (255, 200, 0))

        # Check player attack hits bot (handled in main loop, penalize here)
        new_dist = math.hypot(self.bot.x - self.player.x, self.bot.y - self.player.y)
        if new_dist < prev_dist:
            reward += 2
        elif new_dist > prev_dist + 5:
            reward -= 1

        if bot_action == 5:
            reward -= 1

        if self.bot.hp <= 0:
            reward -= 20
            self.done = True
            self.winner = "PLAYER"
        if self.player.hp <= 0:
            reward += 20
            self.done = True
            self.winner = "BOT"

        self.frame += 1
        self._update_particles()
        return reward

    def player_attacks_bot(self):
        """Call when player attacks; returns reward penalty for agent."""
        if self.player.attack_rect.colliderect(self.bot.rect):
            self.bot.take_hit(10)
            self._spawn_particles(self.bot.x, self.bot.y, (100, 180, 255))
            return -10
        return 0

    def _spawn_particles(self, x, y, color):
        import random
        for _ in range(8):
            self.particles.append({
                'x': x + 20, 'y': y + 20,
                'vx': random.uniform(-3, 3), 'vy': random.uniform(-3, 3),
                'life': 20, 'color': color
            })

    def _update_particles(self):
        for p in self.particles:
            p['x'] += p['vx']; p['y'] += p['vy']; p['life'] -= 1
        self.particles = [p for p in self.particles if p['life'] > 0]

    def draw(self, font, agent):
        s = self.screen
        s.fill((10, 10, 20))

        # Arena floor
        pygame.draw.rect(s, (25, 25, 45), ARENA, border_radius=12)
        pygame.draw.rect(s, (60, 60, 120), ARENA, 2, border_radius=12)

        # Grid lines (subtle)
        for gx in range(ARENA.left, ARENA.right, 80):
            pygame.draw.line(s, (30, 30, 55), (gx, ARENA.top), (gx, ARENA.bottom))
        for gy in range(ARENA.top, ARENA.bottom, 80):
            pygame.draw.line(s, (30, 30, 55), (ARENA.left, gy), (ARENA.right, gy))

        # Particles
        for p in self.particles:
            alpha = int(255 * p['life'] / 20)
            pygame.draw.circle(s, p['color'], (int(p['x']), int(p['y'])), 3)

        self.player.draw(s)
        self.bot.draw(s)

        # HUD
        ep_txt = font.render(f"Episode: {agent.episode}", True, (180, 180, 255))
        eps_txt = font.render(f"ε: {agent.epsilon:.3f}", True, (180, 255, 180))
        states_txt = font.render(f"States: {len(agent.q_table)}", True, (255, 220, 120))
        s.blit(ep_txt, (10, 10))
        s.blit(eps_txt, (10, 35))
        s.blit(states_txt, (10, 60))

        p_label = font.render("PLAYER  [WASD + SPACE]", True, (80, 160, 255))
        b_label = font.render("BOT  [RL Agent]", True, (255, 80, 120))
        s.blit(p_label, (ARENA.left, ARENA.bottom + 10))
        s.blit(b_label, (ARENA.right - 160, ARENA.bottom + 10))

        if self.done:
            msg = font.render(f"{self.winner} WINS!  — Restarting...", True, (255, 255, 100))
            s.blit(msg, (ARENA.centerx - msg.get_width() // 2, ARENA.centery - 20))
