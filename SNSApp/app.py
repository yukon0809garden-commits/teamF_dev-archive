
# Flaskアプリの受付担当のファイル
# ブラウザからの処理を受けてどのように処理するのかを決める


from flask import Flask, request, redirect, render_template, session, flash, abort, url_for
# FlaskというライブラリからこのSNSアプリで使う道具をまとめて読み込む
# Flask->このアプリ本体を作るための（土台）クラス　　       request->ブラウザからFlaskに送られてきたリクエストの中身を見るための道具
# redirect->別のURLへ移動してください                       render_template->HTMLテンプレートを使ってブラウザに返す画面を作るための道具
# sesion->ユーザーごとのログイン情報等を一時的に覚えておく仕組み           flash->次に表示する画面、一時的なメッセージを渡すための道具
# about->この処理を途中で止めて、指定したHTTPエラーを返すための道具
# url_for->関数名からその関数に対応するURLをFlaskに作ってもらうための道具

from flask_wtf.csrf import CSRFProtect
# Flask-WTFというライブラリの中から、CSRF対策をするための CSRFProtect を読み込む

from datetime import timedelta
# Python標準の datetime という機能から、時間の長さを表す timedelta を読み込む

import hashlib
# Python標準の hashlib という、ハッシュ化をするための機能を読み込む

import uuid
# Python標準の uuid という、ほぼ重複しないIDを作るための機能を読み込む

import re
# Python標準の re という、文字列の形をチェックするための機能を読み込む

import os
# Python標準の os モジュールを読み込む
# 今回のアプリでは主に、環境変数を読み取るために使っています

from models import User , Post, Fomment
# models.pyで定義しているUserクラス、Postクラス、Commentクラスをapp.pyに読み込む


# 定数定義
EMAIL_PATTERN = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
# メールアドレスとして正しい形か確認するためのルールを、EMAIL_PATTERN という名前で保存している

SESSION_DAYS = 30
# ログイン状態を何日間維持するか、その日数を SESSION_DAYS という名前で決めている

app = Flask(__name__)
# Flaskアプリ本体を作って、app という変数に入れる
# __name__->今このPythonファイルがどのモジュールとして動いているかをFlaskに伝える
# （このファイルを中心にFlaskアプリを作る）
# この下の@app.rout...に使う

app.secret_key = os.getenv('SECRET_KEY', uuid.uuid4().hex)
# Flaskが session などを安全に扱うための秘密鍵を設定する
# app.secret_key->Flaskのsessionはユーザーのブラウザに保存される情報を安全に扱うためこの秘密鍵を使って署名する
# os.getenv('SECRET_KEY', ...)->環境変数 SECRET_KEY があれば、その値を使う
# SECRET_KEY が設定されていなければuuid.uuid4().hexでランダムな数字を作ってそれを秘密鍵に使う


app.permanent_session_lifetime = timedelta(days=SESSION_DAYS)
# Flaskのセッションを、どれくらいの期間有効にするか設定する
# 期間は上のSESSION_DAYS = 30で30日設定

csrf = CSRFProtect(app)
# このアプリ全体にCSRF対策を有効にする
# CSRF->別のサイトから本人の意図しない投稿、削除を勝手に実行させる攻撃

# ルートページのリダイレクト処理
@app.route('/', methods=['GET'])
# アプリの一番最初のURL / にアクセスされたとき、ログイン状態によって行き先を分ける

def index():
    user_id = session.get('user_id')
    # sessionからuser_idを取り出してuser_idに代入

    if user_id is None:
        # user_idがなかったら

        return redirect(url_for('login_view'))
        # ログインページに移動
    
    return redirect(url_for('posts_view'))
    # user_idがあれば投稿一覧ページに移動


# サインアップページの表示
@app.route('/signup', methods=['GET'])
# /signup に GET リクエストが来たら、この下の関数で処理する

def signup_view():
    if session.get('user_id') is not None:
        return redirect(url_for('posts_view'))
# ログインしているなら投稿一覧に移動
    
    return render_template('auth/signup.html')
    #未ログインの人に、新規登録画面 signup.html を表示する
    # render_template->HTMLテンプレートを使って画面を作るFlaskの関数
    # auth/signup.html->HTMLファイルの場所


# サインアップ処理
@app.route('/signup', methods=['POST'])
# /signup に POST リクエストが来たら、この下の関数で処理する

