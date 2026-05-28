# Реализация ООП на примере задачи «Дыра в стене»

## Описание проекта

Проект реализует учебную задачу «Дыра в стене» на языке Python с использованием модуля `turtle`.

Программа выполняет следующие действия:

1. Рисует стену в двумерной плоскости.
2. Рисует неправильную полигональную дыру в стене.
3. Рассчитывает площадь дыры в условных квадратных единицах.
4. Рисует заплатку для покрытия дыры.
5. Рассчитывает площадь покрытия дыры.
6. Выводит вспомогательные сообщения в консоль.

Решение соответствует уровню оценки **«Хорошо»**, так как задача реализована в двумерной плоскости и дополнена сопроводительным файлом `README.md`.

---

## Используемые технологии

- Python 3.9+
- Turtle
- ООП
- Mermaid для диаграммы классов

Модуль `turtle` входит в стандартную библиотеку Python, поэтому устанавливать дополнительные зависимости не требуется.

---

## Запуск программы

1. Склонировать репозиторий или скачать файлы проекта.
2. Перейти в папку проекта.
3. Выполнить команду:

```bash
python main.py
```

После запуска откроется графическое окно Turtle.

В консоль будут выведены расчётные значения:

- площадь дыры;
- площадь заплатки;
- запас покрытия;
- коэффициент покрытия.

Для закрытия графического окна нужно нажать мышью внутри окна.

---

## Контрольный пример

В программе используется неправильный полигон из 7 вершин:

```text
1. (-110; 40)
2. (-55; 95)
3. (10; 75)
4. (85; 35)
5. (65; -60)
6. (-20; -100)
7. (-95; -55)
```

Ожидаемые расчётные значения:

```text
Площадь дыры: 26337.50 усл. ед²
Площадь заплатки: 37926.00 усл. ед²
Запас площади покрытия: 11588.50 усл. ед²
Коэффициент покрытия: 1.44
```

Площадь заплатки больше площади дыры, потому что заплатка создаётся как увеличенная копия контура дыры с коэффициентом масштабирования `1.2`.

---

## Как рассчитывается площадь

Площадь дыры и площадь заплатки рассчитываются по формуле Гаусса для многоугольника:

```text
S = 1/2 * |sum(x_i * y_{i+1} - x_{i+1} * y_i)|
```

Формула применяется к списку вершин полигона. Последняя вершина соединяется с первой.

---

## Доказательство использования принципов ООП

В проекте используются основные принципы объектно-ориентированного программирования.

### 1. Абстракция

Общий абстрактный класс `Drawable` задаёт единый метод `draw()`.

Все графические объекты реализуют этот метод по-своему.

### 2. Инкапсуляция

Каждый класс хранит собственные данные и методы работы с ними:

- `Polygon` хранит вершины и рассчитывает площадь;
- `Wall` хранит параметры стены и рисует кирпичную разметку;
- `Hole` хранит полигон дыры и рассчитывает её площадь;
- `Patch` создаёт увеличенный контур заплатки и рассчитывает площадь покрытия;
- `TurtleRenderer` скрывает работу с модулем `turtle`.

### 3. Наследование

Классы `Wall`, `Hole`, `Patch` и `InfoPanel` наследуются от абстрактного класса `Drawable`.

### 4. Полиморфизм

В классе `HoleInWallApplication` все объекты хранятся в одном списке:

```python
self.drawable_objects: list[Drawable] = [
    self.wall,
    self.hole,
    self.patch,
    self.info_panel,
]
```

Приложение вызывает метод `draw()` для каждого объекта, не зная его конкретного типа:

```python
for drawable_object in self.drawable_objects:
    drawable_object.draw(self.renderer)
```

Каждый объект сам определяет, как именно он должен быть нарисован.

---

## Диаграмма классов Mermaid

```mermaid
classDiagram
    class Drawable {
        <<abstract>>
        +draw(renderer)
    }

    class Point2D {
        +float x
        +float y
        +translated(dx, dy) Point2D
    }

    class Polygon {
        +list~Point2D~ vertices
        +area() float
        +centroid() Point2D
        +scaled_about_centroid(scale_factor) Polygon
        +translated(dx, dy) Polygon
    }

    class TurtleRenderer {
        +draw_line(start, end, color, pen_size)
        +draw_polygon(vertices, fill_color, outline_color, pen_size)
        +draw_rectangle(center, width, height, fill_color, outline_color, pen_size)
        +write_text(text, position, font_size, color, align)
    }

    class Wall {
        +Point2D center
        +float width
        +float height
        +local_to_screen(point) Point2D
        +local_polygon_to_screen(polygon) list
        +draw(renderer)
    }

    class Hole {
        +Wall wall
        +Polygon polygon
        +area() float
        +draw(renderer)
    }

    class Patch {
        +Hole hole
        +float scale_factor
        +Point2D sample_center
        +polygon() Polygon
        +area() float
        +coverage_ratio() float
        +draw(renderer)
    }

    class InfoPanel {
        +Hole hole
        +Patch patch
        +Point2D position
        +draw(renderer)
    }

    class HoleInWallApplication {
        +run()
        -_print_console_report()
    }

    Drawable <|-- Wall
    Drawable <|-- Hole
    Drawable <|-- Patch
    Drawable <|-- InfoPanel

    Polygon o-- Point2D
    Wall o-- Point2D
    Hole o-- Wall
    Hole o-- Polygon
    Patch o-- Hole
    Patch o-- Point2D
    InfoPanel o-- Hole
    InfoPanel o-- Patch
    HoleInWallApplication o-- Wall
    HoleInWallApplication o-- Hole
    HoleInWallApplication o-- Patch
    HoleInWallApplication o-- InfoPanel
    HoleInWallApplication o-- TurtleRenderer
```

---

## Состав репозитория

```text
hole_in_wall/
│
├── main.py      # основной код программы
└── README.md    # описание проекта и диаграмма классов
```

---

## Что нужно отправить преподавателю

После загрузки проекта в репозиторий необходимо:

1. Открыть репозиторий на GitHub или на учебной Git-платформе.
2. Загрузить файлы `main.py` и `README.md`.
3. Перейти в настройки репозитория.
4. Открыть раздел управления участниками или соавторами.
5. Пригласить преподавателя для проверки.
6. Отправить преподавателю ссылку на репозиторий.

---

## Вывод

Проект демонстрирует применение ООП в простой графической задаче. Геометрические расчёты отделены от рисования, а объекты предметной области представлены отдельными классами. Такой подход упрощает расширение программы: например, в будущем можно добавить трёхмерную модель стены и расчёт объёма заплатки.
