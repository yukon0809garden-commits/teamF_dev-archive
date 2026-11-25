import os
import pymysql
    # pymysql：PythonからMySQLを操作する基本的なドライバ。これでpythonでSQL文を書いても指示が出せる。
from pymysqlpool.pool import Pool
    # pymysqlpool.pool：コネクションプーリングを作成する。
    # コネクションプーリング(CP)：データベースとの「接続（コネクション）」をあらかじめ複数作って貯めておき、必要なときに貸し借りする仕組み
    # CPがないと、毎回DBとの接続と切断を繰り返し、操作が重くなる。あらかじめ数を決めておき、コネクションを維持して軽量化を図る。

class CheckedPool(Pool):
    def get_conn(self):
        conn = super().get_conn()
        try:
            conn.ping(reconnect=True)
        except Exception:
            self.release(conn)
            raise
        return conn

class DB:
    @classmethod
    def init_db_pool(cls):
        pool = CheckedPool(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_DATABASE'),
            max_size=5, # コネクションプールの最大数
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor, # DBからの取得結果をpythonの辞書型で返す
            autocommit=True
        )

        pool.init()
        return pool