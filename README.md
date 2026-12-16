# mandelbrot-rust-python

Draws the Mandelbrot set. Rust computes how many steps each pixel needs to escape, and Python turns these numbers into an image. The Rust code is a Python module, built with [PyO3](https://pyo3.rs) and [maturin](https://www.maturin.rs).

Work in progress: So far the module computes the escape count for one rule.

## Requirements

Tested on Ubuntu 26 with Python 3.14.

```bash
sudo apt install -y build-essential curl git python3 python3-venv
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source "$HOME/.cargo/env"
```

## Build

```bash
git clone https://github.com/nimodb/mandelbrot-rust-python.git
cd mandelbrot-rust-python
python3 -m venv .venv
source .venv/bin/activate
pip install maturin
maturin develop --release
```

Use `--release`. Without it, Rust builds in debug mode, and the computation is many times slower.

To check the build:

```bash
python -c "import mandel_rs; print(mandel_rs.step(1.0, 0.0, 1.0, 0.0))"
```

This prints `(2.0, 0.0)`.

## How it works

Each pixel belongs to one point `c` on the plane: `c = cx + cy*i`, where `cx` is the horizontal and `cy` is the vertical position. If `z` gets larger that `2`, the point is outside the Mandelbrot set. If it stays small, the point is inside.

Rust has no built-it complex number type, so `z` and `c` are stored as two `f64` numbers. Because `i*i = -1`, one step is:

```text
new zx = zx*zx - zy*zy + cx
new zy = 2*zx*zy + cy
```

The program counts the steps until `z` gets larger that `2`. This number is the escape count. Since `|z| > 2` is the same as `zx*zx + zy*zy > 4`, no square root is needed. If `z` is still small after `max_iter` steps, the point counts as inside the set, and the escape count is `max_iter`.

## Python functions

`mandel_rs.step(zx, zy, cx, cy)`: one step of the rule. Returns the new z as a tuple `(zx, zy)`.

`mandel_rs.escape_count(cx, cy, max_iter)`: the escape count for the point `c = cx + cy*i`.

## Scripts

- `scripts/step_demo.py`: prints the first four steps of the rule for `c = 1` and `c = i`.
- `scripts/escape_demo.py`: prints the escape count for five points, with `max_iter = 100`.

## License

MIT, see [LICENSE](LICENSE).