def signup_process():
# signup_process という名前の新規登録処理を作る

    name = request.form.get('name', '').strip()
    # 新規登録フォームから送られてきた名前を受け取って、前後の余分な空白を消して、name という変数に入れる
    # 'name', ''->name という名前のデータを取り出す。もし無ければ空文字 '' にする
    # auth/signup.htmlに書いてあるname="name"とつながっている
    # request.form->POSTで送られてきたフォームのデータ

    email = request.form.get('email', '').strip()
    # 新規登録フォームから送られてきたメール

    password = request.form.get('password', '')
    # 新規登録フォームから送られてきたパスワード

    password_confirmation = request.form.get('password_confirmation', '')
    # 新規登録フォームから送られてきた確認用パスワード

    # 空チェック
    if not name or not email or not password or not password_confirmation:
        # もし名前、メール、パスワード、確認用パスワードのどれか一つでも空なら

        flash("空のフォームがあります" , 'error')
        #入力欄のどれかが空だったので、
        # “空のフォームがあります” というエラーメッセージとエラーカテゴリを一時的に保存する

        return redirect(url_for('signup_view'))
        # 登録画面に移動
    

    # パスワード一致チェック
    if password != password_confirmation:
        # もしパスワードと確認用パスワードが違っていたら

        flash('二つのパスワードの値が違っています','error')
        # パスワードと確認用が一致しなかったので、
        # そのことをエラーメッセージとして一時保存する

        return redirect(url_for('signup_view'))
        # 登録ページに移動

    # メール形式チェック
    if re.match(EMAIL_PATTERN, email) is None:
        # もし入力されたメールアドレスが、決めてあるメール形式のルールに合っていなかったら
        # re.match->文字列があるパターンとあっているか確認
        # EMAIL_PATTERN->メールアドレスの形を表すルールが入っています

        flash('正しいメールアドレスの形式ではありません','error')
        #入力されたメールアドレスの形が正しくなかったので、
        # そのことをエラーメッセージとして一時保存する 
        # signup.html 側でこのメッセージを取り出して画面表示

        return redirect(url_for('signup_view'))
        # 登録ページに移動

    # 既存ユーザーチェック
    registered_user = User.find_by_email(email)
    # models.pyのUserクラスの中にある.find_by_email(email)を呼び出し
    # このメールアドレスと一致するユーザーがいるか確認

    if registered_user is not None:
        # 登録してあるメールがあれば


        flash('既に登録されているメールアドレスです','error')
        # 同じメールアドレスのユーザーがすでに登録されていたので、
        # そのことをエラーメッセージとして一時保存する
        # signup.html 側でこのフラッシュメッセージを取り出して、画面に表示します

        return redirect(url_for('signup_view'))
        # 登録ページに移動

    hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()
# 「入力されたパスワードを、そのまま保存せず、
# ハッシュ化した文字列に変えて hashed_password に入れる
# password.encode('utf-8')->パスワード文字列をコンピュータが処理できるバイト列に変更
# hashlib.sha256(...)->その値をSHA-256という方法でハッシュ化
# .hexdigest()->ハッシュ結果を16進数の文字列に変更

    user_id = User.create(name, email, hashed_password)
    # models.py の User クラスにある create() を呼んで、
    # 新しいユーザーの名前、メール、ハッシュ化したパスワードをDBに登録し、
    # その登録されたユーザーIDを user_id に入れる

    session['user_id'] = user_id
    # 新しく作ったユーザーのIDを、Flaskの session に保存する


    return redirect(url_for('posts_view'))
    # 新規登録とログイン状態の設定が終わったので、投稿一覧ページへ移動する

# ログインページの表示
@app.route('/login', methods=['GET'])
# /login にGETリクエストが来たら、この下の関数で処理する

def login_view():
    if session.get('user_id') is not None:
        # ログインしていたら

        return redirect(url_for('posts_view'))
    # 投稿一覧ページに移動

    return render_template('auth/login.html')
    # 未ログインの人に、ログイン画面 login.html を表示する
    # 上のreturnでログインしている人の処理が終わっているので
    # 残りのログインしていないの人の処理を書いている（else省略）


# ログイン処理
@app.route('/login', methods=['POST'])
# /login に POST リクエストが来たら、この下の関数で処理する

