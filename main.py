import os
import platform
from random import randint
import sys

if platform.system() == "Windows":
    import msvcrt
else:
    import termios
    import tty

DIFFICULTIES = {
    'easy': (8, 4),
    'normal': (16, 10),
    'hard': (32, 100)
}

def clear(message: str = None) -> None:
    os.system('cls' if platform.system() == 'Windows' else 'clear')
    if message: print(message)

def get_answer(message: str, correct_answers: list) -> str:
    try:
        while True:
            answer = input(message)
            if answer.lower() in correct_answers:
                return answer
            
            clear()
    except:
        clear('Выключение программы...')
        quit()

class Mine:
    SYMBOLS = [
        (0, '⬛'),
        (1, '1️⃣ '),
        (2, '2️⃣ '),
        (3, '3️⃣ '),
        (4, '4️⃣ '),
        (5, '5️⃣ '),
        (6, '6️⃣ '),
        (7, '7️⃣ '),
        (8, '8️⃣ '),
        (9, '💣'),
        (-1, '⬜'),
        (-2, '🚩')
    ]
    
    def __init__(self, difficult: str):
        self.difficult = difficult
        self.size, self.mines = DIFFICULTIES[difficult]
        self.width = self.height = self.size
        self.table = self._gen_table()
        self.player_table = [[-1 for _ in range(self.size)] for _ in range(self.size)]
        self.cursor_x = 0
        self.cursor_y = 0
        self.game_over = False
        self.win = False

    def render(self):
        for y in range(self.size):
            text = ''
            for x in range(self.size):
                if x == self.cursor_x and y == self.cursor_y:
                    text += '🔳' if self.player_table[y][x] == -1 else '🔲'
                    continue
                    
                data = ' '
                for old_symbol, new_symbol in self.SYMBOLS:
                    if self.player_table[y][x] == old_symbol:
                        data = new_symbol
                        break

                text += data
            print(text)
        
        print("\nУправление:")
        print("Стрелки - перемещение")
        print("Enter - открыть клетку")
        print("Backspace - поставить/убрать флаг")
        print("Q - выйти")

    def _gen_table(self) -> list:
        def get_random_cords_mine(cords: list):
            if len(cords) == self.mines: return cords
            x = randint(0, self.size-1)
            y = randint(0, self.size-1)
            if (x, y) in cords:
                return get_random_cords_mine(cords)
            
            cords.append((x, y))
            return get_random_cords_mine(cords)
        
        def check_near_mines(x, y) -> int:
            if (x, y) in mine_cords: 
                return 9
                
            mine_count = 0
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.size and 0 <= ny < self.size:
                        if (nx, ny) in mine_cords:
                            mine_count += 1
            return mine_count
        
        mine_cords = get_random_cords_mine([])
        table = [[0 for _ in range(self.size)] for _ in range(self.size)]

        for y in range(self.size):
            for x in range(self.size):
                table[y][x] = check_near_mines(x, y)
                
        return table

    def open_cell(self, x, y):
        if self.player_table[y][x] == -2:
            return
            
        if self.table[y][x] == 9:
            self.game_over = True
            return
            
        self.player_table[y][x] = self.table[y][x]
        
        if self.table[y][x] == 0:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.size and 0 <= ny < self.size:
                        if self.player_table[ny][nx] == -1:
                            self.open_cell(nx, ny)

    def toggle_flag(self, x, y):
        if self.player_table[y][x] == -1: 
            self.player_table[y][x] = -2  
        elif self.player_table[y][x] == -2: 
            self.player_table[y][x] = -1 

    def check_win(self):
        closed_cells = 0
        for y in range(self.size):
            for x in range(self.size):
                if self.player_table[y][x] == -1 or self.player_table[y][x] == -2:
                    closed_cells += 1
        return closed_cells == self.mines

def get_key():
    if platform.system() == "Windows":
        key = msvcrt.getch()
        if key == b'\xe0':
            key = msvcrt.getch()
            return {
                b'H': 'up',
                b'P': 'down',
                b'K': 'left',
                b'M': 'right'
            }.get(key, '')
        elif key == b'\r':
            return 'enter'
        elif key == b'\x08':
            return 'backspace'
        elif key == b'q':
            return 'quit'
    else:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
            if ch == '\x1b':
                ch = sys.stdin.read(2)
                if ch == '[A':
                    return 'up'
                elif ch == '[B':
                    return 'down'
                elif ch == '[C':
                    return 'right'
                elif ch == '[D':
                    return 'left'
            elif ch == '\n':
                return 'enter'
            elif ch == '\x7f':
                return 'backspace'
            elif ch == 'q':
                return 'quit'
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ''

def main() -> None:
    difficult = get_answer(
        message='Выберите сложность (easy, normal, hard): ', 
        correct_answers=list(DIFFICULTIES.keys())
    )

    mine = Mine(difficult)
    
    while not mine.game_over and not mine.win:
        clear()
        mine.render()
        
        key = get_key()
        
        if key == 'up' and mine.cursor_y > 0:
            mine.cursor_y -= 1
        elif key == 'down' and mine.cursor_y < mine.size - 1:
            mine.cursor_y += 1
        elif key == 'left' and mine.cursor_x > 0:
            mine.cursor_x -= 1
        elif key == 'right' and mine.cursor_x < mine.size - 1:
            mine.cursor_x += 1
        elif key == 'enter':
            mine.open_cell(mine.cursor_x, mine.cursor_y)
            if mine.check_win():
                mine.win = True
        elif key == 'backspace':
            mine.toggle_flag(mine.cursor_x, mine.cursor_y)
            if mine.check_win():
                mine.win = True
        elif key == 'quit':
            clear('Выход из игры...')
            return

    clear()
    mine.render()
    
    if mine.game_over:
        print("\nИгра окончена! Вы наступили на мину!")
    elif mine.win:
        print("\nПоздравляем! Вы выиграли!")

if __name__ == "__main__":
    main()