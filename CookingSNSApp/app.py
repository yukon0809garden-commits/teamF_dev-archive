# 共通設定
from flask import Flask,request,jsonify,redirect,render_template,session,flash,abort,url_for
from flask_wtf.csrf import CSRFProtect
from datetime import timedelta,datetime
from pathlib import Path
import hashlib
import uuid
import re  
import os
from models import User,Post,Reaction
    # 必要なライブラリをまとめる
EMAIL_PATTERN = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
# メールのパターンを確認する
SESSION_DAYS=30
# セッションを続ける日数３０日
RESET_HOUR = 3  
# リセット時刻（チームで確定後に変更）
app=Flask(__name__)
    # Flaskアプリを作成
app.secret_key=os.getenv('SECRET_KEY')
    # セッションで使う秘密鍵を設定
app.permanent_session_lifetime=timedelta(days=SESSION_DAYS)
# Flaskのセッションを３０日に設定
csrf=CSRFProtect(app)
    # このアプリにCSRF対策を有効にする
# ルートページのリダイレクト処理
@app.route('/',methods=['GET'])
# アプリの一番最初のURLにアクセスされたときの処理
def index():
    user_id = session.get('user_id')
    # ログインしている人のユーザーIDを確認
    if user_id is None:
    # ユーザーIDがなかったら
        return redirect(url_for('login_view'))
        # ログインページに移動
    return redirect(url_for('posts_view'))
    # user_idがあれば投稿一覧ページに移動
# ユーザー認証
    # 新規登録
        # GET /register：新規登録フォームを表示する
        # POST /api/register：フォームから受け取った情報でユーザーを登録する
@app.route('/register',methods=['GET'])
# /registerにGETリクエストが来たらこの下の関数で処理
def register_view():
    if session.get('user_id') is not None:
        return redirect(url_for('posts_view'))
        # すでにログイン済みなら投稿一覧に移動
    return render_template('auth/signup.html')
        # ログインしていない人は新規登録のsignup.htmlを表示
@app.route('/register',methods=['POST'])
# 新規登録画面から登録
def register_process():
    name=request.form.get('name','').strip()
    # 入力された名前を取得
    email=request.form.get('email','').strip()
    # 入力されたメールアドレスを取得
    password=request.form.get('password','')
    # 入力されたパスワードを取得
    password_confirmation=request.form.get('password_confirmation','')
    # 入力された確認用パスワード取得

    if not name or not email or not password or not password_confirmation:
    # 入力欄に空がないか確認
        flash("空のフォームがあります",'error')
        # エラーメッセージとカテゴリーを一時保存
        return redirect(url_for('register_view'))
        # 登録画面に移動

    if password!=password_confirmation:
        # もしパスワードと確認用パスワードが違っていたら
        flash ('二つのパスワードの値が違います','error')
        # パスワードと確認用パスワードが一致しないエラーとカテゴリを一時保存
        return redirect(url_for('register_view'))
        # 登録ページに移動

    if re.match(EMAIL_PATTERN,email) is None:
        # 入力されたネールアドレスの形式チェック
        flash('正しいメール形式ではありません','error')
        return redirect(url_for('register_view'))
        # 登録ページに移動

    # 既存ユーザーのチェック
    registered_user=User.find_by_email(email)
    # データベースに同じメールが登録されているかチェック
    if registered_user is not None:
    # 登録しているユーザーが見つかれば
        flash('既に登録されているユーザーです','error')
        # メールの重複エラーとカテゴリを一時保存
        return redirect(url_for('register_view'))
        # 登録ページに移動
    hashed_password=hashlib.sha256(password.encode('utf-8')).hexdigest()
    # 入力されたパスワードをハッシュ化する
    user_id=User.create(name,email,hashed_password)
    # modeles.pyで定義されているユーザークラスを呼び出す
    session['user_id']=user_id
    # 新しく作ったユーザーのIDをsessionに保存
    return redirect(url_for('posts_view'))
    # 投稿一覧ページに移動

    # ログイン
        # GET /login：ログインフォームを表示する
        # POST /api/login：入力された情報を確認し、ログイン状態にする
        # 専用画面なし