def login_process():
# login_process という名前のログイン処理を作る

    email = request.form.get('email')
    # ログインフォームから送られてきたメールアドレスを受け取って、email という変数に入れる
    # request.form->POSTで送られてきたフォームデータ

    password = request.form.get('password')
    # ログインフォームから受け取ったパスワードを変数に代入

    if email =='' or password == '':
        flash('メールアドレスorパスワードが空です','error')
        # もしメールかパスワードのどちらかが空なら
        # メールアドレスかパスワードのどちらかが空だったので、そのことカテゴリとをエラーメッセージとして一時保存する

    else:
        # メールもパスワードの埋まっていたら

        user = User.find_by_email(email)
        # 入力されたメールアドレスのユーザーをDBから探して、その結果を user に入れる
        # User->models.py にあるユーザー用のクラス
        # find_by_email(email)->その中にある関数

        if user is None:
            # DBにメールアドレスがなかったら

            flash('メールアドレスorパスワードが違います','error')
            # メールアドレスか空だったので、
            # そのことカテゴリとをエラーメッセージとして一時保存する

        else:
                # このメールアドレスに一致するユーザーが見つかれば

            hashPassword = hashlib.sha256(password.encode('utf-8')).hexdigest()
            # ログインフォームで入力されたパスワードを、
            # 登録時と同じ方法でハッシュ化して hashPassword に入れる
            # password.encode('utf-8')->パスワード文字列をバイト列に変更
            # hashlib.sha256(...)->SHA-256という方法でハッシュ化
            # .hexdigest()->ハッシュ結果を16進数の文字列に変更

            if hashPassword != user["password"]:
                # 今入力されたパスワードをハッシュ化した値とDBに保存されているハッシュ化済みパスワードが一致しなかったら
    
                flash('メールアドレスorパスワードが違います','error')
                # エラーとメッセージを一時保存

            else:
                # 入力したパスワードをハッシュ化した値と、DBに保存されているパスワードが一致した場合

                session['user_id'] = user["id"]
                # ログインしたしたユーザーIDをsessionに代入

                return redirect(url_for('posts_view'))
                # ログイン成功
                # 投稿一覧に移動

    return redirect(url_for('login_view'))
    # ログインに失敗したらログインページに戻る
    # login_process()の途中でflashを利用してデータを一時保存しているがログイン失敗して画面を移動しない場合がある
    # ログイン失敗た場合は最終的にログイン画面へ戻るを最後にまとめて書く


# ログアウト
@app.route('/logout')
# /logout にアクセスされたら、この下の関数で処理する

def logout():
# logout という名前のログアウト処理を作る

    session.clear()
    # session の中に入っている情報を全部消す
    # ここでsessionの中身を消すのでその後session.get('user_id')をやってもdef posts_view():の処理はされない

    return redirect(url_for('login_view'))
    # ログアウト処理が終わったのでログイン画面に移動


# 投稿一覧ページの表示
@app.route('/posts', methods=['GET'])
# /postにリクエストが来たら下の関数の実行
# /posts->このサービスのURLの中にあるどの場所にアクセスがあったらこの関数を実行するかをFlaskに教えている
# methods=['GET']->この場所（/post)にユーザーが来たらGET(情報を見せてってお願いする)

def posts_view():
    # post_viewという名前の作業手順書の作成
    # 実際の処理本体

    user_id = session.get('user_id')
    # 今ログインしているユーザーのIDをsessionから取り出してuser_idという変数に入れる
    # sessionとはFlaskが持っているユーザーごとの一時的な情報置き場

    if user_id is None:
        # sessionの中にユーザーIDがなかったら（ログインしていないとsessionはnoneを返す)
        # ログインしていないときの処理

        return redirect(url_for('login_view'))
    # return->この関数の命令を終わって後ろの命令を関数の外に出す
    # ログインしていないならログイン画面に移動するレスポンスを返すそこでこの関数の命令を終わる
    # redirect->このURLに移動して　　
    # login_view->ログインページの表示の関数名
    # url_for('login_view')->loginviewという関数に対応するURLをFlaskに調べてもらう
    # login_view関数はこのページの上の方にある

    else:
        # ifの命令が当てはまらなかったら（ログインしている場合）

        posts = Post.get_all()
        # 投稿を扱うクラス（Postはmodels.pyに定義されている）を変数postsに代入
        # get_all()全部取得

        for post in posts:
            # posts（取得した投稿一覧）の中に入っている投稿を一件づつ（post->一つ一つの投稿）順番に取り出す

            post['created_at'] = post['created_at'].strftime('%Y-%m-%d %H:%M')
            # post['created_at']->投稿の中に入っている作成日時
            # .strftime('%Y-%m-%d %H:%M')->画面表示用に見やすく整える
            # strftime->日時を文字列に変換するメソット

            post['user_name'] = User.get_name_by_id(post['user_id'])
            # post['user_id']->この投稿をかいた人のID
            # User.get_name_by_id->このIDのユーザーのなまえを教えてとUserクラスに頼む
            # Userクラスのは.get_name_by_idはmodels.pyで定義

        return render_template('post/posts.html', posts=posts, user_id=user_id)
        # postファイルの中のpost.htmlにpostsとuser_idを渡して画面をつくって返す
        # render_template->ＨＴＭＬテンプレートを使って画面を作成
        # post/posts.html->表示に使うＨＴＭＬファイル
        # Ｐｙｔｈｏｎのposts（右側）はＨＴＭＬでposts（左側）という名前で使えるように渡す
        # user_id=user_id->pythonのuser_id（右側）をＨＴＭＬでuser_id(左側)として使う



