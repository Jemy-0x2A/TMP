
# --- CONSTANTS ---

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
        direction: key for key, direction in CARDINAL_DIR.items()
}


# --- PARAMETERS VALIDATION ---

def _is_strict_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_maze_params(
        width: int,
        height: int,
        entry_pos: tuple[int, int],
        exit_pos: tuple[int, int],
        perfect: bool,
        seed: int | None
) -> None:

    # Width/height
    if not _is_strict_int(width) or not _is_strict_int(height):
        raise TypeError("width and height must be integers")
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be greater than 0")

    if width * height < 2:
        raise ValueError("maze must contain at least 2 cells")

    # Entry/exit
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

    # Perfect mode
    if not isinstance(perfect, bool):
        raise TypeError("perfect must be a boolean")

    # Seed
    if seed is not None and not _is_strict_int(seed):
        raise TypeError("seed must be an integer or None")


# --- VERIFICATIONS ENTRY/EXIT NOT IN LOGO ---

def check_logo_overlap(
        entry_pos: tuple[int, int],
        exit_pos: tuple[int, int],
        logo_coords: set[tuple[int, int]]
) -> None:
    if entry_pos in logo_coords:
        raise ValueError("entry_pos overlaps with the 42 logo")
    if exit_pos in logo_coords:
        raise ValueError("exit_pos overlaps with the 42 logo")


# --- GENERATION HELPERS ---

def next_coords_are_valid(
        coords: tuple[int, int],
        direction: str,
        grid: list[list[int]],
        logo_coords: set[tuple[int, int]]
) -> bool:

    width = len(grid[0])
    height = len(grid)
    x, y = coords
    direction_x, direction_y = CARDINAL_DIR[direction]

    next_x = x + direction_x
    next_y = y + direction_y

    # Check grid limits, 42 logo, and already opened cells
    if not (0 <= next_x < width and 0 <= next_y < height):
        return False
    if (next_x, next_y) in logo_coords:
        return False
    if grid[next_y][next_x] != ALL_WALLS:
        return False

    return True


def break_wall(
        coords: tuple[int, int],
        direction: str,
        grid: list[list[int]]
) -> tuple[int, int]:

    x, y = coords
    direction_x, direction_y = CARDINAL_DIR[direction]
    current_wall, opposite_wall = DIRECTION_WALLS[direction]

    next_x = x + direction_x
    next_y = y + direction_y

    grid[y][x] &= ~current_wall
    grid[next_y][next_x] &= ~opposite_wall

    return (next_x, next_y)


# --- SOLVING HELPER ---

def get_valid_next_cells(
    grid: list[list[int]],
    current_cell: tuple[int, int],
    provenance: dict[tuple[int, int], tuple[int, int] | None],
) -> list[tuple[int, int]]:

    x, y = current_cell
    next_valid_cells: list[tuple[int, int]] = []

    for (direction_x, direction_y), (wall_mask, _) in zip(
            CARDINAL_DIR.values(), DIRECTION_WALLS.values()
    ):
        if not (grid[y][x] & wall_mask):
            next_cell = (x + direction_x, y + direction_y)
            if next_cell not in provenance:
                next_valid_cells.append(next_cell)

    return next_valid_cells


# --- OUTPUT FORMAT HELPERS ---

def grid_to_hex(grid: list[list[int]]) -> str:
    hex_grid: list[list[str]] = [
        [format(cell, "X") for cell in row]
        for row in grid
    ]

    hex_rows: list[str] = ["".join(row) for row in hex_grid]

    return "\n".join(hex_rows)


def coords_to_directions(solution_coords: list[tuple[int, int]]) -> str:
    directions: list[str] = []

    for (x1, y1), (x2, y2) in zip(solution_coords, solution_coords[1:]):
        direction = (x2 - x1, y2 - y1)
        directions.append(ORIENTATION[direction])

    return "".join(directions)


# --- IMPERFECT MODE HELPERS ---

def get_logo_outline(
        logo_coords: set[tuple[int, int]],
        width: int,
        height: int
) -> set[tuple[int, int]]:

    logo_outline: set[tuple[int, int]] = set()

    for coords in logo_coords:
        for direction in FULL_DIRECTIONS.values():
            x, y = coords
            direction_x, direction_y = direction

            neighbor_coords = (x + direction_x, y + direction_y)

            if (
                0 <= neighbor_coords[0] < width
                and 0 <= neighbor_coords[1] < height
                and neighbor_coords not in logo_coords
            ):
                logo_outline.add(neighbor_coords)

    return logo_outline


