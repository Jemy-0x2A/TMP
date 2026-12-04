import random


def _is_strict_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)

def _validate_maze_params(
        width: int,
        height: int,
        entry_pos: tuple[int, int],
        exit_pos: tuple[int, int],
        perfect: bool,
        seed: int | None
) -> None:

    # width/height
    if not _is_strict_int(width) or not _is_strict_int(height):
        raise TypeError("width and height must be integers")
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be greater than 0")

    if width * height < 2:
        raise ValueError("maze must contain at least 2 cells")

    # entry/exit
    for name, position in (
        ("entry_pos", entry_pos),
        ("exit_pos", exit_pos),
    ):
        if not isinstance(position, tuple) or len(position) != 2:
            raise TypeError(f"{name} must be a (x, y) tuple")
        x, y = position
        if not _is_strict_int(x) or not _is_strict_int(y):
            raise TypeError(f"{name} coordinates must be integers")
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError(f"{name} {position} is out of bounds")

    if entry_pos == exit_pos:
        raise ValueError("entry_pos and exit_pos must be different")

    # perfect mode
    if not isinstance(perfect, bool):
        raise TypeError("perfect must be a boolean")

    # seed
    if seed is not None and not _is_strict_int(seed):
        raise TypeError("seed must be an integer or None")


class MazeGenerator:
    NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
    ALL_WALLS = 15

    DEAD_END = {7, 11, 13, 14}

    DIRECTION_WALLS: dict[str, tuple[int, int]] = {
        "N": (NORTH, SOUTH),
        "E": (EAST, WEST),
        "S": (SOUTH, NORTH),
        "W": (WEST, EAST),
    }

    CARDINAL_DIR: dict[str, tuple[int, int]] = {
        "N": (0, -1),
        "E": (1, 0),
        "S": (0, 1),
        "W": (-1, 0),
    }

    FULL_DIRECTIONS: dict[str, tuple[int, int]] = CARDINAL_DIR | {
        "NE": (1, -1),
        "SE": (1, 1),
        "SW": (-1, 1),
        "NW": (-1, -1),
    }

    ORIENTATION: dict[tuple[int, int], str] = {
            (0, -1): "N",
            (1, 0): "E",
            (0, 1): "S",
            (-1, 0): "W",
    }


    def __init__(
            self,
            width: int,
            height: int,
            entry_pos: tuple[int, int],
            exit_pos: tuple[int, int],
            perfect: bool = True,
            seed: int | None = None
    ) -> None:

        _validate_maze_params(
                width,
                height,
                entry_pos,
                exit_pos,
                perfect,
                seed
        )

        self.width = width
        self.height = height
        self.entry_pos = entry_pos
        self.exit_pos = exit_pos
        self.perfect = perfect
        self.seed = seed
        self._rng = random.Random(seed)

        self.grid: list[list[int]] = []
        self.solution_coords: list[tuple[int, int]] = []
        self.logo_coords: set[tuple[int, int]] = self._generate_logo()

        self._check_logo_overlap()

        self.generate()


# - LOGO 42

    def _generate_logo(self) -> set[tuple[int, int]]:
        logo = [
                "#.#.###",
                "#.#...#",
                "###.###",
                "..#.#..",
                "..#.###",
                ]
        logo_height = len(logo)
        logo_width = len(logo[0])
        margin = 3

        if (
                self.width < logo_width + (margin * 2)
                or self.height < logo_height + (margin * 2)
        ):
            return set()

        start_x = (self.width - logo_width) // 2
        start_y = (self.height - logo_height) // 2

        coords_logo: set[tuple[int, int]] = set()
        for direction_y, row in enumerate(logo):
            for direction_x, col in enumerate(row):
                if col == "#":
                    coords_logo.add((start_x + direction_x, start_y + direction_y))

        return coords_logo


# - VERIFICATIONS ENTRY/EXIT NOT IN LOGO

    def _check_logo_overlap(self) -> None:
        if self.entry_pos in self.logo_coords:
            raise ValueError("entry_pos overlaps with the 42 logo")
        if self.exit_pos in self.logo_coords:
            raise ValueError("exit_pos overlaps with the 42 logo")


