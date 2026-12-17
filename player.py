import pygame

SPEED = 4
ATTACK_COOLDOWN = 30  # frames

class Fighter:
    def __init__(self, x, y, color, is_player=True):
        self.x = float(x)
        self.y = float(y)
        self.color = color
        self.is_player = is_player
        self.hp = 100
        self.max_hp = 100
        self.attack_timer = 0
        self.is_attacking = False
        self.attack_anim = 0  # frames of attack animation
        self.width = 40
        self.height = 60
        self.hit_flash = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    @property
    def attack_rect(self):
        # Sword reach extends to the right for player, left for bot
        offset = self.width if self.is_player else -50
        return pygame.Rect(int(self.x) + offset, int(self.y) + 10, 50, 20)

    def handle_input(self, keys, arena_rect):
        moved = False
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.y -= SPEED; moved = True
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.y += SPEED; moved = True
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.x -= SPEED; moved = True
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.x += SPEED; moved = True

        attacking = False
        if (keys[pygame.K_SPACE] or keys[pygame.K_j]) and self.attack_timer == 0:
            attacking = True
            self.is_attacking = True
            self.attack_timer = ATTACK_COOLDOWN
            self.attack_anim = 10

        self._clamp(arena_rect)
        self._tick()
        return attacking

    def apply_action(self, action, arena_rect):
        """Bot action application."""
        attacking = False
        if action == 0: self.y -= SPEED
        elif action == 1: self.y += SPEED
        elif action == 2: self.x -= SPEED
        elif action == 3: self.x += SPEED
        elif action == 4 and self.attack_timer == 0:
            attacking = True
            self.is_attacking = True
            self.attack_timer = ATTACK_COOLDOWN
            self.attack_anim = 10
        # action 5 = idle

        self._clamp(arena_rect)
        self._tick()
        return attacking

    def take_hit(self, damage=10):
        self.hp = max(0, self.hp - damage)
        self.hit_flash = 8

    def _clamp(self, arena_rect):
        self.x = max(arena_rect.left, min(arena_rect.right - self.width, self.x))
        self.y = max(arena_rect.top, min(arena_rect.bottom - self.height, self.y))

    def _tick(self):
        if self.attack_timer > 0:
            self.attack_timer -= 1
        else:
            self.is_attacking = False
        if self.attack_anim > 0:
            self.attack_anim -= 1
        if self.hit_flash > 0:
            self.hit_flash -= 1

    def draw(self, surface):
        color = (255, 80, 80) if self.hit_flash > 0 else self.color

        # Body
        pygame.draw.rect(surface, color, self.rect, border_radius=6)

        # Sword
        if self.attack_anim > 0:
            sx = int(self.x) + (self.width if self.is_player else -50)
            sy = int(self.y) + 15
            pygame.draw.rect(surface, (200, 200, 255), (sx, sy, 50, 8), border_radius=3)

        # Health bar
        bar_w = self.width + 10
        bar_x = int(self.x) - 5
        bar_y = int(self.y) - 14
        pygame.draw.rect(surface, (60, 0, 0), (bar_x, bar_y, bar_w, 8), border_radius=3)
        hp_w = int(bar_w * self.hp / self.max_hp)
        pygame.draw.rect(surface, (0, 220, 80), (bar_x, bar_y, hp_w, 8), border_radius=3)
