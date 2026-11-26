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
DISPLAY_HOURS = 24
# 投稿の表示時間（２４時間のみ）
EDIT_HOURS = 24
# ※20261126追記　編集・削除できる時間（２４時間）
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

    # ※追記　24時間以降の投稿は削除できない
    if not is_editable(post):
        return jsonify({'error': '投稿から24時間を過ぎたため削除できません'}), 403

    Post.delete(post_id)

    # 【変更】画面移動ではなく、削除完了メッセージをJSONで返却
    return jsonify({'message': '削除しました'}), 200


# 投稿詳細処理（24時間を過ぎた投稿は本人のみ閲覧可能）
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

    target_time = datetime.now() - timedelta(hours=DISPLAY_HOURS)
    if post['user_id'] != user_id and post['created_at'] < target_time:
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

    # --- 【変更】投稿から24時間以内の計算 ---
    now = datetime.now()                                # 現在日時を取得
    target_time = now - timedelta(hours=DISPLAY_HOURS)  # 基準を「現在時刻の24時間前」に設定

    # 【変更】get_all()ではなく、計算した24時間前以降の投稿だけを取得する get_since() を呼ぶ
    posts = Post.get_since(target_time)

    for post in posts:
        post['created_at'] = post['created_at'].strftime('%Y-%m-%d %H:%M')
        post['user_name'] = User.get_name_by_id(post['user_id'])

    # 【変更】HTML画面(render_template)ではなく、投稿リストをJSONで返却
    return jsonify(posts), 200
# タイムライン画面（料理の投稿一覧画面）の表示
#261125追記あり
@app.route('/meals', methods=['GET'])
def posts_view():
    user_id = session.get('user_id')
    if session.get('user_id') is None:
        return redirect(url_for('login_view'))
    return render_template('post/posts.html',posts=get_home_posts(user_id))

#※261125追記 ホーム画面に表示する投稿を取得するための関数
def get_home_posts(user_id):
    #表示対象の投稿の情報を取得
    target_time = datetime.now() - timedelta(hours=DISPLAY_HOURS)
    posts = Post.get_since(target_time)
    for post in posts:
        post['user_name'] = User.get_name_by_id(post['user_id'])
        post['time_text'] = post['created_at'].strftime('%m/%d %H:%M')
        #投稿へのリアクションを取得
        reactions = Reaction.get_by_posts_id(post['id'])
        #リアクションの種類を一覧にする
        post['received'] = [r['stamp_id'] for r in reactions]
        post['my_reaction'] = next(
            (r['stamp_id'] for r in reactions if r['user_id'] == user_id), None
        )
    return posts

@app.route('/api/me/meals', methods=['GET'])
def api_get_my_posts():
    user_id = session.get('user_id')
    if user_id is None:
        return jsonify({'error': 'ログインが必要です'}), 401

    posts = Post.get_by_user_id(user_id)
    user_name = User.get_name_by_id(user_id)

    for post in posts:
        post['created_at'] = post['created_at'].strftime('%Y-%m-%d %H:%M')
        post['user_name'] = user_name

    return jsonify(posts), 200

#マイページ
# ※追記
# 投稿を編集・削除できるかみる関数
def is_editable(post):
    """投稿から24時間以内ならTrue"""
    #現在時刻から投稿日時を引く
    return datetime.now() - post['created_at'] < timedelta(hours=EDIT_HOURS)

@app.route('/mypage', methods=['GET'])
def mypage_view():
     #ログインしているユーザーIDを確認し、投稿を取得
     user_id = session.get('user_id')
     if user_id is None:
         return redirect(url_for('login_view'))

     posts = Post.get_by_user_id(user_id)
     for post in posts:
         post['time_text'] = post['created_at'].strftime('%m/%d %H:%M')
         post['editable'] = is_editable(post)
         reactions = Reaction.get_by_posts_id(post['id'])
         post['received'] = [r['stamp_id'] for r in reactions]

     return render_template(
         'post/mypage.html',
         posts=posts,
         user_name=User.get_name_by_id(user_id),
    )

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


@app.route('/posts/<int:post_id>/edit', methods=['GET', 'POST'])
def edit_post(post_id):
    user_id = session.get('user_id')
    if user_id is None:
        return redirect(url_for('login_view'))
    #編集対象の投稿の取得
    post = Post.find_by_id(post_id)
    #指定した投稿が存在しないor投稿者とログイン者が違うときエラーを返す
    if post is None or post['user_id'] != user_id:
        abort(404)

    #※追記
    if not is_editable(post):
        flash('投稿から24時間を過ぎたため編集できません', 'error')
        return redirect(url_for('mypage_view')) 

    #保存処理、フォームから入力内容を受け取る
    if request.method == 'POST':
        title = request.form.get('meal_name', '').strip()
        content = request.form.get('content', '').strip()
        if not title:
            flash('料理名が入力されていません', 'error')
            return redirect(url_for('edit_post', post_id=post_id))

        picture = None
        image_file = request.files.get('picture')
        if image_file is not None and image_file.filename:
            extension = Path(image_file.filename).suffix.lower()
            if extension not in {'.jpg', '.jpeg', '.png', '.gif'}:
                flash('画像ファイルの形式が正しくありません', 'error')
                return redirect(url_for('edit_post', post_id=post_id))
            filename = f'{uuid.uuid4()}{extension}'
            upload_dir = Path(app.static_folder) / 'uploads'
            upload_dir.mkdir(parents=True, exist_ok=True)
            image_file.save(upload_dir / filename)
            picture = f'uploads/{filename}'

        Post.update(post_id, title, content, picture)
        flash('保存しました', 'success')
        return redirect(url_for('posts_view'))
    
    return render_template('post/post_edit.html', post=post)

# [担当：湯コン]
# =======================================================================================================


# リアクション追加処理（担当：湯コン）
@app.route('/api/meals/<int:posts_id>/reactions', methods=['POST'])  # 【変更①】URLをコメント用からリアクション追加API用に変更
def create_reaction(posts_id):
    user_id = session.get('user_id')                                  # 【変更②】セッションからログイン中のユーザーIDを取得
    if user_id is None:
        return jsonify({'error': 'ログインが必要です'}), 401          # 【変更③】未ログイン時は画面移動(redirect)せず、APIとして401エラーをJSONで返す

    data = request.get_json(silent=True) or {}                        # 【変更④】送られてきたJSONデータを取り出す（空や形式違いでもエラーにせず{}にする）
    stamp_id = data.get('stamp_id')                                   # 【変更⑤】JSONの中から押されたスタンプのIDを取り出す
    if isinstance(stamp_id, bool) or not isinstance(stamp_id, int) or stamp_id <= 0:
        return jsonify({'error': 'stamp_idが不正です'}), 400          # 【変更⑥】stamp_idが1以上の整数（真偽値boolは除く）でなければ、400(入力エラー)をJSONで返す
    post = Post.find_by_id(posts_id)                               # 【変更⑨】投稿を取得する（存在しない・削除済みならNone）
    if post is None:
        return jsonify({'error': '投稿が見つかりません'}), 404        # 【変更⑩】投稿が存在しない・削除済みなら404をJSONで返す

    Reaction.create(user_id, posts_id, stamp_id)                      # 【変更⑦】未定義だったstamp_idを渡し、models.pyのReaction.createでDBへ保存する

    return jsonify({'message': 'リアクションしました'}), 201          # 【変更⑧】flash・redirectをやめ、作成成功(201)をJSONで返す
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