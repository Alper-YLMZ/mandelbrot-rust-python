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
}
