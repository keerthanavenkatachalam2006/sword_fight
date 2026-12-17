import numpy as np
import random

# State: (distance_bucket, direction, player_health_bucket, bot_health_bucket, player_attacking)
# Actions: 0=Up, 1=Down, 2=Left, 3=Right, 4=Attack, 5=Idle

ACTIONS = 6
LEARNING_RATE = 0.1
DISCOUNT = 0.95
EPSILON_DECAY = 0.9995
MIN_EPSILON = 0.05

class QLearningAgent:
    def __init__(self):
        # State space dimensions
        self.q_table = {}
        self.epsilon = 1.0
        self.episode = 0
        self.total_reward = 0
        self.episode_rewards = []

    def _discretize(self, state):
        dist, direction, p_hp, b_hp, p_atk = state
        dist_b = min(int(dist // 80), 5)          # 0-5 buckets
        p_hp_b = min(int(p_hp // 25), 3)          # 0-3 buckets
        b_hp_b = min(int(b_hp // 25), 3)          # 0-3 buckets
        return (dist_b, int(direction), p_hp_b, b_hp_b, int(p_atk))

    def get_q(self, state_key):
        if state_key not in self.q_table:
            self.q_table[state_key] = np.zeros(ACTIONS)
        return self.q_table[state_key]

    def choose_action(self, state):
        key = self._discretize(state)
        if random.random() < self.epsilon:
            return random.randint(0, ACTIONS - 1)
        return int(np.argmax(self.get_q(key)))

    def update(self, state, action, reward, next_state):
        key = self._discretize(state)
        next_key = self._discretize(next_state)
        q = self.get_q(key)
        next_q = self.get_q(next_key)
        q[action] += LEARNING_RATE * (reward + DISCOUNT * np.max(next_q) - q[action])
        self.total_reward += reward

    def end_episode(self):
        self.episode += 1
        self.episode_rewards.append(self.total_reward)
        self.total_reward = 0
        self.epsilon = max(MIN_EPSILON, self.epsilon * EPSILON_DECAY)
