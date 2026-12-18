import sys
import pygame

# 게임 설정
GRID_SIZE = 5
CELL_SIZE = 100
MARGIN = 60
HEADER_HEIGHT = 110
FOOTER_HEIGHT = 70

BOARD_SIZE = GRID_SIZE * CELL_SIZE
WIDTH = BOARD_SIZE + MARGIN * 2
HEIGHT = HEADER_HEIGHT + BOARD_SIZE + FOOTER_HEIGHT

# 색상
BG_COLOR = (242, 226, 196)
BOARD_BG = (222, 184, 135)
GRID_COLOR = (92, 64, 51)
TEXT_COLOR = (40, 30, 20)
BLACK_STONE = (30, 30, 35)
WHITE_STONE = (248, 248, 245)
WHITE_BORDER = (160, 160, 155)
HIGHLIGHT_MOVE = (255, 193, 7)      # 다음으로 옮길 돌 강조 (노란 테두리)
HIGHLIGHT_WIN = (46, 204, 113)      # 승리한 4목 강조 (초록 테두리)
HOVER_COLOR = (100, 149, 237, 90)
BTN_COLOR = (70, 52, 42)
BTN_HOVER = (100, 76, 62)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("5x5 Cyclic 4-in-a-Row")
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("arial", 28, bold=True)
        self.info_font = pygame.font.SysFont("arial", 20)
        self.stone_font = pygame.font.SysFont("arial", 30, bold=True)
        self.btn_font = pygame.font.SysFont("arial", 18, bold=True)

        self.restart_rect = pygame.Rect(WIDTH // 2 - 70, HEIGHT - 52, 140, 36)
        self.reset()

    def reset(self):
        self.board = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        # positions[player][stone_num] = (row, col)
        self.positions = {1: {}, 2: {}}
        self.placed_count = {1: 0, 2: 0}
        self.next_stone = {1: 1, 2: 1}
        self.current_player = 1  # 1: Black, 2: White
        self.winner = None
        self.winning_cells = []

    def get_cell_from_mouse(self, pos):
        mx, my = pos
        bx = mx - MARGIN
        by = my - HEADER_HEIGHT
        if 0 <= bx < BOARD_SIZE and 0 <= by < BOARD_SIZE:
            col = bx // CELL_SIZE
            row = by // CELL_SIZE
            return row, col
        return None

    def get_cell_center(self, row, col):
        cx = MARGIN + col * CELL_SIZE + CELL_SIZE // 2
        cy = HEADER_HEIGHT + row * CELL_SIZE + CELL_SIZE // 2
        return cx, cy

    def check_win(self, player):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                for dr, dc in directions:
                    cells = []
                    for k in range(4):
                        nr, nc = r + k * dr, c + k * dc
                        if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                            cell = self.board[nr][nc]
                            if cell is not None and cell[0] == player:
                                cells.append((nr, nc))
                            else:
                                break
                        else:
                            break
                    if len(cells) == 4:
                        return cells
        return []

    def handle_click(self, pos):
        if self.restart_rect.collidepoint(pos):
            self.reset()
            return

        if self.winner is not None:
            return

        cell = self.get_cell_from_mouse(pos)
        if cell is None:
            return

        row, col = cell
        # 이미 돌이 있는 칸에는 놓거나 옮길 수 없음
        if self.board[row][col] is not None:
            return

        player = self.current_player
        num = self.next_stone[player]

        if self.placed_count[player] < 5:
            # 1단계: 새 돌 배치
            self.board[row][col] = (player, num)
            self.positions[player][num] = (row, col)
            self.placed_count[player] += 1
        else:
            # 2단계: 기존 돌을 순서대로 이동
            old_r, old_c = self.positions[player][num]
            self.board[old_r][old_c] = None
            self.board[row][col] = (player, num)
            self.positions[player][num] = (row, col)

        # 다음 차례에 쓸/옮길 돌 번호 순환 (1 -> 2 -> 3 -> 4 -> 5 -> 1)
        self.next_stone[player] = (num % 5) + 1

        # 승리 판정
        win_cells = self.check_win(player)
        if win_cells:
            self.winner = player
            self.winning_cells = win_cells
        else:
            self.current_player = 2 if player == 1 else 1

    def draw(self):
        self.screen.fill(BG_COLOR)

        # 상단 상태 표시
        if self.winner is not None:
            winner_name = "Player 1 (Black)" if self.winner == 1 else "Player 2 (White)"
            title_surf = self.title_font.render(f"{winner_name} Wins!", True, HIGHLIGHT_WIN)
            info_surf = self.info_font.render("Press Restart or [R] to play again", True, TEXT_COLOR)
        else:
            p_name = "Player 1 (Black)" if self.current_player == 1 else "Player 2 (White)"
            num = self.next_stone[self.current_player]
            action = "PLACE" if self.placed_count[self.current_player] < 5 else "MOVE"
            title_surf = self.title_font.render(f"{p_name}'s Turn", True, TEXT_COLOR)
            info_surf = self.info_font.render(
                f"Action: {action} Stone #{num} to an empty square", True, TEXT_COLOR
            )

        self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 38)))
        self.screen.blit(info_surf, info_surf.get_rect(center=(WIDTH // 2, 76)))

        # 보드 배경
        board_rect = pygame.Rect(MARGIN, HEADER_HEIGHT, BOARD_SIZE, BOARD_SIZE)
        pygame.draw.rect(self.screen, BOARD_BG, board_rect)
        pygame.draw.rect(self.screen, GRID_COLOR, board_rect, 3)

        # 격자선
        for i in range(1, GRID_SIZE):
            x = MARGIN + i * CELL_SIZE
            y = HEADER_HEIGHT + i * CELL_SIZE
            pygame.draw.line(self.screen, GRID_COLOR, (x, HEADER_HEIGHT), (x, HEADER_HEIGHT + BOARD_SIZE), 2)
            pygame.draw.line(self.screen, GRID_COLOR, (MARGIN, y), (MARGIN + BOARD_SIZE, y), 2)

        # 마우스 호버 표시 (빈 칸)
        if self.winner is None:
            hover = self.get_cell_from_mouse(pygame.mouse.get_pos())
            if hover is not None and self.board[hover[0]][hover[1]] is None:
                hr, hc = hover
                hover_surf = pygame.Surface((CELL_SIZE - 4, CELL_SIZE - 4), pygame.SRCALPHA)
                hover_surf.fill(HOVER_COLOR)
                self.screen.blit(hover_surf, (MARGIN + hc * CELL_SIZE + 2, HEADER_HEIGHT + hr * CELL_SIZE + 2))

        # 돌 그리기
        move_target = None
        if self.winner is None and self.placed_count[self.current_player] == 5:
            move_target = self.positions[self.current_player][self.next_stone[self.current_player]]

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                cell = self.board[r][c]
                if cell is None:
                    continue
                player, num = cell
                cx, cy = self.get_cell_center(r, c)
                radius = CELL_SIZE // 2 - 12

                # 강조 테두리 (승리한 돌 / 이번에 옮길 돌)
                if (r, c) in self.winning_cells:
                    pygame.draw.circle(self.screen, HIGHLIGHT_WIN, (cx, cy), radius + 6, 5)
                elif move_target == (r, c):
                    pygame.draw.circle(self.screen, HIGHLIGHT_MOVE, (cx, cy), radius + 6, 5)

                # 돌 본체
                if player == 1:
                    pygame.draw.circle(self.screen, BLACK_STONE, (cx, cy), radius)
                    num_color = WHITE_STONE
                else:
                    pygame.draw.circle(self.screen, WHITE_STONE, (cx, cy), radius)
                    pygame.draw.circle(self.screen, WHITE_BORDER, (cx, cy), radius, 2)
                    num_color = BLACK_STONE

                # 돌 번호 표시
                num_surf = self.stone_font.render(str(num), True, num_color)
                self.screen.blit(num_surf, num_surf.get_rect(center=(cx, cy)))

        # 하단 재시작 버튼
        mouse_pos = pygame.mouse.get_pos()
        btn_color = BTN_HOVER if self.restart_rect.collidepoint(mouse_pos) else BTN_COLOR
        pygame.draw.rect(self.screen, btn_color, self.restart_rect, border_radius=8)
        btn_text = self.btn_font.render("Restart (R)", True, (255, 255, 255))
        self.screen.blit(btn_text, btn_text.get_rect(center=self.restart_rect.center))

        pygame.display.flip()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.reset()

            self.draw()
            self.clock.tick(60)


if __name__ == "__main__":
    Game().run()
