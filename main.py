"""
Реализация задачи «Дыра в стене» на принципах ООП.

Программа:
1. Рисует стену с кирпичной разметкой.
2. Рисует неправильную полигональную дыру в стене.
3. Рассчитывает площадь дыры по формуле Гаусса.
4. Рисует заплатку для покрытия дыры.
5. Рассчитывает площадь заплатки.
6. Выводит вспомогательные сообщения в консоль.

Для запуска требуется Python 3.9+.
Модуль turtle входит в стандартную библиотеку Python.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import turtle


@dataclass(frozen=True)
class Point2D:
    """
    Точка на двумерной плоскости.

    Координаты используются как условные единицы измерения.
    В данной программе условная единица совпадает с единицей
    координатного поля Turtle.
    """

    x: float
    y: float

    def translated(self, dx: float, dy: float) -> "Point2D":
        """Возвращает новую точку, смещённую на dx и dy."""
        return Point2D(self.x + dx, self.y + dy)


@dataclass
class Polygon:
    """
    Полигон на двумерной плоскости.

    Класс отвечает за хранение вершин и геометрические расчёты.
    Площадь рассчитывается по формуле Гаусса, также известной
    как shoelace formula.
    """

    vertices: list[Point2D]

    def __post_init__(self) -> None:
        """Проверяет корректность количества вершин полигона."""
        if len(self.vertices) < 3:
            raise ValueError("Полигон должен иметь не менее трех вершин.")

    def area(self) -> float:
        """
        Рассчитывает площадь полигона в условных квадратных единицах.

        Формула:
        S = 1/2 * |sum(x_i * y_{i+1} - x_{i+1} * y_i)|
        """
        doubled_area = 0.0
        vertex_count = len(self.vertices)

        for index in range(vertex_count):
            current_point = self.vertices[index]
            next_point = self.vertices[(index + 1) % vertex_count]
            doubled_area += (
                current_point.x * next_point.y
                - next_point.x * current_point.y
            )

        return abs(doubled_area) / 2.0

    def centroid(self) -> Point2D:
        """
        Рассчитывает геометрический центр полигона.

        Центр используется для построения заплатки: заплатка создаётся
        как увеличенная копия исходного контура дыры.
        """
        signed_area_sum = 0.0
        centroid_x_sum = 0.0
        centroid_y_sum = 0.0
        vertex_count = len(self.vertices)

        for index in range(vertex_count):
            current_point = self.vertices[index]
            next_point = self.vertices[(index + 1) % vertex_count]
            cross_product = (
                current_point.x * next_point.y
                - next_point.x * current_point.y
            )

            signed_area_sum += cross_product
            centroid_x_sum += (
                current_point.x + next_point.x
            ) * cross_product
            centroid_y_sum += (
                current_point.y + next_point.y
            ) * cross_product

        signed_area = signed_area_sum / 2.0

        if abs(signed_area) < 1e-9:
            average_x = sum(point.x for point in self.vertices) / vertex_count
            average_y = sum(point.y for point in self.vertices) / vertex_count
            return Point2D(average_x, average_y)

        centroid_x = centroid_x_sum / (6.0 * signed_area)
        centroid_y = centroid_y_sum / (6.0 * signed_area)

        return Point2D(centroid_x, centroid_y)

    def scaled_about_centroid(self, scale_factor: float) -> "Polygon":
        """
        Создаёт увеличенную или уменьшенную копию полигона.

        Масштабирование выполняется относительно центра полигона.
        Для заплатки используется коэффициент больше 1, чтобы площадь
        покрытия была больше площади дыры.
        """
        if scale_factor <= 0:
            raise ValueError("Коэффициент масштабирования должен быть больше 0.")

        center = self.centroid()
        scaled_vertices = []

        for point in self.vertices:
            scaled_x = center.x + (point.x - center.x) * scale_factor
            scaled_y = center.y + (point.y - center.y) * scale_factor
            scaled_vertices.append(Point2D(scaled_x, scaled_y))

        return Polygon(scaled_vertices)

    def translated(self, dx: float, dy: float) -> "Polygon":
        """Создаёт копию полигона со смещением всех вершин."""
        translated_vertices = [
            point.translated(dx, dy)
            for point in self.vertices
        ]
        return Polygon(translated_vertices)


class Drawable(ABC):
    """
    Абстрактный базовый класс для объектов, которые можно нарисовать.

    Благодаря общему методу draw приложение может работать со стеной,
    дырой, заплаткой и информационной панелью единообразно.
    """

    @abstractmethod
    def draw(self, renderer: "TurtleRenderer") -> None:
        """Рисует объект с помощью переданного отрисовщика."""


class TurtleRenderer:
    """
    Класс-обёртка над Turtle.

    Отвечает только за низкоуровневое рисование: линии, полигоны,
    прямоугольники и текст. Остальные классы не работают с Turtle напрямую.
    """

    def __init__(self) -> None:
        """Создаёт перо Turtle и настраивает скорость рисования."""
        self.pen = turtle.Turtle()
        self.pen.hideturtle()
        self.pen.speed(0)

    def draw_line(
        self,
        start: Point2D,
        end: Point2D,
        color: str = "black",
        pen_size: int = 1,
    ) -> None:
        """Рисует линию между двумя точками."""
        self.pen.penup()
        self.pen.goto(start.x, start.y)
        self.pen.pendown()
        self.pen.pencolor(color)
        self.pen.pensize(pen_size)
        self.pen.goto(end.x, end.y)
        self.pen.penup()

    def draw_polygon(
        self,
        vertices: list[Point2D],
        fill_color: str | None = None,
        outline_color: str = "black",
        pen_size: int = 1,
    ) -> None:
        """Рисует полигон по списку вершин."""
        if not vertices:
            return

        self.pen.penup()
        self.pen.goto(vertices[0].x, vertices[0].y)
        self.pen.pendown()
        self.pen.pencolor(outline_color)
        self.pen.pensize(pen_size)

        if fill_color is not None:
            self.pen.fillcolor(fill_color)
            self.pen.begin_fill()

        for point in vertices[1:]:
            self.pen.goto(point.x, point.y)

        self.pen.goto(vertices[0].x, vertices[0].y)

        if fill_color is not None:
            self.pen.end_fill()

        self.pen.penup()

    def draw_rectangle(
        self,
        center: Point2D,
        width: float,
        height: float,
        fill_color: str,
        outline_color: str = "black",
        pen_size: int = 2,
    ) -> None:
        """Рисует прямоугольник по центру, ширине и высоте."""
        half_width = width / 2
        half_height = height / 2

        vertices = [
            Point2D(center.x - half_width, center.y - half_height),
            Point2D(center.x + half_width, center.y - half_height),
            Point2D(center.x + half_width, center.y + half_height),
            Point2D(center.x - half_width, center.y + half_height),
        ]

        self.draw_polygon(
            vertices=vertices,
            fill_color=fill_color,
            outline_color=outline_color,
            pen_size=pen_size,
        )

    def write_text(
        self,
        text: str,
        position: Point2D,
        font_size: int = 12,
        color: str = "black",
        align: str = "left",
    ) -> None:
        """Выводит текст в окне Turtle."""
        self.pen.penup()
        self.pen.goto(position.x, position.y)
        self.pen.pencolor(color)
        self.pen.write(
            text,
            align=align,
            font=("Arial", font_size, "normal"),
        )
        self.pen.penup()


@dataclass
class Wall(Drawable):
    """
    Стена, на которой размещается дыра.

    Стена рисуется в двумерной плоскости. Для наглядности добавлена
    кирпичная разметка.
    """

    center: Point2D
    width: float
    height: float
    brick_width: float = 80
    brick_height: float = 40

    def local_to_screen(self, point: Point2D) -> Point2D:
        """
        Переводит локальные координаты стены в координаты Turtle.

        Локальная система координат нужна для удобного задания дыры
        относительно центра стены.
        """
        return Point2D(
            self.center.x + point.x,
            self.center.y + point.y,
        )

    def local_polygon_to_screen(self, polygon: Polygon) -> list[Point2D]:
        """Переводит вершины полигона из локальных координат стены."""
        return [
            self.local_to_screen(point)
            for point in polygon.vertices
        ]

    def draw(self, renderer: TurtleRenderer) -> None:
        """Рисует стену и кирпичную разметку."""
        renderer.draw_rectangle(
            center=self.center,
            width=self.width,
            height=self.height,
            fill_color="#d7d7d7",
            outline_color="#4a4a4a",
            pen_size=3,
        )

        self._draw_brick_pattern(renderer)

        renderer.write_text(
            text="Стена",
            position=Point2D(
                self.center.x - self.width / 2,
                self.center.y + self.height / 2 + 15,
            ),
            font_size=13,
        )

    def _draw_brick_pattern(self, renderer: TurtleRenderer) -> None:
        """Рисует горизонтальные и вертикальные линии кирпичной кладки."""
        left = self.center.x - self.width / 2
        right = self.center.x + self.width / 2
        bottom = self.center.y - self.height / 2
        top = self.center.y + self.height / 2

        y = bottom + self.brick_height
        while y < top:
            renderer.draw_line(
                start=Point2D(left, y),
                end=Point2D(right, y),
                color="#a6a6a6",
                pen_size=1,
            )
            y += self.brick_height

        row_bottom = bottom
        row_index = 0

        while row_bottom < top:
            row_top = min(row_bottom + self.brick_height, top)
            offset = 0 if row_index % 2 == 0 else self.brick_width / 2
            x = left + offset

            while x < right:
                renderer.draw_line(
                    start=Point2D(x, row_bottom),
                    end=Point2D(x, row_top),
                    color="#a6a6a6",
                    pen_size=1,
                )
                x += self.brick_width

            row_bottom += self.brick_height
            row_index += 1


@dataclass
class Hole(Drawable):
    """
    Полигональная дыра в стене.

    Форма задаётся неправильным многоугольником с количеством вершин
    больше пяти.
    """

    wall: Wall
    polygon: Polygon

    def area(self) -> float:
        """Возвращает площадь дыры в условных квадратных единицах."""
        return self.polygon.area()

    def draw(self, renderer: TurtleRenderer) -> None:
        """Рисует дыру на стене."""
        screen_vertices = self.wall.local_polygon_to_screen(self.polygon)

        renderer.draw_polygon(
            vertices=screen_vertices,
            fill_color="#1f1f1f",
            outline_color="#000000",
            pen_size=2,
        )

        renderer.write_text(
            text="Дыра",
            position=Point2D(
                self.wall.center.x - 40,
                self.wall.center.y - 130,
            ),
            font_size=12,
            color="#000000",
        )


@dataclass
class Patch(Drawable):
    """
    Заплатка для покрытия дыры.

    Заплатка создаётся как увеличенная копия контура дыры.
    Благодаря этому площадь заплатки больше площади отверстия.
    """

    hole: Hole
    scale_factor: float = 1.2
    sample_center: Point2D = field(
        default_factory=lambda: Point2D(300, 40)
    )

    def polygon(self) -> Polygon:
        """Возвращает полигон заплатки."""
        return self.hole.polygon.scaled_about_centroid(self.scale_factor)

    def area(self) -> float:
        """Возвращает площадь заплатки в условных квадратных единицах."""
        return self.polygon().area()

    def coverage_ratio(self) -> float:
        """Возвращает отношение площади заплатки к площади дыры."""
        return self.area() / self.hole.area()

    def draw(self, renderer: TurtleRenderer) -> None:
        """
        Рисует заплатку.

        На стене показывается контур покрытия, а справа отдельно
        отображается сама заплатка как деталь.
        """
        patch_polygon = self.polygon()

        wall_patch_vertices = self.hole.wall.local_polygon_to_screen(
            patch_polygon
        )

        renderer.draw_polygon(
            vertices=wall_patch_vertices,
            fill_color=None,
            outline_color="#d98900",
            pen_size=4,
        )

        patch_center = patch_polygon.centroid()
        patch_sample = patch_polygon.translated(
            dx=self.sample_center.x - patch_center.x,
            dy=self.sample_center.y - patch_center.y,
        )

        renderer.draw_polygon(
            vertices=patch_sample.vertices,
            fill_color="#f4c46b",
            outline_color="#8a5a00",
            pen_size=3,
        )

        renderer.write_text(
            text="Заплатка",
            position=Point2D(
                self.sample_center.x - 45,
                self.sample_center.y - 140,
            ),
            font_size=13,
            color="#000000",
        )

        renderer.write_text(
            text="оранжевый контур — область покрытия",
            position=Point2D(
                self.hole.wall.center.x - 190,
                self.hole.wall.center.y - 175,
            ),
            font_size=10,
            color="#6b4300",
        )


@dataclass
class InfoPanel(Drawable):
    """
    Информационная панель в окне Turtle.

    Выводит основные расчётные значения рядом с рисунком.
    """

    hole: Hole
    patch: Patch
    position: Point2D

    def draw(self, renderer: TurtleRenderer) -> None:
        """Рисует текстовую панель с результатами расчётов."""
        hole_area = self.hole.area()
        patch_area = self.patch.area()
        ratio = self.patch.coverage_ratio()
        reserve_area = patch_area - hole_area

        lines = [
            "Расчёт:",
            f"Площадь дыры: {hole_area:.2f} усл. ед²",
            f"Площадь заплатки: {patch_area:.2f} усл. ед²",
            f"Запас покрытия: {reserve_area:.2f} усл. ед²",
            f"Коэффициент покрытия: {ratio:.2f}",
        ]

        y_offset = 0

        for line in lines:
            renderer.write_text(
                text=line,
                position=Point2D(
                    self.position.x,
                    self.position.y - y_offset,
                ),
                font_size=11,
                color="#000000",
            )
            y_offset += 22


class HoleInWallApplication:
    """
    Главный класс приложения.

    Создаёт сцену, объекты предметной области, запускает расчёты
    и организует рисование всех объектов.
    """

    def __init__(self) -> None:
        """Инициализирует окно Turtle и объекты приложения."""
        self.screen = turtle.Screen()
        self.screen.setup(width=1000, height=700)
        self.screen.title("ООП: задача «Дыра в стене»")
        self.screen.bgcolor("#ffffff")
        self.screen.tracer(0)

        self.renderer = TurtleRenderer()

        self.wall = Wall(
            center=Point2D(-180, 40),
            width=520,
            height=360,
        )

        self.hole = Hole(
            wall=self.wall,
            polygon=Polygon(
                vertices=[
                    Point2D(-110, 40),
                    Point2D(-55, 95),
                    Point2D(10, 75),
                    Point2D(85, 35),
                    Point2D(65, -60),
                    Point2D(-20, -100),
                    Point2D(-95, -55),
                ]
            ),
        )

        self.patch = Patch(
            hole=self.hole,
            scale_factor=1.2,
            sample_center=Point2D(300, 40),
        )

        self.info_panel = InfoPanel(
            hole=self.hole,
            patch=self.patch,
            position=Point2D(150, 250),
        )

        self.drawable_objects: list[Drawable] = [
            self.wall,
            self.hole,
            self.patch,
            self.info_panel,
        ]

    def run(self) -> None:
        """Запускает расчёты, рисование и ожидание клика для закрытия."""
        self._print_console_report()

        for drawable_object in self.drawable_objects:
            drawable_object.draw(self.renderer)

        self.screen.update()
        self.screen.exitonclick()

    def _print_console_report(self) -> None:
        """Выводит вспомогательные сообщения в консоль."""
        hole_area = self.hole.area()
        patch_area = self.patch.area()
        reserve_area = patch_area - hole_area
        coverage_ratio = self.patch.coverage_ratio()

        print("=" * 60)
        print("Задача «Дыра в стене»")
        print("=" * 60)
        print("Программа построена на принципах ООП.")
        print("Используется двумерная плоскость и модуль Turtle.")
        print()
        print("Вершины неправильной полигональной дыры:")
        for index, point in enumerate(self.hole.polygon.vertices, start=1):
            print(f"{index}. x = {point.x:.2f}, y = {point.y:.2f}")

        print()
        print(f"Количество вершин дыры: {len(self.hole.polygon.vertices)}")
        print(f"Площадь дыры: {hole_area:.2f} усл. ед²")
        print(f"Площадь заплатки: {patch_area:.2f} усл. ед²")
        print(f"Запас площади покрытия: {reserve_area:.2f} усл. ед²")
        print(f"Коэффициент покрытия: {coverage_ratio:.2f}")
        print()
        print("Для закрытия графического окна нажмите внутри него мышью.")
        print("=" * 60)


def main() -> None:
    """Точка входа в программу."""
    application = HoleInWallApplication()
    application.run()


if __name__ == "__main__":
    main()
