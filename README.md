# mandelbrot-rust-python

[![CI](https://github.com/nimodb/mandelbrot-rust-python/actions/workflows/ci.yml/badge.svg)](https://github.com/nimodb/mandelbrot-rust-python/actions/workflows/ci.yml)

![The Mandelbrot set, drawn with the default settings](docs/mandelbrot.png)

Draws the Mandelbrot set. Rust computes how many steps each pixel needs to escape, and Python turns these numbers into an image. The Rust code is a Python module, built with [PyO3](https://pyo3.rs) and [maturin](https://www.maturin.rs).

The repository also has the same computation in pure Python and with NumPy, and a benchmark that compares them with Rust on one core and on all cores.

## Requirements

Tested on Ubuntu 26 with Python 3.14.4 and Rust 1.100.1.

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
pip install --group dev
maturin develop --release
```

Use `--release`. Without it, Rust builds in debug mode, and the computation is many times slower.

To check the build:

```bash
python3 -c "import mandel_rs; print(mandel_rs.step(1.0, 0.0, 1.0, 0.0))"
```

This prints `(2.0, 0.0)`.

## Tests

```bash
pytest
```

Github Actions runs the tests on every pull request and every push to `main`, on a fresh Ubuntu machine (see `.github/workflows/ci.yml`).

The tests are in `tests/`. They check the Rust functions against values computed by hand, and check that all five versions (Rust with lists, NumPy array and all cores, pure Python, NumPy) give the same counts.

## Run

```bash
python3 scripts/draw.py
```

This writes `output/mandelbrot.png`, 800 × 768 pixels. The window is the part of the plane that the image shows. The number of rows follows from the window, so that one pixel covers the same distance left-right and up-down.

| Option               | Default                 | Description                                            |
| :------------------- | :---------------------- | :----------------------------------------------------- |
| `--max-iter`         | `100`                   | Maximum iterations before a point is considered in-set |
| `--n-cols`           | `800`                   | Image width in pixels                                  |
| `--x-min`, `--x-max` | `-2.0`, `0.5`           | Horizontal bounds of the complex plane                 |
| `--y-min`, `--y-max` | `-1.2`, `1.2`           | Vertical bounds of the complex plane                   |
| `--output`           | `output/mandelbrot.png` | Output PNG file path                                   |
| `--cmap`             | `magma`                 | Matplotlib colormap name, e.g. `viridis` or `twilight` |

Example: a zoom into "seahorse valley".

```bash
python3 scripts/draw.py --x-min -0.8 --x-max -0.7 --y-min 0.05 --y-max 0.15 --max-iter 500 --output output/seahorse.png
```

![Seahorse valley](docs/seahorse.png)

## How it works

Each pixel belongs to one point `c` on the plane: `c = cx + cy*i`, where `cx` is the horizontal and `cy` the vertical position. Starting with `z = 0`, the program applies the rule `z = z*z + c` again and again. If `z` gets larger than 2, the point is outside the Mandelbrot set. If it stays small, the point is inside.

Rust has no built-in complex number type, so `z` and `c` are each stored as two `f64` numbers. Because `i*i = -1`, one step is:

```text
new zx = zx*zx - zy*zy + cx
new zy = 2*zx*zy + cy
```

The program counts the steps until `z` gets larger than 2. This number is the escape count. Since `|z| > 2` is the same as `zx*zx + zy*zy > 4`, no square root is needed. If `z` is still small after `max_iter` steps, the point counts as inside the set, and the escape count is `max_iter`.

Each row of the image covers the plane from `x_min` to `x_max`. One pixel is `dx = (x_max - x_min) / n_cols` wide, and pixel number `col` uses the point in its middle: `cx = x_min + (col + 0.5) * dx`. All pixels in a row have the same `cy`.

The image has `n_rows` rows and covers the plane from `y_min` (bottom) to `y_max` (top). One row is `dy = (y_max - y_min) / n_rows` high. Row number `row` (0 is the top row) uses the height of its middle: `cy = y_max - (row + 0.5) * dy`.

`scripts/draw.py` colors the image with the matplotlib colormap "magma" by default; `--cmap` chooses another one. Points inside the set are black. For the other points the color comes from `log(escape count)`: most points escape after only a few steps, and the log spreads these small counts over a larger part of the colormap.

## Speed results

Measured with `scripts/benchmark.py`:

- Image: 800 × 768 pixels
- CPU: AMD Ryzen 7 260, 8 cores, 16 threads
- Ubuntu 26, Python 3.14.4, Rust 1.100.1, PyO3 0.30
- Rust and NumPy: shortest of 5 runs. Pure Python: one run.

With `max_iter = 100` (`python scripts/benchmark.py`):

| Version                         | Time (ms) | Speedup (vs. pure Python) |
| :------------------------------ | --------: | ------------------------: |
| Pure Python                     |    1395.6 |                      1.0x |
| NumPy                           |     573.6 |                      2.4x |
| Rust (1 core) -> Python lists   |      37.3 |                     37.4x |
| Rust (1 core) -> NumPy array    |      34.0 |                     41.0x |
| Rust (all cores) -> NumPy array |       3.0 |                    459.3x |

With `max_iter = 1000` (`python scripts/benchmark.py --max-iter 1000`):

| Version                         | Time (ms) | Speedup (vs. pure Python) |
| :------------------------------ | --------: | ------------------------: |
| Pure Python                     |   11671.9 |                      1.0x |
| NumPy                           |    4925.4 |                      2.4x |
| Rust (1 core) -> Python lists   |     303.4 |                     38.5x |
| Rust (1 core) -> NumPy array    |     297.5 |                     39.2x |
| Rust (all cores) -> NumPy array |      23.9 |                    487.8x |

The times change a little from run to run, and more on other computers or on battery.

The NumPy version is slower than it could be: in each step it creates about ten temporary arrays as large as the image, and writing them to memory and reading them back takes most of its time.

The two "1 core" Rust rows do the same computation. Returning a NumPy array saves the time for building 768 Python lists: about 3 ms with `max_iter = 100` and about 6 ms with `max_iter = 1000`. The difference grows because Python reuses ready-made objects for the numbers -5 to 256; with `max_iter = 1000`, larger counts need new objects.

On all cores, Rust is 11 to 12 times faster than on one core. The 16 threads run on 8 cores, so two threads share each core, and with all cores busy each core runs at a lower clock speed.

## Python functions

- `mandel_rs.step(zx, zy, cx, cy)`: one step of the rule. Returns the new `z` as a tuple `(zx, zy)`.
- `mandel_rs.escape_count(cx, cy, max_iter)`: the escape count for the point `c = cx + cy*i`.
- `mandel_rs.row_counts(n_cols, x_min, x_max, cy, max_iter)`: the escape counts for one row of `n_cols` pixels, from left to right, as a list.
- `mandel_rs.image_counts(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: the escape counts for the whole image, as a list of `n_rows` rows (top row first). Each row is a list of `n_cols` counts.
- `mandel_rs.image_counts_array(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: the same counts as `image_counts`, as a NumPy array of shape `(n_rows, n_cols)` with type `uint32`. Faster, because Rust doesn't build a Python list for each row.
- `mandel_rs.image_counts_parallel(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: the same NumPy array as `image_counts_array`, but the rows are computed in parallel on all CPU cores (Rust library rayon).

## Scripts

- `scripts/step_demo.py`: prints the first four steps of the rule for `c = 1` and `c = i`.
- `scripts/escape_demo.py`: prints the escape count for five points, with `max_iter = 100`.
- `scripts/row_demo.py`: prints the escape counts for three short rows, and the Mandelbrot set as text in the terminal.
- `scripts/image_demo.py`: prints the counts for a 4 × 3 image, and the Mandelbrot set as text, using `image_counts`.
- `scripts/image_array_demo.py`: prints the NumPy array from `image_counts_array` for a 4 × 3 image, and checks that it has the same counts as `image_counts`.
- `scripts/image_parallel_demo.py`: prints the NumPy array from `image_counts_parallel` for a 4 × 3 image, and checks that it has the same counts as `image_counts_array`.
- `scripts/draw.py`: computes the escape counts and saves the image as PNG. See "Run" for the options.
- `scripts/mandel_py.py`: the same computation in pure Python, for the speed comparison. Run it directly to check that it gives the same counts as the Rust module.
- `scripts/mandel_np.py`: the same computation with NumPy, for the speed comparison. Each step works on all pixels at once. Run it directly to check that it gives the same counts as the Rust module.
- `scripts/benchmark.py`: measures the time of the Rust, NumPy and pure Python versions for the same image and prints a table. Options: `--n-cols`, `--max-iter`, `--repeats` (see `--help`).

## Project layout

```text
Cargo.toml                Rust package settings and dependencies
Cargo.lock                exact versions of the Rust dependencies
pyproject.toml            build settings for maturin and pip
src/lib.rs                Rust code of the Python module mandel_rs
scripts/draw.py           draws the image as PNG (see "Run")
scripts/*_demo.py         small demos of the functions in mandel_rs
scripts/mandel_py.py      pure Python version of the computation
scripts/mandel_np.py      NumPy version of the computation
scripts/benchmark.py      measures the speed of the three versions
docs/                     images for this README
LICENSE                   MIT license text
.github/workflows/ci.yml  CI: builds the module and runs the tests on GitHub
```

## License

MIT, see [LICENSE](LICENSE).
