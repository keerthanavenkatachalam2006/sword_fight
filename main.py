import pygame
import sys
from game import Game, ARENA
from agent import QLearningAgent

WIDTH, HEIGHT = 900, 600
FPS = 60
RESTART_DELAY = 90  # frames before auto-restart after round ends

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Adaptive Sword Fight Arena — RL Agent")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    agent = QLearningAgent()
    game = Game(screen)

    state = game.get_state()
    action = agent.choose_action(state)
    restart_counter = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()

        if not game.done:
            keys = pygame.key.get_pressed()

            # Player input
            player_attacked = game.player.handle_input(keys, ARENA)
            reward_penalty = 0
            if player_attacked:
                reward_penalty = game.player_attacks_bot()

            # Bot step
            reward = game.step(action) + reward_penalty
            next_state = game.get_state()
            agent.update(state, action, reward, next_state)

            state = next_state
            action = agent.choose_action(state)

        else:
            restart_counter += 1
            if restart_counter >= RESTART_DELAY:
                agent.end_episode()
                game.reset()
                state = game.get_state()
                action = agent.choose_action(state)
                restart_counter = 0

        game.draw(font, agent)
        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
