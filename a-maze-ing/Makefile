NAME		= a_maze_ing.py
CONFIG		= config.txt
P3		= python3
PIP		= $(P3) -m pip
FLAKE8		= flake8 . --exclude=.git,__pycache__,venv,.venv

MYPY_FLAGS	= --warn-return-any \
		  --warn-unused-ignores \
		  --ignore-missing-imports \
		  --disallow-untyped-defs \
		  --check-untyped-defs

all:		run

install:
		$(PIP) install --upgrade pip
		$(PIP) install flake8 mypy

run:
		$(P3) $(NAME) $(CONFIG)

debug:
		$(P3) -m pdb $(NAME) $(CONFIG)

lint:
		$(FLAKE8)
		mypy . $(MYPY_FLAGS)

lint-strict:
		$(FLAKE8)
		mypy . --strict

build:
		rm -rf mazegen-*.whl dist build *.egg-info
		$(P3) -m build
		cp dist/mazegen-*.whl .
		rm -rf dist build *.egg-info

clean:
		find . -type d -name "__pycache__" -exec rm -rf {} +
		find . -type d -name ".mypy_cache" -exec rm -rf {} +
		find . -type d -name ".pytest_cache" -exec rm -rf {} +
		find . -type d -name "*.egg-info" -exec rm -rf {} +
		rm -rf build dist maze.txt

.PHONY: all install run debug lint lint-strict build clean
