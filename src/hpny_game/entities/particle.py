#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Particle effects module
"""

import pygame
import random
import math


class Particle:
    """Particle for explosion effects"""

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 8)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.lifetime = random.uniform(0.3, 0.8)  # seconds
        self.spawn_time = pygame.time.get_ticks()
        self.size = random.randint(2, 5)

    def update(self):
        """Update particle position"""
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.3  # Gravity

    def draw(self, screen):
        """Draw particle"""
        current_time = pygame.time.get_ticks()
        elapsed = (current_time - self.spawn_time) / 1000.0
        alpha = max(0, 1 - elapsed / self.lifetime)

        if alpha > 0:
            # Create color with fade
            color = tuple(int(c * alpha) for c in self.color)
            pygame.draw.circle(
                screen, color, (int(self.x), int(self.y)), self.size)

    def is_dead(self):
        """Check if particle should be removed"""
        current_time = pygame.time.get_ticks()
        elapsed = (current_time - self.spawn_time) / 1000.0
        return elapsed > self.lifetime


class Star:
    """Background decoration star"""

    def __init__(self, width, height):
        self.x = random.randint(0, width)
        self.y = random.randint(0, height)
        self.size = random.randint(1, 3)
        self.brightness = random.uniform(0.3, 1.0)
        self.twinkle_speed = random.uniform(0.01, 0.03)

    def update(self):
        """Update star twinkle effect"""
        self.brightness += self.twinkle_speed
        if self.brightness > 1.0 or self.brightness < 0.3:
            self.twinkle_speed *= -1

    def draw(self, screen):
        """Draw star"""
        # Clamp brightness to valid range
        brightness = max(0.3, min(1.0, self.brightness))
        brightness_val = int(255 * brightness)
        # Ensure brightness_val is in valid range [0, 255]
        brightness_val = max(0, min(255, brightness_val))
        color = (brightness_val, brightness_val, brightness_val)
        size = max(1, self.size)  # Ensure size is at least 1
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), size)
