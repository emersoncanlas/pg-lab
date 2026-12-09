from psycopg_pool import ConnectionPool 
from psycopg.rows import dict_row 
from app.core.config import DATABASE_URL

pool=ConnectionPool(
    conninfo=DATABASE_URL,
    min_size=1,
    max_size=5, 
    kwargs={"row_factory":dict_row,
    "connect_timeout":10,
    "prepare_threshold":None},
    open=True
)

