# FlaskからMySQLに接続するための共通設定まとめファイル
# （DBの接続先決定。DBユーザー名、パスワード、DB名の設定。文字コードの設定
# コネクションプールを作る（DBに接続するときに使うデータベースに繋がる道をあらかじめ用意しておく仕組み）
# あらかじめコネクションプールを用意しておくことで、DBに接続するたびに接続を作る必要がなくなり、処理が速くなる）
# mosels.pyから呼び出して使う

import os
# pythonの標準OSモジュールを読み込む
# 環境変数を取得するためにつかう
# 環境変数->プログラムコードの外側に置いておく値
# 秘密情報はコードに直接書かず環境変数で管理するのが基本
# 環境変数は.envや.env.exampleに保存されています
# .envにはパスワードなどを環境変数として書いてあるので.gitignoreに入れてギットハブにプッシュしないように管理する
# .envと.env.exampleの使い分けは.envには自分のPCように自分が使っている実際の値が入った秘密情報を入れる
# .env.exampleにはどんな項目の秘密情報が必要か設定項目だけ入れるこっちはGitHubにプッシュしてOKでも.env.exampleに本物の秘密情報をかくのはNG
# 今回のサンプルアプリの.env.exampleには実際の値がかかれているが多分見本用のサンプルだから

import pymysql
# PythonからMySQLを操作するための PyMySQL という道具を読み込む

from pymysqlpool.pool import Pool
# pymysqlpoolというライブラリからPoolを読み込む

# pymysql->MySQLとの通信担当.MySQLとのやり取り、DBエラーの扱い、DictCursorの利用
# pymysqlpool.pool import Pool->MySQLとの接続を効率よく管理するための道具


class DB:
#    データベースの接続関連の処理まとめ（DBクラスを作る）

   @classmethod
#    この処理はDBクラスのクラスメソッドとして使うよという意味

   def init_db_pool(cls):
    #    init_db_poolという名前の関数を作る
    # 目的：DBのコネクションプールの初期化
    # cls->このクラス自身を表す（この場合はDBクラス）

       pool = Pool(
        #    コネクションプールを作る設定
          
           host=os.getenv('DB_HOST'),
        #    どのサーバーに接続するか # データベースホスト
      #   DB_HOSTが環境変数.envに定義されてる
        
           user=os.getenv('DB_USER'),
        #    DBに接続するユーザー名   # データベースユーザー
           
           password=os.getenv('DB_PASSWORD'),
        #    DBに接続するパスワード  # データベースパスワード
           
           database=os.getenv('DB_DATABASE'),
        #    接続するデータベース名
           
           max_size=5,
        #    コネクションプールをで使える最大のDB接続を5にする
          
           charset="utf8mb4",
        #    文字コードの設定日本語や絵文字を使うために大切
          
           cursorclass=pymysql.cursors.DictCursor,
        #    DBから取得した行を辞書型で受け取るようにするための設定 # カーソルクラス（辞書型でフェッチ）
# pymysql->Pymysqlというライブラリを使う
# cursors->Pymysqlの中に入っているカーソル関連の機能が入っている場所
# カーソル->PythonからMySQLにSQLを送るときに使う窓口
# DictCursor->取得結果を辞書形式で返すカーソル

           autocommit=True
        #    SQLによる変更を自動的に確定する設定
           
       )
       
       pool.init()
# コネクションプールの初期化（上で定義したpoolを実際に使えるように準備する）
       return pool
#    この関数の中で作ったコネクションプールを関数の外でも使えるようにする