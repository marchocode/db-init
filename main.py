import pymysql
import yaml
import gzip
from datetime import datetime

def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def export_create_table(cursor, db_name):
    """导出所有表的 CREATE TABLE 语句"""
    cursor.execute(f"SHOW TABLES FROM `{db_name}`;")
    tables = [row[0] for row in cursor.fetchall()]

    out_file = f"{db_name}_struct.sql.gz"
    with gzip.open(out_file, "wt", encoding="utf-8") as f:

        f.write(f"USE `{db_name}`;\n\n")

        for table in tables:

            print(f"Exporting table structure for: {table}")
            cursor.execute(f"SHOW CREATE TABLE `{table}`;")
            create_stmt = cursor.fetchone()[1]
            f.write(f"-- Table structure for `{table}`\n")
            f.write(f"{create_stmt};\n\n")

def export_table_data(cursor,db_name, tables):
    """导出指定表的数据"""

    out_file = f"{db_name}_data.sql.gz"
    with gzip.open(out_file, "wt", encoding="utf-8") as f:

        for table in tables:

            print(f"Exporting data for table: {table}")
            f.write(f"-- Data for `{table}` Start\n")

            cursor.execute(f"SELECT * FROM `{table}`;")
            rows = cursor.fetchall()
            if not rows:
                continue

            col_names = [f'`{desc[0]}`' for desc in cursor.description]
            for row in rows:
                values = []
                for val in row:
                    if val is None:
                        values.append("NULL")
                    elif isinstance(val, (int, float)):
                        values.append(str(val))
                    else:
                        values.append("'" + str(val).replace("'", "''") + "'")
                
                f.write(f"INSERT INTO `{db_name}`.`{table}` ({', '.join(col_names)}) VALUES ({', '.join(values)});\n")
            f.write(f"-- Data for `{table}` End\n")

def main():
    cfg = load_config()

    conn = pymysql.connect(
        host=cfg["mysql"]["host"],
        port=cfg["mysql"]["port"],
        user=cfg["mysql"]["user"],
        password=cfg["mysql"]["password"],
        database=cfg["mysql"]["database"],
        charset="utf8mb4"
    )
    cursor = conn.cursor()

    # 导出表结构
    export_create_table(cursor, cfg["mysql"]["database"])

    # 导出字典表数据
    export_table_data(cursor, cfg["mysql"]["database"],cfg["dictionary_tables"])

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()
