#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Player Manager - Handles player profiles and progress (unlocked levels).
"""

import json
import os

PLAYER_DATA_FILE = "players_data.json"


class PlayerManager:
    def __init__(self):
        self.players = {}
        self.current_player = None
        self.load_data()

    def load_data(self):
        """Loads player data from JSON file."""
        if os.path.exists(PLAYER_DATA_FILE):
            try:
                with open(PLAYER_DATA_FILE, 'r', encoding='utf-8') as f:
                    self.players = json.load(f)
            except Exception as e:
                print(f"Error loading player data: {e}")
                self.players = {}
        else:
            self.players = {}

    def save_data(self):
        """Saves player data to JSON file."""
        try:
            with open(PLAYER_DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.players, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error saving player data: {e}")

    def get_or_create_player(self, name):
        """Gets existing player or creates a new one."""
        if not name:
            name = "Khách"

        if name not in self.players:
            self.players[name] = {
                "unlocked_levels": [1],  # Level 1 is always unlocked
                "high_scores": {},  # level_id: score
            }
            self.save_data()

        self.current_player = name
        return self.players[name]

    def unlock_level(self, level_id):
        """Unlocks a level for the current player."""
        if self.current_player and self.current_player in self.players:
            if level_id not in self.players[self.current_player]["unlocked_levels"]:
                self.players[self.current_player]["unlocked_levels"].append(
                    level_id)
                self.save_data()

    def update_high_score(self, level_id, score):
        """Updates the high score for a level."""
        if self.current_player and self.current_player in self.players:
            prev_score = self.players[self.current_player]["high_scores"].get(
                str(level_id), 0)
            if score > prev_score:
                self.players[self.current_player]["high_scores"][str(
                    level_id)] = score
                self.save_data()

    def is_level_unlocked(self, level_id):
        """Checks if a level is unlocked for the current player."""
        if self.current_player and self.current_player in self.players:
            return level_id in self.players[self.current_player]["unlocked_levels"]
        return level_id == 1  # Default to level 1 for guests
