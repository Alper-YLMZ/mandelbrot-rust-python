use pyo3::prelude::*;

/// A Python module implemented in Rust.
#[pymodule]
mod mandel_rs {
    use pyo3::prelude::*;

    /// One Step of the rule z = z*z + c
    /// z = zx + zy*i and c = cx + cy*i, each store as two f64 numbers.
    /// Returns the new z as (zx, zy).
    #[pyfunction]
    fn step(zx: f64, zy: f64, cx: f64, cy: f64) -> (f64, f64) {
        // z*z = (zx*zx - zy*zy) + (2*zx*zy)*i, because i*i = -1
        let new_zx = (zx * zx) - (zy * zy) + cx;
        let new_zy = 2.0 * zx * zy + cy;
        (new_zx, new_zy)
    }

    /// Number of steps until z gets larger that 2, for the point c = cx + cy*i.
    /// Returns max_iter if z stays small for max_iter steps
    /// (then we count the point as inside the Mandelbrot set).
    #[pyfunction]
    fn escape_count(cx: f64, cy: f64, max_iter: u32) -> u32 {
        let mut zx = 0.0;
        let mut zy = 0.0;
        let mut n = 0;
        // |z| > 2 is the same as (zx*zx) + (zy*zy) > 4 (without square root)
        while n < max_iter && (zx * zx) + (zy * zy) <= 4.0 {
            (zx, zy) = step(zx, zy, cx, cy);
            n += 1;
        }
        n
    }
}
