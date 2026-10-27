# 共通DB接続[担当：タヌキ]
from flask import abort
# Flaskからabortというエラー処理用の機能の読み込み
import pymysql
# PythonからMySQLを扱うためのpymysql読み込み

# from util.DB import DB #（DB.pyの実装後有効にします）
# util/DB.pyのDBクラスの読み込み

# db_pool =DB.init_db_pool() #(DB.py実装後有効にします)
# 初期起動時にコネクションプールを作成、接続を確立する


# ユーザー関係[担当:タヌキ]
class User:
    # ユーザー関連の処理まとめ
    @classmethod
    # User.create（）の形で呼び出せるようにする
    def create(cls,name,email,password):
        # 新規ユーザー登録の関数
        conn= db_pool.get_conn()
        # コネクションプールからコネクションを借りる
        try:
            with conn.cursor() as cur:
                sql="INSERT INTO users(name,email,password) VALUES(%s,%s,%s);"
                # ユーザーテーブルに名前、メール、パスワードを追加するSQL文
                cur.execute(sql,(name,email,password))
                # SQL文の実行
                conn.commit()
                # SQL文結果の保存
                return cur.lastrowid
                # 今回追加した行のIDを取得app.pyに返す

        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # 上の処理失敗時の対応

        finally:
            db_pool.release(conn)
            # 借りたコネクションを返す

    @classmethod
    def find_by_email(cls,email):
        # 登録済みのメールを探す関数
        conn=db_pool.get_conn()
        #コネクションを借りる
        try:
            with conn.cursor() as cur:
                # 接続したコネクションにカーソルを作ってcurとして扱う
                sql="SELECT * FROM users WHERE email=%s;"
                # usersテーブルの指定したメールと一致するユーザーを検索
                cur.execute(sql,(email,))
                # SQL文の実行
                user=cur.fetchone()
                # 検索したユーザーを一件取り出す
                return user
                # app.pyに検索結果を返す
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # ｔｒｙの中でエラーが発生したらエラー文表示
        finally:
            db_pool.release(conn)
            # コネクション返却
    @classmethod
    def get_name_by_id(cls,user_id):
        # 調べたいユーザーのIDを受け取りユーザー名を調べる
        conn = db_pool.get_conn()
        # コネクションを借りてくる
        try:
            with conn.cursor() as cur:
                sql = "SELECT name FROM users WHERE id=%s;"
                # ユーザーテーブルから指定したIDの名前を検索
                cur.execute(sql,(user_id,))
                # sql文の実行
                user=cur.fetchone()
                # 実行結取得取得してuserに代入
            return user ['name'] if user else None
                # もしユーザーが見つかれば名前を返す見つからなければNoneを返す

        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # エラーが発生したときターミナルにエラー表示

        finally:
            db_pool.release(conn)
            # コネクションを返す
         


# 投稿関係[担当：湯コン]

# リアクション関係[担当：タヌキ]
class Reaction:
    @classmethod
    def create(cls,user_id,posts_id,stamp_id):
        conn=db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "INSERT INTO reaction (user_id,posts_id,stamp_id) VALUES (%s,%s,%s);"
                cur.execute(sql,(user_id,posts_id,stamp_id))
                conn.commit()
                # reactionテーブルにユーザーが押した新しいスタンプを1件追加
                # SQL文を実行して変更確定
        except pymysql.Error as e:
            print(f'エラーが発生しています:{e}')
            abort(500)
            # 発生したエラーをターミナルに表示

        finally:
            db_pool.release(conn)

    @classmethod
    def get_by_posts_id(cls,posts_id):
        conn=db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "SELECT * FROM reaction WHERE posts_id=%s ORDER BY created_at;"
                cur.execute(sql,(posts_id,))
                reactions = cur.fetchall()
                # reactionテーブルから指定したposts_idについているリアクションを全部取ってきてreactionに代入
            
            return reactions

        except pymysql.Error as e:
            print(f'エラーが発生しています:{e}')
            abort(500)
            # ターミナルにエラー表示

        finally:
            db_pool.release(conn)
