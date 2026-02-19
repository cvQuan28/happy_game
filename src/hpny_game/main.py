#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ĐẬP PHÁO TẾT 🧨 - Multi-control Edition
Entry point – chọn chế độ điều khiển khi khởi động
"""

import pygame
import sys
import cv2

from hpny_game.core.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    HAND_DETECTION_CONFIDENCE, HAND_TRACKING_CONFIDENCE,
    MAX_NUM_HANDS, CAMERA_WIDTH, CAMERA_HEIGHT,
    LEVELS
)
from hpny_game.core.game import Game
from hpny_game.core.player_manager import PlayerManager


# ─────────────────────────────────────────────
# Hằng chọn chế độ
# ─────────────────────────────────────────────
MODE_HAND = "hand"
MODE_EYE = "eye"


# ─────────────────────────────────────────────
# Menu chọn chế độ (pygame)
# ─────────────────────────────────────────────
MENU_BG = (20, 30, 50)
GOLD = (255, 215, 0)
WHITE = (255, 255, 255)
GRAY = (160, 160, 160)
HIGHLIGHT = (255, 80,  80)
RED = (220, 20, 60)


def show_mode_menu(screen):
    """
    Hiển thị menu chọn chế độ.
    Trả về MODE_HAND, MODE_EYE, hoặc None (thoát).
    """
    font_title = pygame.font.SysFont('arial', 52, bold=True)
    font_option = pygame.font.SysFont('arial', 36, bold=True)
    font_hint = pygame.font.SysFont('arial', 22)

    options = [
        (MODE_HAND, "✋  Điều khiển bằng TAY",
         "Chụm ngón cái + ngón trỏ để đập pháo"),
        (MODE_EYE,  "👁  Điều khiển bằng MẮT",
         "Nhìn vào pháo, nháy mắt để đập"),
    ]
    selected = 0
    clock = pygame.time.Clock()

    while True:
        screen.fill(MENU_BG)

        # ── tiêu đề ──
        title = font_title.render("ĐẬP PHÁO TẾT 🧨", True, GOLD)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 100)))

        sub = font_hint.render("Chọn chế độ điều khiển", True, GRAY)
        screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 160)))

        # ── các lựa chọn ──
        for i, (mode, label, hint) in enumerate(options):
            y_base = 250 + i * 130
            is_sel = i == selected
            box_color = HIGHLIGHT if is_sel else (40, 55, 80)
            border_color = GOLD if is_sel else GRAY

            rect = pygame.Rect(SCREEN_WIDTH // 2 - 280, y_base - 20, 560, 90)
            pygame.draw.rect(screen, box_color, rect, border_radius=14)
            pygame.draw.rect(screen, border_color, rect, 3, border_radius=14)

            label_surf = font_option.render(
                label, True, WHITE if is_sel else GRAY)
            hint_surf = font_hint.render(hint, True, GRAY)
            screen.blit(label_surf, label_surf.get_rect(
                center=(SCREEN_WIDTH // 2, y_base + 15)))
            screen.blit(hint_surf,  hint_surf.get_rect(
                center=(SCREEN_WIDTH // 2, y_base + 55)))

        # ── hướng dẫn phím ──
        keys_hint = font_hint.render(
            "↑ ↓  Di chuyển    ENTER  Xác nhận    ESC  Thoát", True, GRAY)
        screen.blit(keys_hint, keys_hint.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50)))

        pygame.display.flip()

        # ── sự kiện ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(options)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(options)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return options[selected][0]

            # Mouse hover / click
            if event.type == pygame.MOUSEMOTION:
                mx, my = event.pos
                for i, (_, _, _) in enumerate(options):
                    y_base = 250 + i * 130
                    r = pygame.Rect(SCREEN_WIDTH // 2 - 280,
                                    y_base - 20, 560, 90)
                    if r.collidepoint(mx, my):
                        selected = i

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for i, (mode, _, _) in enumerate(options):
                    y_base = 250 + i * 130
                    r = pygame.Rect(SCREEN_WIDTH // 2 - 280,
                                    y_base - 20, 560, 90)
                    if r.collidepoint(mx, my):
                        return mode

        clock.tick(60)


def get_player_info(screen):
    """
    Hiển thị màn hình nhập tên người chơi (Không bắt buộc).
    """
    font_title = pygame.font.SysFont('arial', 42, bold=True)
    font_input = pygame.font.SysFont('arial', 36)
    font_hint = pygame.font.SysFont('arial', 22)

    name = ""
    clock = pygame.time.Clock()

    while True:
        screen.fill(MENU_BG)

        title = font_title.render("NHẬP TÊN NGƯỜI CHƠI", True, GOLD)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 150)))

        hint = font_hint.render("(Nhấn ENTER để bỏ qua)", True, GRAY)
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, 210)))

        # Box nhập liệu
        input_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, 280, 400, 60)
        pygame.draw.rect(screen, (40, 55, 80), input_rect, border_radius=10)
        pygame.draw.rect(screen, GOLD, input_rect, 2, border_radius=10)

        name_surf = font_input.render(name, True, WHITE)
        screen.blit(name_surf, (input_rect.x + 10, input_rect.y + 10))

        # Nháy con trỏ
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            cursor_rect = pygame.Rect(
                input_rect.x + 15 + name_surf.get_width(), input_rect.y + 10, 2, 40)
            pygame.draw.rect(screen, WHITE, cursor_rect)

        instructions = font_hint.render(
            "Sử dụng bàn phím để nhập tên", True, GRAY)
        screen.blit(instructions, instructions.get_rect(
            center=(SCREEN_WIDTH // 2, 400)))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return name.strip() if name.strip() else "Người chơi"
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif len(name) < 15:
                    if event.unicode.isalnum() or event.unicode == ' ':
                        name += event.unicode
        clock.tick(60)


def show_level_menu(screen, player_manager):
    """
    Hiển thị menu chọn Level.
    Chỉ cho phép chọn level đã unlock.
    """
    font_title = pygame.font.SysFont('arial', 52, bold=True)
    font_level = pygame.font.SysFont('arial', 32, bold=True)
    font_hint = pygame.font.SysFont('arial', 20)

    selected = 0
    clock = pygame.time.Clock()

    while True:
        screen.fill(MENU_BG)

        title = font_title.render("CHỌN MÀN CHƠI", True, GOLD)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 80)))

        # Hiển thị các level
        for i, level in enumerate(LEVELS):
            y_base = 180 + i * 80
            is_sel = i == selected
            is_unlocked = player_manager.is_level_unlocked(level['id'])

            color = WHITE if is_unlocked else GRAY
            box_color = HIGHLIGHT if is_sel else (40, 55, 80)
            if not is_unlocked:
                box_color = (30, 30, 30)

            rect = pygame.Rect(SCREEN_WIDTH // 2 - 250, y_base - 10, 500, 60)
            pygame.draw.rect(screen, box_color, rect, border_radius=10)
            if is_sel:
                pygame.draw.rect(screen, GOLD, rect, 3, border_radius=10)

            # Icon khóa nếu chưa mở
            prefix = "🔓 " if is_unlocked else "🔒 "
            lvl_text = f"{prefix}Màn {level['id']}: {level['name']}"
            lvl_surf = font_level.render(lvl_text, True, color)
            screen.blit(lvl_surf, (rect.x + 20, rect.y + 10))

            target_text = f"Mục tiêu: {level['target_score']}"
            target_surf = font_hint.render(
                target_text, True, GOLD if is_unlocked else GRAY)
            # Align target text to the right side of the box
            target_rect = target_surf.get_rect(
                midright=(rect.right - 20, rect.centery))
            screen.blit(target_surf, target_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(LEVELS)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(LEVELS)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if player_manager.is_level_unlocked(LEVELS[selected]['id']):
                        return LEVELS[selected]

            if event.type == pygame.MOUSEMOTION:
                mx, my = event.pos
                for i in range(len(LEVELS)):
                    y_base = 180 + i * 80
                    r = pygame.Rect(SCREEN_WIDTH // 2 - 250,
                                    y_base - 10, 500, 60)
                    if r.collidepoint(mx, my):
                        selected = i

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for i in range(len(LEVELS)):
                    y_base = 180 + i * 80
                    r = pygame.Rect(SCREEN_WIDTH // 2 - 250,
                                    y_base - 10, 500, 60)
                    if r.collidepoint(mx, my):
                        if player_manager.is_level_unlocked(LEVELS[i]['id']):
                            return LEVELS[i]
        clock.tick(60)


# ─────────────────────────────────────────────
# Khởi tạo tracker theo chế độ
# ─────────────────────────────────────────────
def create_tracker(mode):
    """Tạo tracker phù hợp và start camera."""
    if mode == MODE_EYE:
        from hpny_game.sensors.eye_tracker import EyeTracker
        print("\n[EYE MODE] Đang khởi động eye tracker...")
        tracker = EyeTracker(
            detection_confidence=HAND_DETECTION_CONFIDENCE,
            tracking_confidence=HAND_TRACKING_CONFIDENCE,
        )
    else:
        from hpny_game.sensors.hand_tracker import HandTracker
        print("\n[HAND MODE] Đang khởi động hand tracker...")
        tracker = HandTracker(
            detection_confidence=HAND_DETECTION_CONFIDENCE,
            tracking_confidence=HAND_TRACKING_CONFIDENCE,
            max_hands=MAX_NUM_HANDS,
        )

    tracker.start_camera(camera_id=0, width=CAMERA_WIDTH, height=CAMERA_HEIGHT)
    print("✓ Camera sẵn sàng!")
    return tracker


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main():
    print("=" * 55)
    print(" ĐẬP PHÁO TẾT 🧨 – Multi-control Edition")
    print("=" * 55)

    # ── Khởi pygame ──
    pygame.init()
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("ĐẬP PHÁO TẾT 🧨")

    # ── Player Profile ──
    player_manager = PlayerManager()
    player_name = get_player_info(screen)
    player_manager.get_or_create_player(player_name)

    # ── Menu chọn chế độ ──
    mode = show_mode_menu(screen)
    if mode is None:
        pygame.quit()
        sys.exit()

    # ── Menu chọn level ──
    level_cfg = show_level_menu(screen, player_manager)
    if level_cfg is None:
        pygame.quit()
        sys.exit()

    # ── Tạo tracker ──
    tracker = None
    try:
        tracker = create_tracker(mode)
    except Exception as e:
        print(f"\n✗ Lỗi khi khởi động tracker: {e}")
        print("  Kiểm tra camera và cài đặt thư viện.")
        pygame.quit()
        sys.exit(1)

    # ── Chạy game ──
    try:
        game = Game(tracker, mode=mode, level_cfg=level_cfg,
                    player_manager=player_manager)
        print(
            f"\n🎮 Bắt đầu chơi! Chế độ: {'TAY' if mode == MODE_HAND else 'MẮT'}")
        print(
            f"📍 Màn chơi: {level_cfg['name']} - Target: {level_cfg['target_score']}\n")
        game.run()
    except Exception as e:
        import traceback
        print(f"\n✗ Lỗi khi chạy game: {e}")
        traceback.print_exc()
    finally:
        if tracker:
            tracker.release()
        cv2.destroyAllWindows()
        pygame.quit()
        print("\n✓ Đã thoát game.")
        sys.exit()


if __name__ == "__main__":
    main()
