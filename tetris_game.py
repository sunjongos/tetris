#!/usr/bin/env python3
"""
터미널 테트리스 게임
curses 라이브러리를 사용한 완전한 테트리스 구현
"""

import curses
import random
import time

# 테트리스 블록 모양 정의 (테트로미노)
TETROMINOES = {
    'I': [
        [[1, 1, 1, 1]],
        [[1], [1], [1], [1]]
    ],
    'O': [
        [[1, 1],
         [1, 1]]
    ],
    'T': [
        [[0, 1, 0],
         [1, 1, 1]],
        [[1, 0],
         [1, 1],
         [1, 0]],
        [[1, 1, 1],
         [0, 1, 0]],
        [[0, 1],
         [1, 1],
         [0, 1]]
    ],
    'S': [
        [[0, 1, 1],
         [1, 1, 0]],
        [[1, 0],
         [1, 1],
         [0, 1]]
    ],
    'Z': [
        [[1, 1, 0],
         [0, 1, 1]],
        [[0, 1],
         [1, 1],
         [1, 0]]
    ],
    'J': [
        [[1, 0, 0],
         [1, 1, 1]],
        [[1, 1],
         [1, 0],
         [1, 0]],
        [[1, 1, 1],
         [0, 0, 1]],
        [[0, 1],
         [0, 1],
         [1, 1]]
    ],
    'L': [
        [[0, 0, 1],
         [1, 1, 1]],
        [[1, 0],
         [1, 0],
         [1, 1]],
        [[1, 1, 1],
         [1, 0, 0]],
        [[1, 1],
         [0, 1],
         [0, 1]]
    ]
}

# 색상 인덱스
COLORS = {
    'I': 1,  # 하늘색
    'O': 2,  # 노란색
    'T': 3,  # 보라색
    'S': 4,  # 초록색
    'Z': 5,  # 빨간색
    'J': 6,  # 파란색
    'L': 7,  # 주황색
}

BOARD_WIDTH = 10
BOARD_HEIGHT = 20
SIDEBAR_WIDTH = 16


class Tetromino:
    def __init__(self, shape_name):
        self.shape_name = shape_name
        self.rotations = TETROMINOES[shape_name]
        self.rotation_idx = 0
        self.color = COLORS[shape_name]
        self.x = BOARD_WIDTH // 2 - len(self.current_shape()[0]) // 2
        self.y = 0

    def current_shape(self):
        return self.rotations[self.rotation_idx]

    def rotate(self):
        self.rotation_idx = (self.rotation_idx + 1) % len(self.rotations)

    def rotate_back(self):
        self.rotation_idx = (self.rotation_idx - 1) % len(self.rotations)


