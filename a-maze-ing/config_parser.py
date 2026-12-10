
from dataclasses import dataclass


REQUIRED_KEYS = (
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT"
)
OPTIONAL_KEYS = ("SEED",)
ALLOWED_KEYS = REQUIRED_KEYS + OPTIONAL_KEYS


@dataclass
class MazeConfig:
    width: int
    height: int
    entry_coords: tuple[int, int]
    exit_coords: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None


# - PARSING HELPERS

def parse_dimensions(value: str, key: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise ValueError(f"{key} is not a valid integer (got '{value}')")

    if number <= 0:
        raise ValueError(f"{key} must be greater than 0 (got '{number}')")

    return number


def parse_coords(
        value: str, key: str, width: int, height: int
) -> tuple[int, int]:
    if value.count(",") != 1:
        raise ValueError(f"{key} must be in 'x,y' format (got '{value}')")

    x_coord, y_coord = value.split(",")
    try:
        x = int(x_coord.strip())
        y = int(y_coord.strip())
    except ValueError:
        raise ValueError(
                f"{key} coordinates must be integers (got '{value}')"
        )

    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(
            f"{key} is out of bounds for "
            f"{width}x{height} maze (got '{x}, {y}')"
        )

    return (x, y)


def parse_mode(value: str) -> bool:
    mode = value.lower()

    if mode == "true":
        return True
    if mode == "false":
        return False

    raise ValueError(f"PERFECT must be 'True' or 'False' (got '{value}')")


def parse_seed(value: str) -> int:
    try:
        seed = int(value)
    except ValueError:
        raise ValueError(f"SEED is not a valid integer (got '{value}')")

    return seed


def parse_output_file(name: str) -> str:
    if not name.endswith(".txt") or name == ".txt":
        raise ValueError(
                f"OUTPUT_FILE "
                f"must be a valid .txt filename (got '{name}')"
        )

    return name


# - PARSING

def parse_config(filepath: str) -> MazeConfig:
    str_config: dict[str, str] = {}

    try:
        with open(filepath, "r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        raise FileNotFoundError(f"file '{filepath}' not found")
    except PermissionError:
        raise PermissionError(f"permission denied for '{filepath}'")
    except IsADirectoryError:
        raise IsADirectoryError(f"'{filepath}' is a directory")
    except OSError as err:
        raise OSError(f"cannot read '{filepath}': {err.strerror}")

    # Check line syntax, unknown keys, duplicate keys
    for line_number, line in enumerate(lines, start=1):
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if line.count("=") != 1:
            raise ValueError(
                    f"Line {line_number}: expected a single '=' -> '{line}'"
                    )

        key, value = line.split("=")
        key = key.strip()
        value = value.strip()

        if key not in ALLOWED_KEYS:
            raise ValueError(f"Line {line_number}: unknown key '{key}'")
        if key in str_config:
            raise ValueError(f"Line {line_number}: duplicate key '{key}'")

        str_config[key] = value

    # Check missing keys
    missing: list[str] = []
    for key in REQUIRED_KEYS:
        if key not in str_config:
            missing.append(key)
    if missing:
        raise ValueError(f"Missing required keys: {', '.join(missing)}")

    # Validation and conversion values

    width = parse_dimensions(str_config["WIDTH"], "WIDTH")
    height = parse_dimensions(str_config["HEIGHT"], "HEIGHT")
    if width * height < 2:
        raise ValueError(
                "Maze must contain at least 2 cells (1x2 or 2x1)\n"
                f"(got '{width}x{height}')")

    entry_coords = parse_coords(str_config["ENTRY"], "ENTRY", width, height)
    exit_coords = parse_coords(str_config["EXIT"], "EXIT", width, height)
    if entry_coords == exit_coords:
        raise ValueError(
                f"ENTRY and EXIT cannot be the same cell {entry_coords}"
        )

    perfect = parse_mode(str_config["PERFECT"])
    seed = parse_seed(str_config["SEED"]) if "SEED" in str_config else None

    output_file = parse_output_file(str_config["OUTPUT_FILE"])

    return MazeConfig(
        width=width,
        height=height,
        entry_coords=entry_coords,
        exit_coords=exit_coords,
        output_file=output_file,
        perfect=perfect,
        seed=seed
    )
