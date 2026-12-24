use polars::prelude::*;
use pyo3::prelude::*;
use pyo3_polars::derive::polars_expr;
use pyo3_polars::PolarsAllocator;
use polars_plan::dsl::FieldsMapper;


fn infer_type_of_fist_series(input_fields: &[Field]) -> PolarsResult<Field> {
    let out_type = FieldsMapper::new(input_fields).with_same_dtype();
    out_type
}

#[polars_expr(output_type=Float64)]
pub fn polaris_mean(inputs: &[Series]) -> PolarsResult<Series> {
    println!("Inside polaris mean");
    let m: Option<f64> = inputs[0].mean();
    Ok(Series::new(inputs[0].name().clone(), &[m]))
}