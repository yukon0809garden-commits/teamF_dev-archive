# RareTECH 入門コース・チームF

## 開発環境の起動方法

### 前提

- Docker Desktopを起動しておく
- WindowsではWSLのターミナルを使用する
- `docker-compose.yml` がある `teamF_dev` フォルダーで実行する

### 1. 環境設定ファイルを作成する（初回のみ）

すでに `.env` がある場合は、既存の設定を使用します。

`.env` がない場合は、見本をコピーします。

```bash
cp -i .env.example .env
```

次の項目の見本値を、自分の開発環境用の値に変更してください。

- `DB_PASSWORD`
- `DB_ROOT_PASSWORD`
- `SECRET_KEY`

`SECRET_KEY` は、次のコマンドで生成できます。

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

生成した値を `.env` の `SECRET_KEY` に設定してください。

**`.env` はGitHubへ送信しないでください。**

> DBのパスワードは初回起動前に設定します。
> 初期化済みのDBでは、`.env` を書き換えるだけではDB内のパスワードは変わりません。

### 2. ビルドする

初回や、`requirements.txt`・Dockerfileを変更したときに実行します。

```bash
docker compose build
```

### 3. 起動する

```bash
docker compose up -d
```

### 4. 起動状態を確認する

```bash
docker compose ps -a
```

- `app`：`Up`
- `db`：`Up (healthy)`

になっていることを確認します。

### 5. ブラウザでアクセスする

`.env` の `FLASK_PORT` が `55000` の場合：

[アプリを開く](http://localhost:55000)

画面表示やログイン・投稿処理の動作は、最新コードで確認してください。

## ログを確認する

### Flaskアプリ

```bash
docker compose logs --tail=50 app
```

### MySQL

```bash
docker compose logs --tail=50 db
```

## 停止・再開する

### 停止

```bash
docker compose stop
```

### 再開

```bash
docker compose up -d
```

## これまでの確認状況


- Dockerイメージのビルド：成功
- Flaskアプリの読み込み：成功
- SECRET_KEYの読み込み：確認済み
- セッション有効期間の設定値：30日
- CSRF対策：アプリへの登録を確認
- Flaskコンテナ：起動確認済み
- MySQLコンテナ：ヘルスチェック成功

### 未確認事項

- 画面表示
- 認証
- アプリからのDB操作
- フォーム・APIのCSRF検証
- 30日間のログイン維持の動作

> 開発用サーバーを使用しています。
> `init.sql` の更新は、既存のDBへ自動反映されるとは限りません。