def is_dead_end(coords: int) -> bool:
    return coords in DEAD_END


def is_logo_dead_end(
        coords: tuple[int, int], logo_coords: set[tuple[int, int]]
) -> bool:

    logo_neighbors = 0

    for direction in CARDINAL_DIR.values():
        x, y = coords
        direction_x, direction_y = direction

        neighbor_coords = (x + direction_x, y + direction_y)

        if neighbor_coords in logo_coords:
            logo_neighbors += 1

    return logo_neighbors == 3


def get_dead_ends(
        grid: list[list[int]],
        logo_coords: set[tuple[int, int]],
        logo_outline: set[tuple[int, int]]
) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:

    corner_dead_ends: list[tuple[int, int]] = []
    other_dead_ends: list[tuple[int, int]] = []
    height: int = len(grid)
    width: int = len(grid[0])

    grid_corners = {
        (0, 0),
        (width - 1, 0),
        (0, height - 1),
        (width - 1, height - 1),
    }

    for y in range(height):
        for x in range(width):
            coords = (x, y)

            if (
                coords not in logo_coords
                and coords not in logo_outline
                and is_dead_end(grid[y][x])
            ):
                if coords in grid_corners:
                    corner_dead_ends.append(coords)
                else:
                    other_dead_ends.append(coords)

    return corner_dead_ends, other_dead_ends


def connect_logo_outline_cells(
        logo_outline: set[tuple[int, int]],
        logo_coords: set[tuple[int, int]],
        grid: list[list[int]]
) -> None:

    for coords in logo_outline:

        if not is_logo_dead_end(coords, logo_coords):
            for key, direction in CARDINAL_DIR.items():
                x, y = coords
                direction_x, direction_y = direction
                wall, _ = DIRECTION_WALLS[key]

                neighbor_coords = (x + direction_x, y + direction_y)

                if (
                    neighbor_coords in logo_outline
                    and grid[y][x] & wall
                ):
                    break_wall(coords, key, grid)


def add_wall(
        coords: tuple[int, int],
        direction: str,
        grid: list[list[int]]
) -> None:

    x, y = coords
    direction_x, direction_y = CARDINAL_DIR[direction]
    current_wall, opposite_wall = DIRECTION_WALLS[direction]

    next_x = x + direction_x
    next_y = y + direction_y

    grid[y][x] |= current_wall
    grid[next_y][next_x] |= opposite_wall


def is_open_3x3(scan_3x3: tuple[int, int], grid: list[list[int]]) -> bool:
    scan_x, scan_y = scan_3x3

    for direction_y in range(2):
        for direction_x in range(3):
            x_cell = scan_x + direction_x
            y_cell = scan_y + direction_y

            if grid[y_cell][x_cell] & SOUTH:
                return False

    for direction_y in range(3):
        for direction_x in range(2):
            x_cell = scan_x + direction_x
            y_cell = scan_y + direction_y

            if grid[y_cell][x_cell] & EAST:
                return False

    return True


def can_open_without_3x3(
        coords: tuple[int, int],
        direction: str,
        grid: list[list[int]]
) -> bool:

    break_wall(coords, direction, grid)

    width = len(grid[0])
    height = len(grid)
    x, y = coords
    area_to_scan_start = (x - 2, y - 2)

    try:
        start_x, start_y = area_to_scan_start
        for direction_y in range(3):
            for direction_x in range(3):
                scan_3x3 = (start_x + direction_x, start_y + direction_y)

                if (
                    scan_3x3[0] < 0
                    or scan_3x3[1] < 0
                    or scan_3x3[0] + 2 >= width
                    or scan_3x3[1] + 2 >= height
                ):
                    continue

                if is_open_3x3(scan_3x3, grid):
                    return False
        return True
    finally:
        add_wall(coords, direction, grid)


def get_breakable_walls(
        coords: tuple[int, int], grid: list[list[int]]
) -> list[str]:

    width = len(grid[0])
    height = len(grid)
    x, y = coords
    breakable_walls: list[str] = []

    for key, direction in CARDINAL_DIR.items():
        direction_x, direction_y = direction
        wall, _ = DIRECTION_WALLS[key]

        if grid[y][x] & wall:
            neighbor_x = x + direction_x
            neighbor_y = y + direction_y

            if (
                0 <= neighbor_x < width
                and 0 <= neighbor_y < height
                and can_open_without_3x3(coords, key, grid)
            ):
                breakable_walls.append(key)

    return breakable_walls
