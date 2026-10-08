# DBに対する処理をまとめたファイル
# 実際に際にDBに命令する
# このアプリではCURDのC：作成（Create）R:読み込み（read）を利用してアプリを作っている
# D：削除（delete）はSQL文のUPDATEを使っている
# 投稿やコメントを編集するようなU：更新（update）は実装されていない

from flask import abort
# Flaskから abort というエラー処理用の機能を読み込む

import pymysql
# PythonからMySQLを扱うための PyMySQL を読み込む
# MySQL関係のエラーを読み込むために使ってたりする

from util.DB import DB
# util/DB.py にある DB クラスを、この models.py で使えるように読み込む
# models.pyがデータベースを使えるようにする準備


db_pool = DB.init_db_pool()
# 初期起動時にコネクションプールを作成し接続を確立


# ユーザークラス
class User:
    # ユーザー関連まとめ
    @classmethod
    def create(cls, name, email, password):
        # User クラスに、新しいユーザーを作る create という処理を定義する
        # cls      → Userクラス自身
        # name     → ユーザー名
        # email    → メールアドレス
        # password → ハッシュ化済みパスワード

        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s);"
                # users テーブルに、新しいユーザーを1件追加する

                cur.execute(sql, (name, email, password))
                # SQL文実行

                conn.commit()
                # SQLの変更を確定

                # AUTO_INCREMENT された id を返す
                return cur.lastrowid
                # さっき INSERT した新しいユーザーのIDをapp.pyに返す
                # AUTO_INCREMENT->MySQLが自動でIDを付ける
                # cur.lastrowid->「今追加した行のID」を取得する
            
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # さっき e に入ったエラー内容を、ターミナルに表示する
            # HTTPステータスコード５００番

        finally:
            db_pool.release(conn)
            # コネクションプールにDB接続を返す

    @classmethod
    def find_by_email(cls, email):
        # User クラスに、メールアドレスでユーザーを探す find_by_email という処理を定義する
        # cls->Userクラス自身
        # email->探したいメール

        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "SELECT * FROM users WHERE email=%s;"
                # userテーブルの指定したメールと一致するユーザーを検索

                cur.execute(sql, (email,))
                # SQL文実行

                user = cur.fetchone()
                # さっき検索したユーザーを１件取り出してuserに代入

            return user
            # 呼び出された場所に返す（app.pyのuser = User.find_by_email(email)）
        
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # ｔｒｙの中でエラーが出たらターミナスにエラー文表示
            # HTTPステータスコード５００番

        finally:
            db_pool.release(conn)
            # コネクションプールにコネクションを返す


    @classmethod
    # get_name_by_idはUserクラスに属する目印

    def get_name_by_id(cls, user_id):
        # Userクラスと調べたいユーザーIDを取得する処理ユーザーの名前を調べる
        # cls->このクラス自身（Userクラス）
        # user_id->外から渡されるユーザーID
        # user_idの実際の値はapp.pyのpost['user_id']から渡されてる


        conn = db_pool.get_conn()
        # コネクションプールからDB接続を一つ借りてconnに代入

        try:
            # ｔｒｙの中を実行エラーが出たらexcept

            with conn.cursor() as cur:
                # 直前で用意したconn(DB接続)を使ってSQLを送るためのカーソルを作る
                # 作ったカーソルはcurと名前を付ける
                # with->中のカーソルを使って使い終わったらかたずける

                sql = "SELECT name FROM users WHERE id=%s;"
                # userテーブルから指定したIDのユーザーの名前を取得
                # sqlに代入　   ％S->実際のuser_idを入れるための場所だけ確保

                cur.execute(sql, (user_id,))
                # さっき作ったsqlの%sの場所にuser_idを入れて実行
                # user_id,->最後のカンマはPythonで一つだけのタプルを作る書き方

                user = cur.fetchone()
                # さっき実行した実行結果から一件取り出してuserに入れる
                # fechall()->検索結果を全部取る
                # fetchone()->検索結果を一件だけ取る

            return user['name'] if user else None
                # 短く書いてあるif文
                # もしuserが見つかっていればuser['name']を関数の外に出して
                # 見つかってなければnoneを関数の外に出す
                # ここでUser.get_name_by_id()を書いてあるapp.pyにユーザー名を渡す
        
        except pymysql.Error as e:
                # tryの中でPyMySQLにエラーが起きたらexpectで処理する
                # pymysql.Error as e->PyMySQLで起きたDB関係のエラーをeと名付ける

            print(f'エラーが発生しています：{e}')
                # eで出たエラー内容をターミナルに表示
                # 開発者が原因を確認する用

            abort(500)
                # この処理をここで中止してHTTPステータスコード５００のエラーを返す
                # ５００->サーバーでエラーが起きたHTTPステータスコード

        finally:
            # 成功しても失敗しても最後に必ず実行する処理

            db_pool.release(conn)
                # コネクションプールから借りてきたコネクションconnを返却
                # connはこの関数の最初に定義
                # db_poolはこのファイルの最初のほうで定義