class TetrisGame:
    def __init__(self):
        self.board = [[0] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)]
        self.board_colors = [[0] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)]
        self.score = 0
        self.lines_cleared = 0
        self.level = 1
        self.game_over = False
        self.paused = False
        self.current_piece = self._new_piece()
        self.next_piece = self._new_piece()
        self.fall_time = 0
        self.fall_speed = 0.5  # 초

    def _new_piece(self):
        return Tetromino(random.choice(list(TETROMINOES.keys())))

    def _is_valid_position(self, piece, x=None, y=None):
        if x is None:
            x = piece.x
        if y is None:
            y = piece.y
        shape = piece.current_shape()
        for row_idx, row in enumerate(shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    new_x = x + col_idx
                    new_y = y + row_idx
                    if new_x < 0 or new_x >= BOARD_WIDTH:
                        return False
                    if new_y >= BOARD_HEIGHT:
                        return False
                    if new_y >= 0 and self.board[new_y][new_x]:
                        return False
        return True

    def _place_piece(self):
        shape = self.current_piece.current_shape()
        for row_idx, row in enumerate(shape):
            for col_idx, cell in enumerate(row):
                if cell:
                    x = self.current_piece.x + col_idx
                    y = self.current_piece.y + row_idx
                    if 0 <= y < BOARD_HEIGHT and 0 <= x < BOARD_WIDTH:
                        self.board[y][x] = 1
                        self.board_colors[y][x] = self.current_piece.color

    def _clear_lines(self):
        lines_to_clear = []
        for row_idx in range(BOARD_HEIGHT):
            if all(self.board[row_idx]):
                lines_to_clear.append(row_idx)

        for row_idx in lines_to_clear:
            del self.board[row_idx]
            del self.board_colors[row_idx]
            self.board.insert(0, [0] * BOARD_WIDTH)
            self.board_colors.insert(0, [0] * BOARD_WIDTH)

        count = len(lines_to_clear)
        if count == 1:
            self.score += 100 * self.level
        elif count == 2:
            self.score += 300 * self.level
        elif count == 3:
            self.score += 500 * self.level
        elif count == 4:
            self.score += 800 * self.level  # 테트리스!

        self.lines_cleared += count
        self.level = self.lines_cleared // 10 + 1
        self.fall_speed = max(0.05, 0.5 - (self.level - 1) * 0.05)

        return count

    def move_left(self):
        if self._is_valid_position(self.current_piece, x=self.current_piece.x - 1):
            self.current_piece.x -= 1

    def move_right(self):
        if self._is_valid_position(self.current_piece, x=self.current_piece.x + 1):
            self.current_piece.x += 1

    def move_down(self):
        if self._is_valid_position(self.current_piece, y=self.current_piece.y + 1):
            self.current_piece.y += 1
            return True
        else:
            self._place_piece()
            self._clear_lines()
            self.current_piece = self.next_piece
            self.next_piece = self._new_piece()
            if not self._is_valid_position(self.current_piece):
                self.game_over = True
            return False

    def hard_drop(self):
        while self._is_valid_position(self.current_piece, y=self.current_piece.y + 1):
            self.current_piece.y += 1
        self.move_down()

    def rotate(self):
        self.current_piece.rotate()
        if not self._is_valid_position(self.current_piece):
            # 벽 킥 시도
            for dx in [1, -1, 2, -2]:
                if self._is_valid_position(self.current_piece, x=self.current_piece.x + dx):
                    self.current_piece.x += dx
                    return
            self.current_piece.rotate_back()

    def get_ghost_y(self):
        """유령 블록 위치 계산"""
        ghost_y = self.current_piece.y
        while self._is_valid_position(self.current_piece, y=ghost_y + 1):
            ghost_y += 1
        return ghost_y

    def update(self, delta_time):
        if self.game_over or self.paused:
            return
        self.fall_time += delta_time
        if self.fall_time >= self.fall_speed:
            self.fall_time = 0
            self.move_down()


def draw_board(stdscr, game, board_y, board_x):
    """게임 보드 그리기"""
    # 보드 테두리
    for row in range(BOARD_HEIGHT + 2):
        stdscr.addch(board_y + row, board_x - 1, '|')
        stdscr.addch(board_y + row, board_x + BOARD_WIDTH * 2, '|')
    for col in range(BOARD_WIDTH * 2 + 2):
        stdscr.addch(board_y + BOARD_HEIGHT + 1, board_x - 1 + col, '-')

    # 유령 블록 그리기
    ghost_y = game.get_ghost_y()
    shape = game.current_piece.current_shape()
    for row_idx, row in enumerate(shape):
        for col_idx, cell in enumerate(row):
            if cell:
                draw_y = board_y + ghost_y + row_idx
                draw_x = board_x + (game.current_piece.x + col_idx) * 2
                if 0 <= draw_y < board_y + BOARD_HEIGHT:
                    try:
                        stdscr.addstr(draw_y, draw_x, '[]',
                                      curses.color_pair(8) | curses.A_DIM)
                    except curses.error:
                        pass

    # 보드 블록 그리기
    for row_idx in range(BOARD_HEIGHT):
        for col_idx in range(BOARD_WIDTH):
            draw_y = board_y + row_idx
            draw_x = board_x + col_idx * 2
            if game.board[row_idx][col_idx]:
                color = game.board_colors[row_idx][col_idx]
                try:
                    stdscr.addstr(draw_y, draw_x, '[]',
                                  curses.color_pair(color) | curses.A_BOLD)
                except curses.error:
                    pass
            else:
                try:
                    stdscr.addstr(draw_y, draw_x, '  ')
                except curses.error:
                    pass

    # 현재 블록 그리기
    for row_idx, row in enumerate(shape):
        for col_idx, cell in enumerate(row):
            if cell:
                draw_y = board_y + game.current_piece.y + row_idx
                draw_x = board_x + (game.current_piece.x + col_idx) * 2
                if 0 <= draw_y < board_y + BOARD_HEIGHT:
                    try:
                        stdscr.addstr(draw_y, draw_x, '[]',
                                      curses.color_pair(game.current_piece.color) | curses.A_BOLD)
                    except curses.error:
                        pass


def draw_sidebar(stdscr, game, sidebar_y, sidebar_x):
    """사이드바 (다음 블록, 점수 등) 그리기"""
    # 타이틀
    try:
        stdscr.addstr(sidebar_y, sidebar_x, '┌─ TETRIS ─┐', curses.A_BOLD)
        stdscr.addstr(sidebar_y + 1, sidebar_x, '│          │')

        # 점수
        stdscr.addstr(sidebar_y + 2, sidebar_x, f'│ Score    │', curses.A_BOLD)
        stdscr.addstr(sidebar_y + 3, sidebar_x, f'│ {game.score:<8} │')

        # 레벨
        stdscr.addstr(sidebar_y + 4, sidebar_x, f'│ Level    │', curses.A_BOLD)
        stdscr.addstr(sidebar_y + 5, sidebar_x, f'│ {game.level:<8} │')

        # 줄 수
        stdscr.addstr(sidebar_y + 6, sidebar_x, f'│ Lines    │', curses.A_BOLD)
        stdscr.addstr(sidebar_y + 7, sidebar_x, f'│ {game.lines_cleared:<8} │')

        stdscr.addstr(sidebar_y + 8, sidebar_x, '│          │')

        # 다음 블록
        stdscr.addstr(sidebar_y + 9, sidebar_x, '│  NEXT:   │', curses.A_BOLD)

        # 다음 블록 미리보기
        next_shape = game.next_piece.current_shape()
        for row_idx in range(4):
            line = '│  '
            for col_idx in range(4):
                if row_idx < len(next_shape) and col_idx < len(next_shape[0]):
                    if next_shape[row_idx][col_idx]:
                        line += '[]'
                    else:
                        line += '  '
                else:
                    line += '  '
            line += '  │'
            stdscr.addstr(sidebar_y + 10 + row_idx, sidebar_x, line,
                          curses.color_pair(game.next_piece.color) | curses.A_BOLD)

        stdscr.addstr(sidebar_y + 14, sidebar_x, '│          │')
        stdscr.addstr(sidebar_y + 15, sidebar_x, '│ Controls │', curses.A_BOLD)
        stdscr.addstr(sidebar_y + 16, sidebar_x, '│ ←→ Move  │')
        stdscr.addstr(sidebar_y + 17, sidebar_x, '│ ↑  Rotate│')
        stdscr.addstr(sidebar_y + 18, sidebar_x, '│ ↓  Soft  │')
        stdscr.addstr(sidebar_y + 19, sidebar_x, '│ SP Hard  │')
        stdscr.addstr(sidebar_y + 20, sidebar_x, '│ P  Pause │')
        stdscr.addstr(sidebar_y + 21, sidebar_x, '│ Q  Quit  │')
        stdscr.addstr(sidebar_y + 22, sidebar_x, '└──────────┘')
    except curses.error:
        pass


def draw_game_over(stdscr, game, board_y, board_x):
    """게임 오버 화면"""
    msg1 = "GAME OVER"
    msg2 = f"Score: {game.score}"
    msg3 = "Press R to restart"
    msg4 = "Press Q to quit"

    center_y = board_y + BOARD_HEIGHT // 2 - 2
    center_x = board_x + BOARD_WIDTH - len(msg1)

    try:
        stdscr.addstr(center_y, center_x, msg1,
                      curses.color_pair(5) | curses.A_BOLD | curses.A_BLINK)
        stdscr.addstr(center_y + 1, board_x + BOARD_WIDTH - len(msg2), msg2, curses.A_BOLD)
        stdscr.addstr(center_y + 2, board_x + BOARD_WIDTH - len(msg3), msg3)
        stdscr.addstr(center_y + 3, board_x + BOARD_WIDTH - len(msg4), msg4)
    except curses.error:
        pass


def draw_pause(stdscr, board_y, board_x):
    """일시정지 화면"""
    msg = "  PAUSED  "
    msg2 = "Press P to resume"
    center_y = board_y + BOARD_HEIGHT // 2 - 1
    center_x = board_x + BOARD_WIDTH - len(msg)
    try:
        stdscr.addstr(center_y, center_x, msg,
                      curses.color_pair(2) | curses.A_BOLD | curses.A_REVERSE)
        stdscr.addstr(center_y + 1, board_x + BOARD_WIDTH - len(msg2), msg2)
    except curses.error:
        pass


def main(stdscr):
    # 커서 숨기기
    curses.curs_set(0)
    stdscr.nodelay(1)
    stdscr.timeout(50)  # 50ms 타임아웃

    # 색상 초기화
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN, -1)     # I
    curses.init_pair(2, curses.COLOR_YELLOW, -1)   # O
    curses.init_pair(3, curses.COLOR_MAGENTA, -1)  # T
    curses.init_pair(4, curses.COLOR_GREEN, -1)    # S
    curses.init_pair(5, curses.COLOR_RED, -1)      # Z
    curses.init_pair(6, curses.COLOR_BLUE, -1)     # J
    curses.init_pair(7, curses.COLOR_WHITE, -1)    # L
    curses.init_pair(8, curses.COLOR_WHITE, -1)    # Ghost

    # 화면 크기 확인
    max_y, max_x = stdscr.getmaxyx()
    board_height_needed = BOARD_HEIGHT + 3
    board_width_needed = BOARD_WIDTH * 2 + SIDEBAR_WIDTH + 4

    if max_y < board_height_needed or max_x < board_width_needed:
        stdscr.addstr(0, 0, f"Terminal too small! Need {board_width_needed}x{board_height_needed}")
        stdscr.refresh()
        time.sleep(2)
        return

    # 보드 위치 (중앙 정렬)
    board_y = (max_y - BOARD_HEIGHT) // 2
    board_x = (max_x - BOARD_WIDTH * 2 - SIDEBAR_WIDTH) // 2
    sidebar_x = board_x + BOARD_WIDTH * 2 + 3

    game = TetrisGame()
    last_time = time.time()

    while True:
        current_time = time.time()
        delta_time = current_time - last_time
        last_time = current_time

        # 입력 처리
        key = stdscr.getch()

        if key == ord('q') or key == ord('Q'):
            break
        elif key == ord('r') or key == ord('R'):
            game = TetrisGame()
        elif key == ord('p') or key == ord('P'):
            game.paused = not game.paused
        elif not game.game_over and not game.paused:
            if key == curses.KEY_LEFT:
                game.move_left()
            elif key == curses.KEY_RIGHT:
                game.move_right()
            elif key == curses.KEY_DOWN:
                game.move_down()
            elif key == curses.KEY_UP:
                game.rotate()
            elif key == ord(' '):
                game.hard_drop()

        # 게임 업데이트
        game.update(delta_time)

        # 화면 그리기
        stdscr.clear()

        # 배경 타이틀
        title = "★ TERMINAL TETRIS ★"
        try:
            stdscr.addstr(board_y - 2, board_x + BOARD_WIDTH - len(title) // 2,
                          title, curses.color_pair(2) | curses.A_BOLD)
        except curses.error:
            pass

        draw_board(stdscr, game, board_y, board_x)
        draw_sidebar(stdscr, game, board_y, sidebar_x)

        if game.game_over:
            draw_game_over(stdscr, game, board_y, board_x)
        elif game.paused:
            draw_pause(stdscr, board_y, board_x)

        stdscr.refresh()

    # 최종 점수 출력
    stdscr.clear()
    stdscr.addstr(max_y // 2 - 1, max_x // 2 - 10,
                  f"Thanks for playing!", curses.A_BOLD)
    stdscr.addstr(max_y // 2, max_x // 2 - 10,
                  f"Final Score: {game.score}", curses.A_BOLD)
    stdscr.addstr(max_y // 2 + 1, max_x // 2 - 10,
                  f"Lines: {game.lines_cleared}  Level: {game.level}")
    stdscr.refresh()
    time.sleep(2)


if __name__ == '__main__':
    curses.wrapper(main)
