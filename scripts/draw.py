import numpy as np
import mandel_rs
import matplotlib
import matplotlib.pyplot as plt
from pathlib import Path


MAX_ITER = 100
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
inside = image == MAX_ITER
colored = np.ma.masked_where(inside, np.log(image))
cmap = matplotlib.colormaps["magma"].with_extremes(bad="black")
# vmin=-1.0: the color scale starts below log(1) = 0, so count 1 is dark
# purple and not black (black is only for points inside the set)
plt.imsave(OUTPUT, colored, cmap=cmap, vmin=-1.0)
print("saved", OUTPUT)