# Postsクラス
class Post:
    # 投稿関連まとめ

    @classmethod
    # この下に書いてあるget_allという関数はPostクラスに属しますという目印

    def get_all(cls):
        # get_all() -> 投稿を全部取得
        # cls->このクラス自身を表す（この場合はPostクラス）

        conn = db_pool.get_conn()
        # 5本のコネクションプールを用意してあるところからDB接続を１本借りる
        # db_pool->DB.pyで作ってmodels.pyに渡したコネクションプール
        # .get_conn()->コネクションプールの中からDB接続を１本借りる
        # conn = 借りたDB接続をconnという変数に入れる

        try:
            # tryはエラーが起こるかもしれない処理を試す場所
            # この中の処理を実行してみるもしエラーならexceptで対応
            # DBにSQLを送るがDB処理には接続に失敗、SQLが間違えてる、
            # テーブルがないDB側でエラーが出る等の可能性があるためtryで囲む

            with conn.cursor() as cur:
                # with->この中の処理が終わったら自動的に後片付けをするよという意味
                # SQLを送信するための窓口を開いてcurという名前にする
                # conn.cursor()->conn変数を使ってSQLを送るための窓口を開く

                sql = "SELECT * FROM posts WHERE  deleted_at IS NULL ORDER BY created_at DESC;"
                #実行したSQL文をsqlという変数に入れる
                # SELECT * FROM posts->postsテーブルの全てのデータの中から
                # WHERE deleted_at IS NULL->削除されていない投稿だけ取得する
                # ORDER BY created_at DESC->作成日時の新しい順で並べる

                cur.execute(sql)
                # sql変数に入っているSQL文をcur変数を使って実行して
                # .execute()->MySQL内に検索結果を用意

                posts = cur.fetchall()
                # さっきSELECTで受け取った結果を全部まとめてpostsという変数に入れる
                # .fetchall()->SQLの結果を全部まとめてPython側に送って

            return posts
        # posts変数に入っている投稿一覧をこのget_allを呼び出した側に返す
        # 今回呼び出しているのはapp.pyのposts_view()関数
        # この呼び出しによってDBからとった投稿をapp.pyで使えるようになる
        
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
        finally:
            db_pool.release(conn)

    @classmethod
    def create(cls, user_id, content):
        # POSTクラスに投稿を新しく作るcreate処理を定義
        # cls->postクラス自身
        # user_id->誰が投稿したか
        # content->投稿本文

        conn = db_pool.get_conn()
        # コネクションプールからDB接続を１本借りてconnに代入

        try:
            with conn.cursor() as cur:
                # さっき借りたDB接続（conn）を使ってカーゾルを作る

                sql = "INSERT INTO posts (user_id, content) VALUES (%s, %s);"
                # postテーブルに新しい投稿を一件追加
                # 追加するのはuser_idとcontentの二つ
                # VALUES (%s, %s)->追加するuser_idとcontentのための場所を確保
                # %Sを利用して場所だけ用意するのはSQLインジェクション対策
                # SQLインジェクション->ユーザーが入力欄に悪意のあるSQLっぽい文字を入れて、アプリがそのままSQLとして実行してしまう攻撃

                cur.execute(sql, (user_id, content))
                # さっき用意したSQLの実行

                conn.commit()
                # さっきのDB変更を正式に確定

        except pymysql.Error as e:
            # 処理中にエラーが出たらeという名前で下の対応をとる

            print(f'エラーが発生しています：{e}')
            # さっきeに入ったエラー内容をターミナルに表示

            abort(500)
            # サーバーエラー500

        finally:
            db_pool.release(conn)
            # 処理に成功しても失敗してもコネクションプールから借りてきたコネクション返却


    @classmethod
    def delete(cls, post_id):
        # delete という処理を定義する
        # cls      → Postクラス自身
        # post_id  → 削除したい投稿のID
        # このアプリではSQL文のUPDAT更新のSQL文を使って投稿の削除をしている

        conn = db_pool.get_conn()
        # コネクションプールからDB接続を借りてくる

        try:
            with conn.cursor() as cur:
                # 借りたコネクションを使ってカーソル作成

                sql = "UPDATE posts SET deleted_at = NOW() WHERE id = %s;"
                # postテーブルのデータの更新
                # SET deleted_at = NOW()->deleted_at に今の日時を入れる
                # WHERE id = %s->指定したIDの場所確保
                # 投稿一覧を取得するときにWHERE deleted_at IS NULLにしているため
                # delete_atの日付を更新すると投稿一覧を取得するときに表示されない
                # ソフトデリート->削除済みのマーク（delete_at）を目印にして投稿を表示しない

                cur.execute(sql, (post_id))
                # さっきのSQL文を実行

                conn.commit()
                # SQL文の変更を確定

        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # エラーが発生したらHTTPステータスコードの５００番
            # エラーが発生していますとターミナルに表示

        finally:
            db_pool.release(conn)
            # コネクションプールから借りているコネクション返却

    @classmethod
    def find_by_id(cls, post_id):
        # ポストクラスに投稿IDを使って投稿を１件探すfind_by_idという処理を定義
        # cls->Postクラス自身
        # post_id->探したい投稿のID

        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "SELECT * FROM posts WHERE id=%s AND deleted_at IS NULL;"
                # posts テーブルから、指定したIDの投稿を1件探す。ただし削除済みの投稿は除外する
                # WHERE id=%s->指定した投稿IDと一致するもの
                # AND deleted_at IS NULL->postテーブルのdeleted_atの欄が空のもの

                cur.execute(sql, (post_id,))
                # 上のSQL文の実行
                # ％Sのなかにはpost_idを入れる
                # (post_id,)->値が一つの場合、最後にカンマをつけるとタプルを作れる
                # タプル->リストに似た値ををひとまとめにして管理する仕組み
                # リストはあとから変更可能だがタプルはあとから変更不可

                post = cur.fetchone()
                # さっき実行したSELECTの検索結果から、1件だけ取り出して post に入れる

            return post
            # app.pyの呼び出している場所に送る
        
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # ターミナルにエラー表示HTTPステータスコード５００番サーバーエラー

        finally:
            db_pool.release(conn)