@app.route('/login',methods=['GET'])
def login_view():
    if session.get('user_id') is not None:
        return redirect(url_for('posts_view'))
        # ログイン済みなら投稿一覧に移動
    return render_template('auth/login.html')
    # 未ログインの人にlogin.htmlを表示

@app.route('/login',methods=['POST'])
# /loginにPOSTリクエストが来たら
def login_process():
    email= request.form.get('email','').strip()
    # ログインフォームに入力されたメールを受け取る
    password= request.form.get('password','')
    # ログインフォームに入力されたパスワードを受け取る
    if email =='' or password == '':
        flash ('メールアドレスかパスワードが入力されていません','error')
        # エラーメッセージとカテゴリを一時保存
    else:
        # メールとパスワードが入力されていたら
        user=User.find_by_email(email)
        # 入力されたメールをデータベースから探す
        if user is None:
            # DBにメールアドレスがなかったら
            flash('メールアドレスかパスワードが違います','error')
        else:
            # メールールアドレスがデータベースから見つからば
            hashPassword=hashlib.sha256(password.encode('utf-8')).hexdigest()
            # 入力されたパスワードをハッシュ化
            if hashPassword != user["password"]:
                flash('メールアドレスかパスワードが違います','error')
                # エラーメッセージとカテゴリを一時保存
            else:
                # 入力したパスワードをハッシュ化した値がデータベースと一致したら
                session['user_id']=user["id"]
                return redirect(url_for('posts_view'))
                # ログイン成功
                # 投稿一覧画面に移動
    return redirect(url_for('login_view'))
    # ログインに失敗したらログインページに移動

    # ログアウト
        # POST /api/logout：ログイン状態を解除する
        # 専用画面なし
@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    # /api/logoutにポストメソッドが送られてきたらsession内の情報をすべて消す
    return redirect(url_for('login_view'))
    # ログアウト処理が終わったらログイン画面に移動
    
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


# 投稿削除処理
@app.route('/api/meals/<int:post_id>', methods=['DELETE']) # 【変更】API用のURLに変更し、DELETEメソッドを使用
def api_delete_post(post_id):                              # 【変更】手本(delete_post)との関数名重複を防ぐため変更

    user_id = session.get('user_id')
    if user_id is None:
        # 【変更】画面移動(redirect)ではなく、未ログインのため401エラーとJSONを返す
        return jsonify({'error': 'ログインが必要です'}), 401

    post = Post.find_by_id(post_id)
    if post is None:
        # 【変更】HTMLエラー(abort)ではなく、404エラーとJSONを返す（論理削除済みも含む）
        return jsonify({'error': '投稿が見つかりません'}), 404

    if post['user_id'] != user_id:
        # 【変更】他人の投稿なので403エラー（権限なし）とJSONを返す
        return jsonify({'error': 'この投稿を削除する権限がありません'}), 403

    Post.delete(post_id)

    # 【変更】画面移動ではなく、削除完了メッセージをJSONで返却
    return jsonify({'message': '削除しました'}), 200


# 投稿詳細処理（閲覧用のため403チェックは不要）
@app.route('/api/meals/<int:post_id>', methods=['GET']) # 【変更】API用のURLに変更（GETメソッド）
def api_get_post(post_id):                              # 【変更】手本(post_detail_view)との関数名重複を防ぐため変更

    user_id = session.get('user_id')
    if user_id is None:
        # 【変更】画面移動(redirect)ではなく、未ログインのため401エラーとJSONを返す
        return jsonify({'error': 'ログインが必要です'}), 401

    post = Post.find_by_id(post_id)
    if post is None:
        # 【変更】HTMLエラー(abort)ではなく、404エラーとJSONを返す
        return jsonify({'error': '投稿が見つかりません'}), 404

    post['created_at'] = post['created_at'].strftime('%Y-%m-%d %H:%M')
    post['user_name'] = User.get_name_by_id(post['user_id'])
    # ※【変更】コメント取得(Comment)は別APIで行うため除外

    # 【変更】HTML画面(render_template)ではなく、投稿データをJSONで返却
    return jsonify(post), 200


