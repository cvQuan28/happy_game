#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sound generation module
"""

import pygame
import math
import array


def generate_sound(frequency, duration=0.1):
    """Generate a simple beep sound at given frequency"""
    sample_rate = 22050
    n_samples = int(round(duration * sample_rate))

    # Generate sine wave
    buf = array.array('h', [0] * n_samples)
    max_sample = 2 ** (abs(pygame.mixer.get_init()[1]) - 1) - 1

    for i in range(n_samples):
        # Create a simple tone with fade out
        fade = 1.0 - (i / n_samples)  # Linear fade out
        sample = int(max_sample * 0.3 * fade * math.sin(2.0 *
                     math.pi * frequency * i / sample_rate))
        buf[i] = sample

    sound = pygame.mixer.Sound(buffer=buf)
    return sound


def preload_sounds(firecracker_types):
    """Preload all sounds for firecracker types"""
    sounds = {}
    for ftype, config in firecracker_types.items():
        sounds[ftype] = generate_sound(config['sound_freq'], 0.15)
    return sounds
