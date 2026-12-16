# mandelbrot-rust-python

Draws the Mandelbrot set. Rust computes how many steps each pixel needs to escape, and Python turns these numbers into an image. The Rust code is a Python module, built with [PyO3](https://pyo3.rs) and [maturin](https://www.maturin.rs).

Work in progress: the module has only a test function so far.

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
python -c "import mandel_rs; print(mandel_rs.sum_as_string(2, 3))"
```

This prints `5`.

## License

MIT, see [LICENSE](LICENSE).
