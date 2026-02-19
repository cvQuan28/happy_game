#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Game logic module – hỗ trợ cả hand mode và eye mode.

Eye mode: nhìn vào pháo đủ DWELL_TIME_MS → tự đập (không cần nháy mắt).
          Hiển thị vòng progress xung quanh pháo đang bị nhìn vào.
"""

import pygame
import random
import math
import cv2
import numpy as np

from hpny_game.core.config import *
from hpny_game.entities.firecracker import Firecracker
from hpny_game.entities.particle import Particle, Star
from hpny_game.utils.sound_generator import preload_sounds


class Game:
    """Main game class"""

    INSTRUCTIONS = {
        "hand": "✋  Chụm ngón cái + ngón trỏ để đập pháo",
        "eye":  "👁   Nhìn vào pháo để đập – không cần nháy mắt!",
    }

    def __init__(self, tracker, mode="hand", level_cfg=None, player_manager=None):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        mode_label = "TAY" if mode == "hand" else "MẮT"
        pygame.display.set_caption(f"ĐẬP PHÁO TẾT 🧨  –  {mode_label}")
        self.clock = pygame.time.Clock()

        self.font_large = pygame.font.SysFont('arial', 48, bold=True)
        self.font_medium = pygame.font.SysFont('arial', 32)
        self.font_small = pygame.font.SysFont('arial', 22)

        self.tracker = tracker
        self.mode = mode
        self.level_cfg = level_cfg
        self.player_manager = player_manager

        self.sounds = preload_sounds(FIRECRACKER_TYPES)
        self.stars = [Star(SCREEN_WIDTH, SCREEN_HEIGHT) for _ in range(50)]

        self.preview_w = 200
        self.preview_h = 150

        # ── Eye-mode dwell state ─────────────────────────────────────
        self._dwell_target = None   # Firecracker currently being gazed at
        self._dwell_start = 0      # pygame.time.get_ticks() when gaze entered

        self.reset_game()

    # ------------------------------------------------------------------
    def reset_game(self):
        self.firecrackers = []
        self.particles = []
        self.score = 0
        self.start_time = pygame.time.get_ticks()
        self.game_over = False
        self.last_spawn_time = 0
        self.spawn_interval = self.level_cfg['spawn_interval'] if self.level_cfg else 800
        self.duration = self.level_cfg['duration'] if self.level_cfg else GAME_DURATION
        self.target_score = self.level_cfg['target_score'] if self.level_cfg else 0
        self.combo = 0
        self.last_hit_time = 0
        self._dwell_target = None
        self._dwell_start = 0
        self.level_completed = False
        self.level_passed = False

    # ------------------------------------------------------------------
    def spawn_firecracker(self):
        if len(self.firecrackers) >= 8:
            return
        margin = 50
        x = random.randint(margin, SCREEN_WIDTH - margin)
        y = random.randint(margin + 80, SCREEN_HEIGHT - margin - 50)

        rand, cum, kind = random.random(), 0, 'red'
        for ftype, cfg in FIRECRACKER_TYPES.items():
            cum += cfg['probability']
            if rand <= cum:
                kind = ftype
                break

        lifetime_mult = self.level_cfg['lifetime_mult'] if self.level_cfg else 1.0
        self.firecrackers.append(Firecracker(
            x, y, kind, lifetime_mult=lifetime_mult))

    # ------------------------------------------------------------------
    def create_explosion(self, x, y, color, n=20):
        for _ in range(n):
            self.particles.append(Particle(x, y, color))

    # ------------------------------------------------------------------
    def _hit_firecracker(self, fc, now):
        """Score + effects for a hit firecracker."""
        if now - self.last_hit_time < 1500:
            self.combo += 1
        else:
            self.combo = 1
        self.last_hit_time = now

        pts = fc.points * (2 if self.combo >= 3 else 1)
        self.score += pts
        self.sounds[fc.kind].play()
        n_p = 40 if fc.kind == 'gold' else 20
        self.create_explosion(fc.x, fc.y, fc.color, n_p)
        self.firecrackers.remove(fc)

    # ------------------------------------------------------------------
    def _check_dwell(self, gaze_pos, now):
        """
        Eye-mode: nhìn vào pháo đủ DWELL_TIME_MS → hit.
        Trả về firecracker đang bị nhìn vào (hoặc None).
        """
        target_now = None
        for fc in self.firecrackers:
            if fc.is_clicked(gaze_pos):
                target_now = fc
                break   # lấy pháo trước nhất bị gazed

        if target_now is None:
            # Rời mắt khỏi pháo → reset dwell
            self._dwell_target = None
            self._dwell_start = 0
            return None

        if target_now is not self._dwell_target:
            # Nhìn sang pháo mới
            self._dwell_target = target_now
            self._dwell_start = now

        # Kiểm tra đủ thời gian chưa
        dwell_elapsed = now - self._dwell_start
        if dwell_elapsed >= DWELL_TIME_MS:
            fc = self._dwell_target
            self._dwell_target = None
            self._dwell_start = 0
            self._hit_firecracker(fc, now)

        return target_now   # trả về để vẽ progress ring

    # ------------------------------------------------------------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if self.game_over and event.key == pygame.K_r:
                    self.reset_game()
                if self.game_over and self.level_passed and event.key == pygame.K_n:
                    self.play_next_level()
        return True

    def play_next_level(self):
        """Move to the next level automatically."""
        if not self.level_cfg or not self.player_manager:
            return

        current_id = self.level_cfg['id']
        from hpny_game.core.config import LEVELS
        next_level = next(
            (l for l in LEVELS if l['id'] == current_id + 1), None)

        if next_level:
            self.level_cfg = next_level
            print(f"📍 Chuyển sang màn: {next_level['name']}")
            self.reset_game()
        else:
            print("🎉 Bạn đã hoàn thành tất cả các màn chơi!")

    # ------------------------------------------------------------------
    def update(self):
        # Tracker.update() là no-op cho EyeTracker (thread xử lý riêng)
        self.tracker.update()

        if self.game_over:
            return

        now = pygame.time.get_ticks()
        if now - self.start_time >= self.duration:
            self.game_over = True
            self.level_passed = self.score >= self.target_score
            if self.level_passed and self.player_manager and self.level_cfg:
                self.player_manager.unlock_level(self.level_cfg['id'] + 1)
                self.player_manager.update_high_score(
                    self.level_cfg['id'], self.score)
            return

        for star in self.stars:
            star.update()

        if now - self.last_spawn_time > self.spawn_interval:
            self.spawn_firecracker()
            self.last_spawn_time = now
            self.spawn_interval = max(400, self.spawn_interval - 2)

        for fc in self.firecrackers:
            fc.update()

        # ── Xử lý input theo chế độ ──────────────────────────────────
        gaze_pos = self.tracker.get_hand_position(SCREEN_WIDTH, SCREEN_HEIGHT)

        if self.mode == "eye":
            # Dwell-to-hit (không cần click)
            self._gazing_at = self._check_dwell(
                gaze_pos, now) if gaze_pos else None
        else:
            # Hand mode: click bình thường
            self._gazing_at = None
            if self.tracker.is_click_triggered() and gaze_pos:
                for fc in self.firecrackers[:]:
                    if fc.is_clicked(gaze_pos):
                        self._hit_firecracker(fc, now)
                        break

        # Xoá pháo hết hạn
        self.firecrackers = [fc for fc in self.firecrackers
                             if not fc.is_expired(now)]

        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if not p.is_dead()]

    # ------------------------------------------------------------------
    def _draw_dwell_ring(self, fc):
        """Vẽ vòng tròn progress xung quanh pháo đang bị nhìn vào."""
        if self._dwell_target is not fc:
            return
        elapsed = pygame.time.get_ticks() - self._dwell_start
        progress = min(1.0, elapsed / DWELL_TIME_MS)
        angle = -90                       # start từ 12 giờ
        sweep = int(360 * progress)
        r = fc.radius + 12

        # Nền mờ
        pygame.draw.circle(self.screen, (255, 255, 255),
                           (fc.x, fc.y), r, 2)

        # Arc (vẽ từng đoạn nhỏ)
        for deg in range(sweep):
            rad = math.radians(angle + deg)
            px = fc.x + int(r * math.cos(rad))
            py = fc.y + int(r * math.sin(rad))
            # Màu chuyển từ vàng → xanh lá khi đầy
            t = progress
            color = (
                int(GOLD[0] * (1 - t) + GREEN[0] * t),
                int(GOLD[1] * (1 - t) + GREEN[1] * t),
                int(GOLD[2] * (1 - t) + GREEN[2] * t),
            )
            pygame.draw.circle(self.screen, color, (px, py), 3)

    # ------------------------------------------------------------------
    def _camera_to_surface(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(rgb, (self.preview_w, self.preview_h))
        return pygame.surfarray.make_surface(np.transpose(resized, (1, 0, 2)))

    def draw_camera_preview(self):
        frame = self.tracker.get_camera_frame()
        if frame is None:
            return
        surf = self._camera_to_surface(frame)
        px = SCREEN_WIDTH - self.preview_w - 10
        py = SCREEN_HEIGHT - self.preview_h - 10
        pygame.draw.rect(self.screen, GOLD,
                         (px - 3, py - 3, self.preview_w + 6, self.preview_h + 6), 3)
        self.screen.blit(surf, (px, py))
        lbl = self.font_small.render(
            "TAY" if self.mode == "hand" else "MẮT 👁", True, GOLD)
        self.screen.blit(lbl, (px + 5, py + 5))

    # ------------------------------------------------------------------
    def draw_cursor(self):
        pos = self.tracker.get_hand_position(SCREEN_WIDTH, SCREEN_HEIGHT)
        if pos is None:
            return
        x, y = pos
        is_act = getattr(self.tracker, 'is_clicking', False) or \
            getattr(self.tracker, 'is_blinking', False)

        if self.mode == "eye":
            # Con trỏ nhỏ hình mắt (hình elips)
            pygame.draw.ellipse(self.screen, GOLD, (x - 16, y - 7, 32, 14), 2)
            pygame.draw.circle(self.screen, WHITE, (x, y), 4)
        else:
            if is_act:
                pygame.draw.circle(self.screen, RED,   (x, y), 15)
                pygame.draw.circle(self.screen, WHITE, (x, y), 15, 3)
            else:
                pygame.draw.circle(self.screen, GREEN, (x, y), 15, 3)
                pygame.draw.circle(self.screen, WHITE, (x, y), 5)

    # ------------------------------------------------------------------
    def draw(self):
        self.screen.fill(BG_COLOR)

        for star in self.stars:
            star.draw(self.screen)

        for p in self.particles:
            p.draw(self.screen)

        # Vẽ pháo + dwell ring
        for fc in self.firecrackers:
            fc.draw(self.screen)
            if self.mode == "eye":
                self._draw_dwell_ring(fc)

        self.draw_cursor()
        self.draw_ui()
        self.draw_camera_preview()

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    # ------------------------------------------------------------------
    def draw_ui(self):
        # Score
        s = f"Điểm: {self.score}"
        self.screen.blit(self.font_medium.render(s, True, BLACK), (22, 22))
        self.screen.blit(
            self.font_medium.render(
                s, True, GOLD if self.score > 0 else TEXT_COLOR),
            (20, 20))

        # Target - Shifted down a bit
        tr = f"Mục tiêu: {self.target_score}"
        self.screen.blit(self.font_small.render(tr, True, BLACK), (22, 62))
        tc_target = GREEN if self.score >= self.target_score else YELLOW
        self.screen.blit(self.font_small.render(tr, True, tc_target), (20, 60))

        # Time - Moved to right side with proper alignment
        if not self.game_over:
            now = pygame.time.get_ticks()
            rem = max(0, (self.duration - (now - self.start_time)) // 1000)
            ts = f"Thời gian: {rem}s"
            tc = RED if rem <= 10 else TEXT_COLOR
            t_surf = self.font_medium.render(ts, True, tc)
            t_rect = t_surf.get_rect(topright=(SCREEN_WIDTH - 20, 20))
            # Shadow
            t_shadow = self.font_medium.render(ts, True, BLACK)
            self.screen.blit(t_shadow, (t_rect.x + 2, t_rect.y + 2))
            self.screen.blit(t_surf, t_rect)

        # Combo - Moved to top-center but slightly lowered to avoid dwell ring
        if self.combo >= 3:
            now = pygame.time.get_ticks()
            if now - self.last_hit_time < 1500:
                c = self.font_medium.render(
                    f"COMBO ×{self.combo}!", True, ORANGE)
                # Positioned at y=130 to be away from dwell bar (y=60)
                self.screen.blit(c, c.get_rect(
                    center=(SCREEN_WIDTH // 2, 130)))

        # Player Name - Shifted slightly higher to avoid instruction text
        if self.player_manager and self.player_manager.current_player:
            p_text = f"Người chơi: {self.player_manager.current_player}"
            p_surf = self.font_small.render(p_text, True, GRAY)
            self.screen.blit(p_surf, (20, SCREEN_HEIGHT - 65))

        # Instruction
        inst = self.INSTRUCTIONS.get(self.mode, "")
        is_ = self.font_small.render(inst, True, BLUE)
        self.screen.blit(is_, is_.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 25)))

        # Eye mode: dwell hint bar (top-centre)
        if self.mode == "eye" and self._dwell_target is not None:
            elapsed = pygame.time.get_ticks() - self._dwell_start
            progress = min(1.0, elapsed / DWELL_TIME_MS)
            bar_w = 200
            bar_h = 10
            bar_x = SCREEN_WIDTH // 2 - bar_w // 2
            bar_y = 60
            pygame.draw.rect(self.screen, GRAY, (bar_x, bar_y,
                             bar_w, bar_h), border_radius=5)
            pygame.draw.rect(self.screen, GOLD,
                             (bar_x, bar_y, int(bar_w * progress), bar_h),
                             border_radius=5)
            lbl = self.font_small.render("Sắp đập!", True, GOLD)
            self.screen.blit(lbl, lbl.get_rect(
                center=(SCREEN_WIDTH // 2, bar_y - 14)))

    # ------------------------------------------------------------------
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        def _c(font, text, color, y):
            s = font.render(text, True, color)
            self.screen.blit(s, s.get_rect(center=(SCREEN_WIDTH // 2, y)))

        cy = SCREEN_HEIGHT // 2

        status_text = "MÀN CHƠI THÀNH CÔNG! 🎉" if self.level_passed else "KHÔNG ĐẠT MỤC TIÊU! 🧨"
        status_color = GREEN if self.level_passed else RED

        # Vertical distribution to prevent overlap - even more spaced
        _c(self.font_large, status_text, status_color, cy - 180)
        _c(self.font_medium, f"Màn: {self.level_cfg['name']}", GOLD, cy - 110)
        _c(self.font_large, f"Điểm: {self.score}", WHITE, cy - 40)
        _c(self.font_medium, f"Mục tiêu: {self.target_score}", GRAY, cy + 30)

        if self.level_passed:
            _c(self.font_medium, "MÀN MỚI ĐÃ MỞ KHÓA! 🔓", GREEN, cy + 80)
            _c(self.font_small, "Nhấn N để chơi Màn Tiếp Theo", YELLOW, cy + 130)
            _c(self.font_small, "Nhấn R để chơi lại màn này", WHITE, cy + 165)
        else:
            _c(self.font_small, "Nhấn R để thử lại màn này", WHITE, cy + 100)

        _c(self.font_small, "Nhấn ESC để thoát", WHITE, cy + 205)

    # ------------------------------------------------------------------
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        return True