# Commentクラス
class Comment:
    # コメント関連まとめ
    @classmethod
    def create(cls, user_id, post_id, content):
        # Comment クラスに、新しいコメントを作る create という処理を定義する
        # Commentクラス自身
        # user_id->誰がコメントしたか
        # post-id->どの投稿へのコメントか
        # content->コメント本文

        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "INSERT INTO comments (user_id, post_id, content) VALUES (%s, %s, %s);"
                # comments テーブルに、新しいコメントを1件追加する

                cur.execute(sql, (user_id, post_id, content))
                # SQL文の実行

                conn.commit()
                # SQLの変更を確定

        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # エラーが発生したらターミナルに表示

        finally:
            db_pool.release(conn)
            # コネクションプールにDB接続の返却

    @classmethod
    def get_by_post_id(cls, post_id):
        # 今見ている投稿のIDを使って、その投稿についているコメント一覧を models.py から取ってくる

        conn = db_pool.get_conn()
        try:
            with conn.cursor() as cur:
                sql = "SELECT * FROM comments WHERE post_id=%s ORDER BY created_at DESC;"
                # comments テーブルから、指定した投稿IDに付いているコメントだけを、新しい順で全部取ってくる

                cur.execute(sql, (post_id,))
                # さっき用意したSELECT文を、実際の post_id を入れてMySQLに実行させる

                comments = cur.fetchall()
                    # 検索結果を全部取り出してcommentsに代入

            return comments
            # comments に入っているコメント一覧をapp.pyのcomments = Comment.get_by_post_id(post_id)に送る
        
        except pymysql.Error as e:
            print(f'エラーが発生しています：{e}')
            abort(500)
            # 処理中にエラーが発生したらターミナルにエラー表示
            # HTTPステータスコード５００番

        finally:
            db_pool.release(conn)
            # コネクションプールにDB接続返す