# - GENERATION HELPERS

    def _next_coords_are_valid(
            self,
            coords: tuple[int, int],
            direction: str
    ) -> bool:
        x, y = coords
        direction_x, direction_y = self.CARDINAL_DIR[direction]

        next_x = x + direction_x
        next_y = y + direction_y

        # Check grid limits, 42 logo, and already opened cells
        if not (0 <= next_x < self.width and 0 <= next_y < self.height):
            return False
        if (next_x, next_y) in self.logo_coords:
            return False
        if self.grid[next_y][next_x] != self.ALL_WALLS:
            return False

        return True


    def _break_wall(
            self,
            coords: tuple[int, int],
            direction: str
    ) -> tuple[int, int]:
        x, y = coords
        direction_x, direction_y = self.CARDINAL_DIR[direction]
        current_wall, opposite_wall = self.DIRECTION_WALLS[direction]

        next_x = x + direction_x
        next_y = y + direction_y

        self.grid[y][x] &= ~current_wall
        self.grid[next_y][next_x] &= ~opposite_wall

        return (next_x, next_y)


# - GENERATION

    def generate(self) -> list[list[int]]:
        self.grid = [[self.ALL_WALLS] * self.width for _ in range(self.height)]
        path_stack = [(0, 0)]
        actual_direction: str | None = None

        while path_stack:
            valids_directions: list[str] = []
            actual_coords = path_stack[-1]

            if not actual_direction:
                valids_directions = [
                        direction
                        for direction in self.CARDINAL_DIR.keys()
                        if self._next_coords_are_valid(actual_coords, direction)
                        ]

                if valids_directions:
                    actual_direction =  self._rng.choice(valids_directions)
                else:
                    path_stack.pop()
                    continue

            else:
                if not self._next_coords_are_valid(actual_coords, actual_direction):
                    actual_direction = None
                    continue

            next_coords = self._break_wall(actual_coords, actual_direction)
            path_stack.append(next_coords)

            if self._rng.random() < 0.6:
                actual_direction = None

        if not self.perfect:
            self._make_imperfect()

        self._solve()

        return self.grid


# - SOLVING HELPER

    def _get_valid_next_cells(
        self,
        current_cell: tuple[int, int],
        came_from: dict[tuple[int, int], tuple[int, int] | None],
    ) -> list[tuple[int, int]]:
        x, y = current_cell
        next_valid_cells: list[tuple[int, int]] = []

        for (direction_x, direction_y), (wall_mask, _) in zip(
                self.CARDINAL_DIR.values(), self.DIRECTION_WALLS.values()
        ):
            if not (self.grid[y][x] & wall_mask):
                next_cell = (x + direction_x, y + direction_y)
                if next_cell not in came_from:
                    next_valid_cells.append(next_cell)

        return next_valid_cells


# - SOLVING

    def _solve(self) -> None:
        queue: list[tuple[int, int]] = [self.entry_pos]
        provenance: dict[tuple[int, int], tuple[int, int] | None] = {
            self.entry_pos: None
        }

        if self.entry_pos != self.exit_pos:
            exit_found = False
        else:
            exit_found = True

        while not exit_found:
            if not queue:
                raise ValueError("Maze has no valid path from entry to exit")

            current_cell = queue.pop(0)
            next_cells = self._get_valid_next_cells(current_cell, provenance)

            for cell in next_cells:
                queue.append(cell)
                provenance[cell] = current_cell
                if cell == self.exit_pos:
                    exit_found = True
                    break

        solution: list[tuple[int, int]] = []
        current_coords: tuple[int, int] | None = self.exit_pos

        while current_coords is not None:
            solution.append(current_coords)
            current_coords = provenance[current_coords]

        solution.reverse()
        self.solution_coords = solution


# - OUTPUT: HEXA + ENTRY/EXIT + PATH(N, S, E, W)

# HELPERS

    def _grid_to_hex(self) -> str:
        hex_grid: list[list[str]] = [
            [format(cell, "X") for cell in row]
            for row in self.grid
        ]

        hex_rows: list[str] = ["".join(row) for row in hex_grid]

        return "\n".join(hex_rows)


    def _coords_to_directions(self) -> str:
        directions: list[str] = []

        for (x1, y1), (x2, y2) in zip(self.solution_coords, self.solution_coords[1:]):
            direction = (x2 - x1, y2 - y1)
            directions.append(self.ORIENTATION[direction])

        return "".join(directions)


# FUNCTION

    def format_output(self) -> str:
        hex_grid = self._grid_to_hex()
        entry_str = f"{self.entry_pos[0]},{self.entry_pos[1]}"
        exit_str = f"{self.exit_pos[0]},{self.exit_pos[1]}"
        solution_path = self._coords_to_directions()

        return (
            f"{hex_grid}\n\n"
            f"{entry_str}\n"
            f"{exit_str}\n"
            f"{solution_path}\n"
        )


