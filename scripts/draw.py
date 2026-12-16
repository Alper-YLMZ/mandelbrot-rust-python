import numpy as np
import mandel_rs
import matplotlib.pyplot as plt
from pathlib import Path


MAX_ITER = 10
X_MIN, X_MAX = -2.0, 0.5
Y_MIN, Y_MAX = -1.2, 1.2
N_COLS = 800

# same scale left-right and up-down, so the picture is not stretched
N_ROWS = round(N_COLS * (Y_MAX - Y_MIN) / (X_MAX - X_MIN))

counts = mandel_rs.image_counts(N_COLS, N_ROWS, X_MIN, X_MAX, Y_MIN, Y_MAX, MAX_ITER)
image = np.array(counts)
print(image.shape, image.dtype, image.min(), image.max())

OUTPUT = Path("output/mandelbrot.png")
# create the folder output/ if it doesn't exist yet
OUTPUT.parent.mkdir(exist_ok=True)
# one count = one pixel; the colormap turns counts into colors
plt.imsave(OUTPUT, image, cmap="magma")
print("saved", OUTPUT)