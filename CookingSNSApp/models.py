# 共通DB接続[担当：タヌキ]
from flask import abort
# Flaskからabortというエラー処理用の機能の読み込み
import pymysql
# PythonからMySQLを扱うためのpymysql読み込み

from util.DB import DB 
# util/DB.pyのDBクラスの読み込み

db_pool =DB.init_db_pool()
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
                sql="INSERT INTO users(user_name,email,password) VALUES(%s,%s,%s);"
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
                sql = "SELECT user_name FROM users WHERE id=%s;"
                # ユーザーテーブルから指定したIDの名前を検索
                cur.execute(sql,(user_id,))
                # sql文の実行
                user=cur.fetchone()
                # 実行結取得取得してuserに代入
            return user ['user_name'] if user else None
                # もしユーザーが見つかれば名前を返す見つからなければNoneを返す

        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # エラーが発生したときターミナルにエラー表示

        finally:
            db_pool.release(conn)
            # コネクションを返す
         


# 投稿関係[担当：湯コン]
class Post:
    @classmethod
    def get_since(cls, since):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                # 削除されておらず、基準日時以降に作成された投稿を取得
                sql = "SELECT * FROM posts WHERE deleted_at IS NULL AND created_at >= %s ORDER BY created_at DESC;"
                cur.execute(sql, (since,))
                posts = cur.fetchall()
            return posts
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
        finally:
            db_pool.release(conn)

    @classmethod
    def get_by_user_id(cls, user_id):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = """
                    SELECT * FROM posts
                    WHERE deleted_at IS NULL AND user_id = %s
                    ORDER BY created_at DESC, id DESC;
                """
                cur.execute(sql, (user_id,))
                posts = cur.fetchall()
            return posts
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
        finally:
            db_pool.release(conn)

    @classmethod
    def delete(cls, post_id):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                # 削除日時を記録して論理削除する
                sql = "UPDATE posts SET deleted_at = NOW() WHERE id = %s;"
                cur.execute(sql, (post_id,))
                conn.commit()
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
        finally:
            db_pool.release(conn)

    @classmethod
    def find_by_id(cls, post_id):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "SELECT * FROM posts WHERE id=%s AND deleted_at IS NULL;"
                cur.execute(sql, (post_id,))
                post = cur.fetchone()
            return post
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
        finally:
            db_pool.release(conn)

    @classmethod
    def create(cls, user_id, title, content, picture=None):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "INSERT INTO posts (user_id, meal_name, content, picture) VALUES (%s, %s, %s, %s);"
                cur.execute(sql, (user_id, title, content, picture ))
                conn.commit()
                return cur.lastrowid
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
        finally:
            db_pool.release(conn)

#（※追記）編集したデータを保存する処理
    @classmethod
    def update(cls, post_id, title, content, picture=None):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                if picture is not None:
                    #新しい写真が選ばれた場合のみ、更新をする
                    sql = "UPDATE posts SET meal_name=%s, content=%s, picture=%s WHERE id=%s AND deleted_at IS NULL;"
                    cur.execute(sql, (title, content, picture, post_id))
                else:
                    sql = "UPDATE posts SET meal_name=%s, content=%s WHERE id=%s AND deleted_at IS NULL;"
                    cur.execute(sql, (title, content, post_id))
                conn.commit()
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
        finally:
            db_pool.release(conn)


# リアクション関係[担当：タヌキ]
class Reaction:
    @classmethod
    def create(cls, user_id, posts_id, stamp_id):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "INSERT INTO reaction (user_id,posts_id,stamp_id) VALUES (%s,%s,%s);"
                cur.execute(sql, (user_id, posts_id, stamp_id))
                conn.commit()
                # ユーザーが押したリアクションを1件追加
        except pymysql.Error as e:
            print(f'エラーが発生しています:{e}')
            abort(500)
        finally:
            db_pool.release(conn)

    @classmethod
    def get_by_posts_id(cls, posts_id):
        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "SELECT * FROM reaction WHERE posts_id=%s ORDER BY created_at;"
                cur.execute(sql, (posts_id,))
                reactions = cur.fetchall()
            return reactions
        except pymysql.Error as e:
            print(f'エラーが発生しています:{e}')
            abort(500)
        finally:
            db_pool.release(conn)