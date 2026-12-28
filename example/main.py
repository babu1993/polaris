from polaris import PolarisExecutor, FileType
import logging
import sys
from polars import LazyFrame

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stdout,  # Defaults to sys.stderr if omitted
)

@PolarisExecutor({"input_args":[
    {
        "name": "student",
        "path": "~/school_snowflake_300mb/dim_student.csv",
        "type": FileType.CSV.value
    },
    {
        "name": "dept",
        "path": "~/school_snowflake_300mb/dim_department.csv",
        "type": FileType.CSV.value
    }
]})
def student_job(student:LazyFrame=None, dept=None, pol=None):
    print("Job...")
    print(type(pol))
    print(student.select(pol.col('marks_obtained').mean()).collect())


if __name__ == "__main__":
    student_job()