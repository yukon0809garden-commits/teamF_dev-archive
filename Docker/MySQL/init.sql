-- MySQLのデータベースやテーブルを最初に作るためのSQLファイル


DROP DATABASE IF EXISTS snsapp;
-- もし snsapp というデータベースがすでに存在していたら削除する

DROP USER IF EXISTS 'testuser'@'%';
-- testuser というMySQLユーザーがすでに存在していたら削除する
-- ％->特定の接続元だけではなく、さまざまなホストからの接続を許可するユーザー

CREATE USER 'testuser'@'%' IDENTIFIED BY 'testuser';
-- 特定の接続元だけではなく、さまざまなホストからの接続を許可するユーザー

CREATE DATABASE IF NOT EXISTS snsapp
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
--   snsapp データベースがなければ作る。その文字コードは utf8mb4 を使う
-- DEFAULT COLLATE utf8mb4_unicode_ci->文字列を比較・並び替えするときのルールを指定


GRANT ALL PRIVILEGES ON snsapp.* TO 'testuser'@'%';
-- testuser に、snsapp データベースを操作する権限を与える
-- ALL PRIVILEGES->全部の操作権限を全部与える

FLUSH PRIVILEGES;
-- 変更した権限設定をMySQLに反映する

-- snsappデータベースの初期セットアップ完了

USE snsapp;
-- snsappデータベースを使う

CREATE TABLE
    users (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        -- ユーザーID
        name VARCHAR(255) NOT NULL,
        -- ユーザー名
        email VARCHAR(255) NOT NULL,
        -- メールアドレス
        password VARCHAR(255) NOT NULL,
        -- パスワード
        created_at DATETIME (6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
        -- このユーザーが作られた日時
        updated_at DATETIME (6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
        -- このユーザー情報が最後に更新された日時
        PRIMARY KEY (id),
        -- 主キーはidを使う
        -- 主キー->その行を絶対に見つけられる番号
        UNIQUE KEY uq_users_email (email)
        -- メールは重複禁止
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;
    -- userテーブルを作る細かい設定
    -- ENGINE = InnoDB->このテーブルは InnoDB という仕組みで管理する
    -- DEFAULT CHARSET = utf8mb4->このテーブルの文字コードは utf8mb4 を基本にする
    -- COLLATE = utf8mb4_unicode_ci->文字列を比較・並び替えするときのルール
    -- usersテーブルを新しく作る

CREATE TABLE
    posts (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        -- 投稿ID
        user_id BIGINT UNSIGNED NOT NULL,
        -- この投稿をしたユーザーのID
        content TEXT NOT NULL,
        -- 投稿本文
        created_at DATETIME (6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
        -- 投稿作成日時
        updated_at DATETIME (6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
        -- 投稿が最後に更新された日時
        deleted_at DATETIME (6) DEFAULT NULL,
        -- この投稿を削除した日時
        -- 削除されていない投稿にはNULL
        -- 削除されている投稿には削除日時が入り、削除日時が入った投稿は表示しない
        PRIMARY KEY (id),
        -- 投稿IDを主キーにする
        KEY idx_posts_user_id (user_id),
        -- user_idで投稿を探すときに検索しやすく索引を作る
        CONSTRAINT fk_posts_user FOREIGN KEY (user_id) REFERENCES users (id)
        -- 外部キー制約CONSTRAINT fk_posts_user->この制約にfk_posts_user という名前を付ける
        -- FOREIGN KEY (user_id)->ほかのテーブルとつながる窓口はuser_idです
        -- REFERENCES users (id)->その user_id は users テーブルの idとつなぐ
     -- 外部キー->postテーブルのuser_idはusersテーブルのidとつながっています&存在しないユーザーIDが勝手に入らないようにチェック
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;
    -- postテーブルを作る
    -- 誰がどんな投稿をしたのか

CREATE TABLE
    comments (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        -- コメントID
        user_id BIGINT UNSIGNED NOT NULL,
        -- user_id->このコメントを書いたユーザーのID
        post_id BIGINT UNSIGNED NOT NULL,
        -- post_id->どの投稿に対するコメントか
        content TEXT NOT NULL,
        -- コメント本文
        created_at DATETIME (6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
        -- コメント作成日時
        updated_at DATETIME (6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
        -- コメント更新日時
        PRIMARY KEY (id),
        -- 主キーはコメントID
        KEY idx_comments_user_id (user_id),
        -- user_idで探しやすくインデックスをつける
        KEY idx_comments_post_id (post_id),
        -- post_idで探しやすくするインデックスをつける
        CONSTRAINT fk_comments_user FOREIGN KEY (user_id) REFERENCES users (id),
        -- コメントテーブルのuser_idとusersテーブルのidをつなげる
        CONSTRAINT fk_comments_post FOREIGN KEY (post_id) REFERENCES posts (id)
        -- コメントテーブルのpost_idとポストテーブルのidをつなげる
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;
-- commentテーブルを作る
-- どのユーザーがどんな投稿にどんなコメントを書いたか管理



INSERT INTO users (name, email, password)
VALUES 
  ('山田太郎', 'taro@example.com', '937e8d5fbb48bd4949536cd65b8d35c426b80d2f830c5c308e2cdec422ae2244'),
  ('鈴木二郎', 'jiro@example.com', '937e8d5fbb48bd4949536cd65b8d35c426b80d2f830c5c308e2cdec422ae2244');
--  ユーザーテーブルに 太郎と次郎のデータを追加する
INSERT INTO posts (user_id, content)
VALUES
  (1, 'こんにちは！初めての投稿です。'),
  (1, '今日はとても良い天気ですね。'),
  (1, '今日も勉強頑張ります！');
--   ポストテーブルに投稿IDと本文入れる
INSERT INTO comments (user_id, post_id, content)
VALUES
    (2, 1, '応援しています！頑張ってください。');
    -- コメントテーブルにユーザーID、投稿ID、本文を入れる
    -- --   テーブルを作った後、最初から入れておくテスト用データ