import tempfile
from pyiceberg.catalog import load_catalog
from pyiceberg.schema import Schema
from pyiceberg.types import NestedField, IntegerType, StringType
import pyarrow as pa

# prepare local paths
warehouse_path = tempfile.mkdtemp(dir=".")
db_file = f"sqlite:///{warehouse_path}/pyiceberg_catalog.db"

# 1) load SQL catalog
catalog = load_catalog(
    "local_sql",
    type="sql",
    uri=db_file,
    warehouse=f"file://{warehouse_path}",
)

print("Loaded catalog:", catalog)

# 2) create namespace
catalog.create_namespace("db1")

# 3) define schema
schema = Schema(
    NestedField(1, "id", IntegerType(), required=True),
    NestedField(2, "name", StringType(), required=False),
)

# 4) create table
table = catalog.create_table(
    "db1.users",
    schema=schema,
)

# 5) append data
arrow_schema = pa.schema([
    pa.field("id", pa.int32(), nullable=False),
    pa.field("name", pa.string(), nullable=True),
])

data = pa.Table.from_arrays(
    [
        pa.array([1, 2], type=pa.int32()),
        pa.array(["Alice", "Bob"], type=pa.string()),
    ],
    schema=arrow_schema,
)
table.append(data)

# 6) read back
# read
arrow_table = table.scan().to_arrow()

# inspect schema
print(arrow_table.schema)

# access columns
ids = arrow_table.column("id")
names = arrow_table.column("name")

print(ids.to_pylist(), names.to_pylist())