# 投稿一覧処理
@app.route('/api/meals', methods=['GET'])                # 【変更】API用のURLに変更（GETメソッド）
def api_get_posts():                                     # 【変更】手本(posts_view)との関数名重複を防ぐため変更

    user_id = session.get('user_id')
    if user_id is None:
        # 【変更】画面移動(redirect)ではなく、未ログインのため401エラーとJSONを返す
        return jsonify({'error': 'ログインが必要です'}), 401

    # --- 【新規追加】朝3時の区切り計算 ---
    now = datetime.now()                                # 現在日時を取得
    target_time = now.replace(hour=RESET_HOUR, minute=0, second=0, microsecond=0) # 今日の「朝3時00分」を作成
    if now < target_time:                               # 深夜（0時〜2時59分）なら
        target_time = target_time - timedelta(days=1)   # 基準を「昨日の朝3時」に1日戻す

    # 【変更】get_all()ではなく、計算した朝3時以降の投稿だけを取得する get_since() を呼ぶ
    posts = Post.get_since(target_time)

    for post in posts:
        post['created_at'] = post['created_at'].strftime('%Y-%m-%d %H:%M')
        post['user_name'] = User.get_name_by_id(post['user_id'])

    # 【変更】HTML画面(render_template)ではなく、投稿リストをJSONで返却
    return jsonify(posts), 200
# タイムライン画面（料理の投稿一覧画面）の表示
@app.route('/meals', methods=['GET'])
def posts_view():
    if session.get('user_id') is None:
        return redirect(url_for('login_view'))
    return render_template('post/posts.html')

# 新規投稿[担当：タヌキ]
@app.route('/meals/new', methods=['GET'])
def new_post_view():
    if session.get('user_id') is None:
        return redirect(url_for('login_view'))
    return render_template('post/new_post.html')
    

@app.route('/api/meals', methods=['POST'])
def create_post():
    user_id = session.get('user_id')
    if user_id is None:
        return redirect(url_for('login_view'))
    title = request.form.get('title', '').strip()
    content = request.form.get('comment', '').strip()
    image_file = request.files.get('image')
    if not title:
        flash('料理名が入力されていません', 'error')
        return redirect(url_for('new_post_view'))
    picture = None
    if image_file is not None and image_file.filename:
        extension = Path(image_file.filename).suffix.lower()
        if extension not in {'.jpg', '.jpeg', '.png', '.gif'}:
            flash('画像ファイルの形式が正しくありません', 'error')
            return redirect(url_for('new_post_view'))

        filename = f'{uuid.uuid4()}{extension}'
        upload_dir = Path(app.static_folder) / 'uploads'
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = upload_dir / filename

        try:
            image_file.save(file_path)
            picture = f'uploads/{filename}'
            Post.create(user_id, title, content, picture=picture)
        except Exception:
            file_path.unlink(missing_ok=True)
            raise
    else:
        Post.create(user_id, title, content, picture=None)
    flash('投稿しました', 'success')
    return redirect(url_for('posts_view'))



# [担当：湯コン]
# =======================================================================================================


# コメント
    # URL・メソッド：チームで確認
    # コメントの取得・投稿方法：チームで確認
# （リアクション:採用未定）
@app.route('/api/meals/<int:posts_id>/comments', methods=['POST'])
def create_reaction(posts_id):
    user_id = session.get('user_id')
    if user_id is None:
        return redirect(url_for('login_view'))
    content = request.form.get('content', '').strip()
    if content == '':
        flash('リアクションが選択されていません', 'error')
        return redirect(url_for('post_detail_view', posts_id=posts_id))
    Reaction.create(user_id, posts_id, stamp_id)

    flash('リアクションしました', 'success')
    return redirect(url_for('post_detail_view', posts_id=posts_id))

# エラー処理
    # エラーが起きた場合の画面表示や応答を扱う
    # 対応するエラーの種類・表示内容はチームで確認
@app.errorhandler(400)
def bad_request(error):
    return render_template('error/400.html'), 400

@app.errorhandler(404)
def page_not_found(error):
    return render_template('error/404.html'), 404

@app.errorhandler(500)
def internal_server_error(error):
    return render_template('error/500.html'), 500
# models.pyの# コメント関係
# models.pyの# 共通DB接続
# DB.py
# データベース設計（テーブル設計とER図の作成）

# [担当：せった]

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    # このファイルを直接動かしたときに外からの接続もうけつける開発用サーバーを起動する