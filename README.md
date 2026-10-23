RareTECHの入門コース（チームF）
## 開発環境の起動方法

# 前提
- Docker Desktopを起動しておく
- WindowsではWSLのターミナルを使用する
- docker-compose.ymlがあるteamF_devフォルダーで実行する

# 1. 環境設定ファイルを作成する（初回のみ）

cp -i .env.example .env

すでに.envがある場合は、その設定を使用する。

.envの以下の見本値（replace_with_random_secret_key）を、自分の開発環境用の値に変更する。

- DB_PASSWORD
- DB_ROOT_PASSWORD
- SECRET_KEY

ターミナルでSECRET_KEYは次のコマンドで生成できる。

python3 -c "import secrets; print(secrets.token_hex(32))"

生成した値を.envのSECRET_KEYに設定する。
.envはGitHubへ送信しない。

※DBのパスワードは初回起動前に設定する。初期化済みのDBでは、.envを書き換えるだけではDB内のパスワードは変わらない。

# 2. ビルドする

docker compose build

初回や、requirements.txt・Dockerfileを変更したときに実行する。

# 3. 起動する

docker compose up -d

# 4. 起動状態を確認する

docker compose ps -a

appがUp、dbがUp (healthy)になっていることを確認する。

# 5. ブラウザでアクセスする

.envのFLASK_PORTが55000の場合：

http://localhost:55000

現時点では画面・認証・投稿処理は未実装。
ルートURL（/）の処理も未実装のため、Not Found（404）が表示される想定。

# ログの確認

docker compose logs --tail=50 app
docker compose logs --tail=50 db

# 停止する

docker compose stop


再開するときは、再度docker compose up -dを実行する。

# 現在の確認状況

- Dockerイメージのビルド：成功
- Flaskアプリの読み込み：成功
- SECRET_KEYの読み込み：確認済み
- セッション有効期間：30日に設定
- CSRF対策：アプリへの登録を確認
- Flaskコンテナ：起動確認済み
- MySQLコンテナ：ヘルスチェック成功

画面表示、認証、アプリからのDB操作、フォーム・APIのCSRF検証は未確認。
開発用サーバーを使用している。


