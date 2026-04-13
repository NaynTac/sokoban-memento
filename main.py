import os
import copy

# Символы для отображения элементов игры
WALL = '#'
FLOOR = ' '
BOX = 'B'
TARGET = 'T'
PLAYER = 'P'
BOX_ON_TARGET = 'X'
PLAYER_ON_TARGET = '@'


class Memento:
    """Класс снимка"""

    def __init__(self,  grid: List):
        """
        Инициализируем объект снимка
        со всеми полями класса создателя
        """
        self.__grid = grid

    def get_state(self) -> List:
        """Возвращает состояние, хранящееся в снимке"""
        return self.__grid


class History:
    """Класс опекуна"""

    def __init__(self):
        """Инициализируем объект опекуна списком"""
        self.__data = list()

    def save_memento(self, memento):
        """Добавление снимков в список"""
        self.__data.append(memento)

    def get_memento(self) -> Memento | None:
        """Получение последнего снимка"""
        if self.__data:
            return self.__data.pop()
        return None


class Sokoban:
    """Класс игры"""

    def __init__(self, level: List):
        """
        Инициализация игры:
        - level (List): Начальное состояние уровня
        - grid (List): Преобразование уровня в двумерный список
        - player_pos (Tuple): Текущая позиция игрока
        """
        self.__level = level
        self.__grid = [list(row) for row in level]
        self.__player_pos = self.find_player()

    def find_player(self) -> Tuple | None:
        """Нахождение начальной позиции игрока"""
        for y, row in enumerate(self.__grid):
            for x, cell in enumerate(row):
                if cell in [PLAYER, PLAYER_ON_TARGET]:
                    return (x, y)
        return None

    def display(self):
        """Отображение текущего состояния игрового поля"""
        os.system('cls')

        for row in self.__grid:
            print(''.join(row))

    def move(self, dx: int, dy: int) -> bool:
        """Перемещение игрока"""
        px, py = self.__player_pos
        new_x, new_y = px + dx, py + dy
        next_x, next_y = new_x + dx, new_y + dy

        # Проверка границ игрового поля
        if not (0 <= new_y < len(self.__grid) and 0 <= new_x < len(self.__grid[0])):
            return False

        cell = self.__grid[new_y][new_x]

        # Если на пути стена, то хода не будет
        if cell == WALL:
            return False

        # Если на пути ящик
        if cell in [BOX, BOX_ON_TARGET]:
            # Проверка границ игрового поля за ящиком
            if not (0 <= next_y < len(self.__grid) and 0 <= next_x < len(self.__grid[0])):
                return False
            
            # Проверка ячейки за ящиком
            next_cell = self.__grid[next_y][next_x]
            if next_cell in [WALL, BOX, BOX_ON_TARGET]:
                return False

            # Перемещение ящика
            self.__grid[next_y][next_x] = BOX_ON_TARGET if next_cell == TARGET else BOX
            self.__grid[new_y][new_x] = TARGET if cell == BOX_ON_TARGET else FLOOR

        # Перемещение игрока
        self.__grid[py][px] = TARGET if self.__grid[py][px] == PLAYER_ON_TARGET else FLOOR
        self.__grid[new_y][new_x] = PLAYER_ON_TARGET if self.__grid[new_y][new_x] == TARGET else PLAYER
        self.__player_pos = (new_x, new_y)
        
        # Если ход был совершен
        return True

    def check_win(self):
        """Проверка на победу"""
        for row in self.__grid:
            if BOX in row:
                return False
        return True

    def save_state(self) -> Memento:
        """Создание снимка"""
        return Memento(copy.deepcopy(self.__grid))

    def restore_state(self, memento: Memento) -> None:
        """Возврат к предыдущему состоянию (через опекуна)"""
        self.__grid = memento.get_state()
        self.__player_pos = self.find_player()


def main():
    """Основная функция программы"""

    # Содержимое уровня
    level = [
        "######",
        "#    #",
        "# #BP#",
        "# TXT#",
        "# #B #",
        "#    #",
        "######"
    ]

    # Направления движений
    directions = ["W", "A", "S", "D"]
    moves = [(0, -1), (-1, 0), (0, 1), (1, 0)]

    # Создание объекта игры
    game = Sokoban(level)

    # Создание объекта опекуна
    history = History()

    # Основной цикл
    while True:

        game.display()

        if game.check_win():
            print("Победа!")
            break

        move = input("Ваш ход: ").upper()

        if move in directions:
            # Сохранение предыдущего состояния до соврешения хода
            history.save_memento(game.save_state())
            direction = dict(zip(directions, moves))[move]
            
            # Если ход не был совершен, загружаем предыдущий
            if not game.move(*direction):
                game.restore_state(history.get_memento())

        elif move == "Q":
            break

        elif move == 'K':
            # Отмена хода
            memento = history.get_memento()
            if memento: game.restore_state(memento)


if __name__ == "__main__":
    main()
    os.system("pause")