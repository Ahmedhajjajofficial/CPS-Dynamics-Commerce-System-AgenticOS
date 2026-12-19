use pyo3::prelude::*;

/// Exact cosine similarity for equal-length dense vectors.
#[pyfunction]
fn cosine_similarity(left: Vec<f32>, right: Vec<f32>) -> PyResult<f32> {
    if left.len() != right.len() {
        return Err(pyo3::exceptions::PyValueError::new_err("vectors must have equal dimensions"));
    }
    if left.is_empty() {
        return Err(pyo3::exceptions::PyValueError::new_err("vectors must not be empty"));
    }
    let mut dot = 0.0_f64;
    let mut l2 = 0.0_f64;
    let mut r2 = 0.0_f64;
    for (a, b) in left.iter().zip(right.iter()) {
        let (a, b) = (*a as f64, *b as f64);
        dot += a * b;
        l2 += a * a;
        r2 += b * b;
    }
    if l2 == 0.0 || r2 == 0.0 { return Ok(0.0); }
    Ok((dot / (l2.sqrt() * r2.sqrt())) as f32)
}

#[pyfunction]
fn runtime_version() -> &'static str { "bumble-native/0.1.0" }

#[pymodule]
fn bumble_native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(cosine_similarity, module)?)?;
    module.add_function(wrap_pyfunction!(runtime_version, module)?)?;
    Ok(())
}