# - IMPERFECT MODE HELPERS

    def _is_dead_end(self, x: int, y: int) -> bool:
        return self.grid[y][x] in self.DEAD_END


    def _is_logo_dead_end(self, x: int, y: int) -> bool:
        logo_neighbors = 0

        for direction_x, direction_y in self.CARDINAL_DIR.values():
            neighbor_cell = (x + direction_x, y + direction_y)
            if neighbor_cell in self.logo_coords:
                logo_neighbors += 1

        return logo_neighbors == 3


    def _is_open_3x3(self, scan_x: int, scan_y: int) -> bool:
        for direction_y in range(2):
            for direction_x in range(3):
                x_cell = scan_x + direction_x
                y_cell = scan_y + direction_y

                if self.grid[y_cell][x_cell] & self.SOUTH:
                    return False

        for direction_y in range(3):
            for direction_x in range(2):
                x_cell = scan_x + direction_x
                y_cell = scan_y + direction_y

                if self.grid[y_cell][x_cell] & self.EAST:
                    return False

        return True


    def _add_wall(
        self,
        coords: tuple[int, int],
        direction: str
    ) -> tuple[int, int]:
        x, y = coords
        direction_x, direction_y = self.CARDINAL_DIR[direction]
        current_wall, opposite_wall = self.DIRECTION_WALLS[direction]

        next_x = x + direction_x
        next_y = y + direction_y

        self.grid[y][x] |= current_wall
        self.grid[next_y][next_x] |= opposite_wall

        return (next_x, next_y)


    def _can_open_without_3x3(self, x: int, y: int, direction: str) -> bool:
        self._break_wall((x, y), direction)

        try:
            start_x, start_y = x - 2, y - 2
            for direction_y in range(3):
                for direction_x in range(3):
                    scan_x = start_x + direction_x
                    scan_y = start_y + direction_y
                    if (
                        scan_x < 0
                        or scan_y < 0
                        or scan_x + 2 >= self.width
                        or scan_y + 2 >= self.height
                    ):
                        continue
                    if self._is_open_3x3(scan_x, scan_y):
                        return False
            return True
        finally:
            self._add_wall((x, y), direction)


# - IMPERFECT MODE

    def _make_imperfect(self) -> None:

        logo_outline: set[tuple[int, int]] = set()

        for x, y in self.logo_coords:
            for direction_x, direction_y in self.FULL_DIRECTIONS.values():
                neighbor_x = x + direction_x
                neighbor_y = y + direction_y
                neighbor_coords = (neighbor_x, neighbor_y)

                if (
                    0 <= neighbor_x < self.width
                    and 0 <= neighbor_y < self.height
                    and neighbor_coords not in self.logo_coords
                ):
                    logo_outline.add(neighbor_coords)

        for x, y in logo_outline:
            if not self._is_logo_dead_end(x, y):
                for key, (direction_x, direction_y) in self.CARDINAL_DIR.items():
                    neighbor_cell = (x + direction_x, y + direction_y)
                    wall, _ = self.DIRECTION_WALLS[key]
                    if (
                        neighbor_cell in logo_outline
                        and self.grid[y][x] & wall
                    ):
                        cell = (x, y)
                        self._break_wall(cell, key)

        # --

        corner_dead_ends: list[tuple[int, int]] = []
        other_dead_ends: list[tuple[int, int]] = []

        grid_corners = {
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
        }

        for y in range(self.height):
            for x in range(self.width):
                cell = (x, y)
                if (
                    cell not in self.logo_coords
                    and cell not in logo_outline
                    and self._is_dead_end(x, y)
                ):
                    if cell in grid_corners:
                        corner_dead_ends.append(cell)
                    else:
                        other_dead_ends.append(cell)

        # --

        self._rng.shuffle(other_dead_ends)
        dead_ends = corner_dead_ends + other_dead_ends

        for cell in dead_ends:
            x, y = cell
            if not self._is_dead_end(x, y):
                continue

            breakable_walls: list[str] = []

            for key, (direction_x, direction_y) in self.CARDINAL_DIR.items():
                wall, _ = self.DIRECTION_WALLS[key]
                if self.grid[y][x] & wall:
                    neighbor_x = x + direction_x
                    neighbor_y = y + direction_y

                    if (
                        0 <= neighbor_x < self.width
                        and 0 <= neighbor_y < self.height
                        and self._can_open_without_3x3(x, y, key)
                    ):
                        breakable_walls.append(key)

            if breakable_walls:
                wall_to_break = self._rng.choice(breakable_walls)
                self._break_wall(cell, wall_to_break)