# 投稿処理
@app.route('/posts', methods=['POST'])
# /postにPOSTリクエストが来たら下の処理実行
# 投稿作成
def create_post():
# create_postという関数を定義

    user_id = session.get('user_id')
    # Flaskのsessionから今ログインしているユーザーIDを取り出してuser_idに代入

    if user_id is None:
        # ログインしていない人なら

        return redirect(url_for('login_view'))
    # ログイン画面に移動
    
    content = request.form.get('content', '').strip()
    # この投稿フォームから送られてきた本文を受け取って前後の余分な空白を消したものをcontentに代入
    # request.form->POSTで送られてきたフォームデータ
    # get('content', '')->contentという名前のデータを取り出す。ない場合は''空文字
    # posts.htmlに書いてあるname="content"とつながる
    # .strip()->文字列の前後にある余分な空白を取り除く


    if content == '':
        # もしcontentが空なら

        flash('投稿内容が空です','error')
        # 投稿内容が空なので投稿内容が空ですというエラーメッセージを一時的に保存
        # 'error'がカテゴリ
        # flashで保存した内容はposts.htmlのget_flashed_messages(with_categories=true)に取り出される

        return redirect(url_for('posts_view'))
        # 投稿内容が空なので投稿一覧ページに移動
        # post_viewはこのページの投稿一覧ページの関数
    
    Post.create(user_id, content)
    # modeles.pyの中にあるPostクラスのcreate()を呼び出して新しい投稿をDBに保存
    # user_id->どのユーザーIDの人なのか
    # content->投稿本文

    flash('投稿が完了しました','success')
    # 投稿が成功したのでsuccessカテゴリーとして投稿が完了しましたと一時保存
    # このメッセージはpost.htmlのget_flashed_messages(with_categories=true)で取り出される

    return redirect(url_for('posts_view'))
    # 投稿作成が終わったので投稿一覧ページに移動

# 投稿削除処理
@app.route('/posts/<int:post_id>/delete', methods=['POST'])
# /posts/<int:post_id>/deleteにPOSTリクエストが来たらこの下の関数で処理

def delete_post(post_id):
# delete_postという処理を作る
# post_idは上の/posts/<int:post_id>/deleteの中に書いてあるpost_id

    user_id = session.get('user_id')
    # ログインしているユーザーのユーザーIDをセッションから取り出す

    if user_id is None:
        return redirect(url_for('login_view'))
    # ユーザーがログインしていなかったらログイン画面に移動

    post = Post.find_by_id(post_id)
    # 削除しようとしているpost_idからその投稿データを一件取得
    # Postクラスのfind_by_idはmodeles.pyにある

    if post is None:
        abort(404)
        # Post.find_by_id(post_id)で削除したい投稿が見つからなければ
        # HTTPステータスコード４０４エラー


    if post['user_id'] != user_id:
        # もし投稿をかいた人と今ログインしている人のIDが違っていたら

        flash('この投稿を削除することはできません', 'error')
        return redirect(url_for('posts_view'))
        # カテゴリーerrorでこの投稿を削除することはできませんというメッセージを一時保存
        # 削除処理を中止して投稿一覧に移動
    

    Post.delete(post_id)
    # models.py の Post クラスにある delete() を呼んで、この投稿IDの投稿を削除状態にして

    flash('投稿が削除されました','success')
    return redirect(url_for('posts_view'))
    # 削除処理が終了したので投稿が削除されましたというメッセージとsuccessカテゴリを一時保存
    # 投稿一覧ページに移動


