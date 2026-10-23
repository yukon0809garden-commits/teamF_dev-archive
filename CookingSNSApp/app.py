# 共通設定
from flask import Flask,request,redirect,render_template,session,flash,abort,url_for
from flask_wtf.csrf import CSRFProtect
from datetime import timedelta
import hashlib
import uuid
import re  
import os
# from models import User,Post,Comment（モデル実装後に読み込みを有効にします）
    # 必要なライブラリをまとめる
EMAIL_PATTERN = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
# メールのパターンを確認する
SESSION_DAYS=30
# セッションを続ける日数３０日
app=Flask(__name__)
    # Flaskアプリを作成
app.secret_key=os.getenv('SECRET_KEY')
    # セッションで使う秘密鍵を設定
app.permanent_session_lifetime=timedelta(days=SESSION_DAYS)
# Flaskのセッションを３０日に設定
csrf=CSRFProtect(app)
    # このアプリにCSRF対策を有効にする

# ユーザー認証
    # 新規登録
        # GET /register：新規登録フォームを表示する
        # POST /api/register：フォームから受け取った情報でユーザーを登録する
    # ログイン
        # GET /login：ログインフォームを表示する
        # POST /api/login：入力された情報を確認し、ログイン状態にする
        # 専用画面なし
    # ログインユーザー取得
        # GET /api/me：現在ログインしているユーザーの情報を取得する
        # 専用画面なし
    # ログアウト
        # POST /api/logout：ログイン状態を解除する
        # 専用画面なし
# models.pyの# ユーザー関係
# 画面遷移図の作成

# [担当：タヌキ]
# ======================================================================================================

# 投稿一覧
    # GET /meals：料理の投稿一覧画面（タイムライン）を表示する
    # GET /api/meals：料理の投稿一覧データを取得する
# 投稿作成
    # GET /meals/new：料理の投稿フォームを表示する
    # POST /api/meals：フォームから受け取った料理の投稿データを保存する
# 投稿詳細
    # GET /meals/{id}：指定した料理の投稿詳細画面を表示する
    # GET /api/meals/{id}：指定した料理の投稿データを取得する
# 投稿削除
    # DELETE /api/meals/{id}：指定した料理の投稿データを削除する
    # 専用の画面は作らず、ボタンから実行する
# models.pyの# 投稿関係

# [担当：湯コン]
# =======================================================================================================


# コメント
    # URL・メソッド：チームで確認
    # コメントの取得・投稿方法：チームで確認
# （リアクション:採用未定）
# エラー処理
    # エラーが起きた場合の画面表示や応答を扱う
    # 対応するエラーの種類・表示内容はチームで確認
# models.pyの# コメント関係
# models.pyの# 共通DB接続
# DB.py
# データベース設計（テーブル設計とER図の作成）

# [担当：せった]

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    # このファイルを直接動かしたときに外からの接続もうけつける開発用サーバーを起動する