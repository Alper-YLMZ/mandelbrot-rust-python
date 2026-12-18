import argparse
import numpy as np
import mandel_rs
import matplotlib
import matplotlib.pyplot as plt
from pathlib import Path


parser = argparse.ArgumentParser(
    description="Draw the Mandelbrot set as a PNG image.",
    # show the default value of each option in --help
    formatter_class=argparse.ArgumentDefaultsHelpFormatter,
)
parser.add_argument("--max-iter", type=int, default=100, help="steps before a point counts as inside the set")
parser.add_argument("--n-cols", type=int, default=800, help="image width in pixels")
parser.add_argument("--x-min", type=float, default=-2.0, help="left edge of the window")
parser.add_argument("--x-max", type=float, default=0.5, help="right edge of the window")
parser.add_argument("--y-min", type=float, default=-1.2, help="bottom edge of the window")
parser.add_argument("--y-max", type=float, default=1.2, help="top edge of the window")
parser.add_argument("--output", type=Path, default=Path("output/mandelbrot.png"), help="PNG file to write")
parser.add_argument("--cmap", default="magma", help="matplotlib colormap name, for example viridis or twilight")
args = parser.parse_args()
if args.x_min >= args.x_max or args.y_min >= args.y_max:
    parser.error("x-min must be smaller than x-max, and y-min smaller than y-max")
if args.cmap not in matplotlib.colormaps:
    parser.error(
        f"unknown colormap {args.cmap!r}: not a matplotlib colormap "
        "(examples: magma, viridis, twilight)"
    )


# same scale left-right and up-down, so the picture is not stretched
n_rows = round(args.n_cols * (args.y_max - args.y_min) / (args.x_max - args.x_min))

"""_summary_"""
# counts = mandel_rs.image_counts(
#     args.n_cols, n_rows, args.x_min, args.x_max, args.y_min, args.y_max, args.max_iter
# )
# image = np.array(counts)

"""NumPy array of n_rows x n_cols, straight from Rust"""
# image = mandel_rs.image_counts_array(
#     args.n_cols, n_rows, args.x_min, args.x_max, args.y_min, args.y_max, args.max_iter
# )

"""NumPy array of n_rows x n_cols, computed on all CPU cores"""
# image = mandel_rs.image_counts_parallel(
#     args.n_cols, n_rows, args.x_min, args.x_max, args.y_min, args.y_max, args.max_iter
# )

"""NumPy array of n_rows x n_cols, computed on all CPU cores,
with the shortcut for the main cardioid and period-2 bulb
"""
image = mandel_rs.image_counts_fast(
    args.n_cols, n_rows, args.x_min, args.x_max, args.y_min, args.y_max, args.max_iter
)

print(image.shape, image.dtype, image.min(), image.max())

# create the folder output/ if it doesn't exist yet
args.output.parent.mkdir(parents=True, exist_ok=True)

inside = image == args.max_iter
colored = np.ma.masked_where(inside, np.log(image))
cmap = matplotlib.colormaps[args.cmap].with_extremes(bad="black")
# vmin=-1.0: the color scale starts below log(1) = 0, so count 1 is dark
# purple and not black (black is only for points inside the set)
plt.imsave(args.output, colored, cmap=cmap, vmin=-1.0)
print("saved", args.output)