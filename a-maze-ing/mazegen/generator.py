
import random
from . import _utils


class MazeGenerator:
    def __init__(
            self,
            width: int,
            height: int,
            entry_pos: tuple[int, int],
            exit_pos: tuple[int, int],
            perfect: bool = True,
            seed: int | None = None
    ) -> None:

        _utils.validate_maze_params(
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

        _utils.check_logo_overlap(
                self.entry_pos, self.exit_pos, self.logo_coords
        )

        self.generate()

# --- LOGO 42 ---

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
                    coords_logo.add(
                            (start_x + direction_x, start_y + direction_y)
                    )

        return coords_logo

# --- GENERATION ---

    def generate(self) -> list[list[int]]:
        self.grid = [
                [_utils.ALL_WALLS] * self.width
                for _ in range(self.height)
        ]
        path_stack = [(0, 0)]
        actual_direction: str | None = None

        while path_stack:
            valids_directions: list[str] = []
            actual_coords = path_stack[-1]

            if not actual_direction:
                valids_directions = [
                        direction
                        for direction in _utils.CARDINAL_DIR.keys()
                        if _utils.next_coords_are_valid(
                            actual_coords, direction,
                            self.grid, self.logo_coords
                        )
                        ]

                if valids_directions:
                    actual_direction = self._rng.choice(valids_directions)
                else:
                    path_stack.pop()
                    continue

            else:
                if not _utils.next_coords_are_valid(
                        actual_coords, actual_direction,
                        self.grid, self.logo_coords
                        ):
                    actual_direction = None
                    continue

            next_coords = _utils.break_wall(
                    actual_coords, actual_direction, self.grid
                    )
            path_stack.append(next_coords)

            if self._rng.random() < 0.6:
                actual_direction = None

        if not self.perfect:
            self._make_imperfect()

        self._solve()

        return self.grid

# --- SOLVING ---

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
            next_cells = _utils.get_valid_next_cells(
                    self.grid, current_cell, provenance
                    )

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

# --- OUTPUT: HEXA + ENTRY/EXIT + PATH(N, S, E, W) ---

    def format_output(self) -> str:
        hex_grid = _utils.grid_to_hex(self.grid)

        entry_str = f"{self.entry_pos[0]},{self.entry_pos[1]}"
        exit_str = f"{self.exit_pos[0]},{self.exit_pos[1]}"

        solution_path = _utils.coords_to_directions(self.solution_coords)

        return (
            f"{hex_grid}\n\n"
            f"{entry_str}\n"
            f"{exit_str}\n"
            f"{solution_path}\n"
        )

# --- IMPERFECT MODE ---

    def _make_imperfect(self) -> None:

        # Connect the cells of the logo outline together
        logo_outline = _utils.get_logo_outline(
                            self.logo_coords, self.width, self.height
                        )
        _utils.connect_logo_outline_cells(
                logo_outline, self.logo_coords, self.grid
        )

        # Open dead-ends without creating 3x3 open areas
        corner_dead_ends, other_dead_ends = _utils.get_dead_ends(
                                                self.grid,
                                                self.logo_coords,
                                                logo_outline
                                            )

        self._rng.shuffle(other_dead_ends)
        dead_ends = corner_dead_ends + other_dead_ends

        for coords in dead_ends:
            x, y = coords
            if not _utils.is_dead_end(self.grid[y][x]):
                continue

            breakable_walls = _utils.get_breakable_walls(coords, self.grid)

            if breakable_walls:
                wall_to_break = self._rng.choice(breakable_walls)
                _utils.break_wall(coords, wall_to_break, self.grid)
