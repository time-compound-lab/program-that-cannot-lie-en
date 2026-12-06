# Code for *The Program That Cannot Lie*

From Lambda Calculus to Dependent Types, Following the Curry–Howard Correspondence

All the code from *The Program That Cannot Lie* by Cole Ducade (Time & Compound Lab).

## Get the code

- Click the green **Code** button, then **Download ZIP**.
- Or with git: `git clone https://github.com/time-compound-lab/program-that-cannot-lie-en.git`

## Run it

Requirements: Python 3.12 (standard library only; every file was run and checked with 3.12)

Example:

```
cd ch04
PYTHONPATH=../lib python3 check.py
```

## Layout

Folders follow the book: `ch01` is Chapter 1, `ch19` is Chapter 19. The parts shared across chapters (the evaluators and type checkers) are in `lib/`. Chapter code imports from `lib/`, so go into the chapter folder and run `PYTHONPATH=../lib python3 file.py` (in Windows PowerShell: `$env:PYTHONPATH="..\lib"; python file.py`). Chapter files end with a comment holding the output printed in the book.

## License

MIT. Copy it, change it, use it.
