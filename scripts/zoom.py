"""Shows the Mandelbrot set in a window"""

import math
import matplotlib.pyplot as plt
from matplotlib.backend_bases import MouseEvent, KeyEvent
from matplotlib.widgets import RectangleSelector

import coloring
import mandel_rs

# image size in pixels: window on the plane always keeps this shape
N_COLS = 800
N_ROWS = 768
# whole set: (x_min, x_max, y_min ,y_max), 2.5 wide and 2.4 high like the image
START_WINDOW = (-2.0, 0.5, -1.2, 1.2)
START_MAX_ITER = 100
# height / width of the window on the plane, the same as of the image
ASPECT = N_ROWS / N_COLS
# f64 has about 16 significant digits: below this width, neighboring pixels
# get the same cx, and image turns into blocks
MIN_WIDTH = 1e-12


class ZoomViewer:
    """A matplotlib window that shows one part of the plane."""

    def __init__(self):
        self.fig, self.ax = plt.subplots(figsize=(8, 7.68))
        self.picture = None
        # for "back" key
        self.history = []
        self.display(
            compute_rgba(START_WINDOW, START_MAX_ITER), START_WINDOW, START_MAX_ITER
        )
        # draw a rectangle with left mouse button to zoom into it
        self.selector = RectangleSelector(
            self.ax,
            self.on_select,
            button=[1],
            minspanx=5,
            minspany=5,
            spancoords="pixels",
            useblit=True,
        )
        # key "b" goes back to perv view
        self.fig.canvas.mpl_connect("key_press_event", self.on_key)

    def on_key(self, event: KeyEvent):
        """called my matplotlib for every key press in window"""
        if event.key == "b" and self.history:
            rgba, window, max_iter = self.history.pop()
            self.display(rgba, window, max_iter)

    def display(self, rgba, window, max_iter):
        """Shows image rgba for window = (x_min, x_max, y_min, y_max)."""
        x_min, x_max, y_min, y_max = window
        if self.picture is None:
            # first image: create it; extent puts plane's numbers on the axes
            self.picture = self.ax.imshow(rgba, extent=(x_min, x_max, y_min, y_max))
        else:
            # later images: replace the pixels and the numbers of the old one
            self.picture.set_data(rgba)
            self.picture.set_extent((x_min, x_max, y_min, y_max))
        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min, y_max)
        self.ax.set_title(
            f"x: {x_min:.6g} .. {x_max:.6g}   y: {y_min:.6g} .. {y_max:.6g}   max_iter = {max_iter}"
        )
        self.window = window
        self.max_iter = max_iter
        self.rgba = rgba
        # ask matplotlib to redraw window when it has time
        self.fig.canvas.draw_idle()

    def on_select(self, press: MouseEvent, release: MouseEvent):
        """called by the RectangleSelector when mouse button is released"""
        if None in (press.xdata, press.ydata, release.xdata, release.ydata):
            return
        # rectangle can be drawn in any direction, so sort the corners
        x_min, x_max = sorted((press.xdata, release.xdata))
        y_min, y_max = sorted((press.ydata, release.ydata))
        window = x_min, x_max, y_min, y_max
        # keep the center of the rectangle, and make it wider or higher (never smaller) until it has the shape of the image,
        # so pixels stay square
        center_x = (x_min + x_max) / 2
        center_y = (y_min + y_max) / 2
        width = max(x_max - x_min, (y_max - y_min) / ASPECT)
        height = width * ASPECT
        if width < MIN_WIDTH:
            print(
                f"can't zoom deeper: the window would be {width:.3g} wide, below f64 precision"
            )
            return
        window = (
            center_x - width / 2,
            center_x + width / 2,
            center_y - height / 2,
            center_y + height / 2,
        )
        # deeper zoom needs more steps: 100 more for each zoom factor of 10
        zoom = (START_WINDOW[1] - START_WINDOW[0]) / width
        max_iter = round(START_MAX_ITER * (1 + math.log10(zoom)))
        # remember current view, then show the new one
        self.history.append((self.rgba, self.window, self.max_iter))
        self.display(compute_rgba(window, max_iter), window, max_iter)


def compute_rgba(window, max_iter):
    """computes the image for window = (x_min, x_max, y_min, y_max) and shows it."""
    x_min, x_max, y_min, y_max = window
    counts = mandel_rs.image_counts_fast(
        N_COLS, N_ROWS, x_min, x_max, y_min, y_max, max_iter
    )
    return coloring.to_rgba(counts, max_iter)


if __name__ == "__main__":
    viewer = ZoomViewer()
    plt.show()
