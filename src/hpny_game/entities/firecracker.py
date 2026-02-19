#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Firecracker module
"""

import pygame
import math
from hpny_game.core.config import FIRECRACKER_TYPES, YELLOW


class Firecracker:
    """Represents a firecracker object in the game"""

    def __init__(self, x, y, kind, lifetime_mult=1.0):
        self.x = x
        self.y = y
        self.radius = 30
        self.kind = kind
        self.spawn_time = pygame.time.get_ticks()
        self.config = FIRECRACKER_TYPES[kind]
        self.color = self.config['color']
        self.points = self.config['points']
        self.lifetime = int(self.config['lifetime'] * lifetime_mult)
        self.pulse = 0  # For pulsing animation

    def update(self):
        """Update firecracker animation"""
        self.pulse = (pygame.time.get_ticks() - self.spawn_time) / 200.0

    def draw(self, screen):
        """Draw the firecracker on screen"""
        # Pulsing effect
        pulse_offset = int(math.sin(self.pulse) * 3)
        current_radius = self.radius + pulse_offset

        # Draw outer glow effect
        for i in range(3):
            glow_radius = current_radius + (3 - i) * 3
            glow_color = tuple(max(0, c - i * 30) for c in self.color)
            pygame.draw.circle(screen, glow_color,
                               (self.x, self.y), glow_radius)

        # Draw main firecracker body
        pygame.draw.circle(screen, self.color,
                           (self.x, self.y), current_radius)

        # Draw highlight
        highlight_color = tuple(min(255, c + 50) for c in self.color)
        pygame.draw.circle(screen, highlight_color,
                           (self.x - 8, self.y - 8), current_radius // 3)

        # Draw sparkle effect for gold firecrackers
        if self.kind == 'gold':
            for i in range(4):
                angle = (self.pulse + i * math.pi / 2) % (2 * math.pi)
                sparkle_x = self.x + \
                    int(math.cos(angle) * (current_radius + 10))
                sparkle_y = self.y + \
                    int(math.sin(angle) * (current_radius + 10))
                pygame.draw.circle(screen, YELLOW, (sparkle_x, sparkle_y), 2)

    def is_clicked(self, pos):
        """Check if the firecracker was clicked at given position"""
        px, py = pos
        distance = ((px - self.x) ** 2 + (py - self.y) ** 2) ** 0.5
        return distance <= self.radius

    def is_expired(self, current_time):
        """Check if the firecracker has expired"""
        return current_time - self.spawn_time > self.lifetime