# 投稿詳細ページの表示
@app.route('/posts/<int:post_id>', methods=['GET'])
def post_detail_view(post_id):
# 投稿詳細を表示する post_detail_view という処理を作る

    user_id = session.get('user_id')
# 今ログインしているユーザーのIDを、Flaskの session から取り出して user_id に入れる

    if user_id is None:
        return redirect(url_for('login_view'))
# ユーザーがログインしていなければログイン画面に移動
    
    post = Post.find_by_id(post_id)
    # 今ログインしているユーザーのIDを、Flaskの session から取り出して user_id に入れる

    if post is None:
        abort(404)
    # もし Post.find_by_id(post_id) で投稿が見つからなかったら404エラー

    post['created_at'] = post['created_at'].strftime('%Y-%m-%d %H:%M')
# 投稿の作成日時を、画面で見やすい形に変える
# .strftime('%Y-%m-%d %H:%M')->どんな形の日時にするか

    post['user_name'] = User.get_name_by_id(post['user_id'])
    # このuser_idのユーザーの名前を取得して post['user_name']に追加

    comments = Comment.get_by_post_id(post_id)
    # 今見ている投稿の post_id を使って、その投稿についているコメント一覧を取得して、comments に入れる

    for comment in comments:
        # commentsの中にあるcommentを一つづつ順番に取り出す

        comment['created_at'] = comment['created_at'].strftime('%Y-%m-%d %H:%M')
        # コメントの作成日時を、画面で見やすい形に変える

        comment['user_name'] = User.get_name_by_id(comment['user_id'])
        # このコメントを書いたユーザーの名前を取得して、comment['user_name'] に追加する

    return render_template('post/post_detail.html', post=post, comments = comments, user_id=user_id)
    # post_detail.html を使って、投稿1件のデータ・コメント一覧・ログイン中ユーザーIDを渡して、投稿詳細画面を作る
    # post,comment,user_id(左)->HTML側の名前
    #　（右）->Python側の名前


# コメント処理
@app.route('/posts/<int:post_id>/comments', methods=['POST'])
# /posts/数字/comments に POST リクエストが来たら、この下の関数で処理する

def create_comment(post_id):
    user_id = session.get('user_id')
    # 今ログインしているユーザーのIDを、session から取り出して user_id に入れる

    if user_id is None:
        return redirect(url_for('login_view'))
    # ログインしてなけれログイン画面へ移動
    
    content = request.form.get('content', '').strip()
    # post_detail.html のコメント入力欄から送られてきた content を、app.py で受け取る

    if content == '':
        # もしコメントが空なら

        flash('コメント内容が空です','error')
        # 「コメントが空だったので、“コメント内容が空です” というエラーメッセージを一時的に保存する


        return redirect(url_for('post_detail_view', post_id=post_id))
        # その投稿の詳細ページに移動
    
    Comment.create(user_id, post_id, content)
    # コメントが空ではない場合
    # models.py の Comment クラスにある create() を呼んで、新しいコメントをDBに保存して

    flash('コメントの投稿が完了しました','success')
    # コメント保存が成功したので、“コメントの投稿が完了しました” という成功メッセージとカテゴリを一時保存する

    return redirect(url_for('post_detail_view', post_id=post_id))
    # 投稿詳細ページに移動
    # 左側の post_id->post_detail_view という関数に渡すときの引数名
    # 右側の post_id->今この create_comment() の中で持っている実際の投稿ID

@app.errorhandler(400)
# アプリ内でHTTPステースコード４００番（ブラウザからのリクエストに問題がある）のエラーが出たら

def bad_request(error):
# ４００番エラーを処理する関数

    return render_template('error/400.html'), 400
    # error/400.html を表示して、HTTPステータスコード400も返す

@app.errorhandler(404)
def page_not_found(error):
    return render_template('error/404.html'),404
# アプリ内でHTTPステースコード４０４番（指定されたページが見つからない）ときは404.html を表示



@app.errorhandler(500)
def internal_server_error(error):
    return render_template('error/500.html'),500
# アプリ内でHTTPステースコード５００番（サーバーで問題が起きた）500.htmlを表示


if __name__ == '__main__':
# このapp.pyが直接実行されたときだけ下の処理をする
# （ターミナルでpython app.pyが実行されたとき）

    app.run(host="0.0.0.0", debug=True)
    # Flaskアプリを起動する
    # host="0.0.0.0->このコンピュータの外部からも接続できるように待ち受ける
    # debug=True->開発用のデバッグモードで起動する

