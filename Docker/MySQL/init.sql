DROP DATABASE IF EXISTS today_gohan;
    -- もしすでに today-gohan というデータベースが存在していたら、中身ごと完全に削除
DROP USER IF EXISTS 'user'@'%';
    -- もしすでに 'user'@'%' というユーザーが存在していたら削除する
    -- '@'：区切り文字
    -- '%'（パーセント）：接続元の場所（ホスト）% はワイルドカード、「自分のパソコンからでも、インターネット経由の他のサーバーからでも、どこからでも接続可」という設定
CREATE USER 'user'@'%' IDENTIFIED BY 'user';
    -- IDENTIFIED BY 'user'：ログイン時に必要なパスワード（今回は user）
CREATE DATABASE IF NOT EXISTS today_gohan
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;
    -- utf8mb4：MySQLで日本語（漢字・ひらがな）や絵文字、特殊な記号を文字化けさせずにすべて保存できる、現在最も推奨されている文字コード
    -- COLLATE：ソートルール。utf8mb4_unicode_ciのciは、大文字小文字を区別しない。

GRANT ALL PRIVILEGES ON today_gohan.* TO 'user'@'%';

FLUSH PRIVILEGES;
    -- これまでに設定したユーザーの権限（GRANT文などの内容）を、今すぐMySQLに反映させて有効化
USE today_gohan;

CREATE TABLE
    users (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        user_name VARCHAR(255) NOT NULL,
        email VARCHAR(255) NOT NULL,
        password VARCHAR(255) NOT NULL,
        PRIMARY KEY (id),
        UNIQUE KEY uq_users_email(email)
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;
        -- InnoDBは最下行参照

CREATE TABLE
    posts (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        user_id BIGINT UNSIGNED NOT NULL,
        meal_name TEXT NOT NULL,
        content TEXT NOT NULL,
        picture VARCHAR(255),
        created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
        updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
        DELETED_at DATETIME(6) DEFAULT NULL,
        PRIMARY KEY (id),
        KEY idx_posts_user_id(user_id),
        CONSTRAINT fk_posts_user FOREIGN KEY (user_id) REFERENCES users (id)
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE
    stamp (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        content VARCHAR(255),
        PRIMARY KEY (id),
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE
    reaction (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        user_id BIGINT UNSIGNED NOT NULL,
        posts_id BIGINT UNSIGNED NOT NULL,
        stamp_id BIGINT UNSIGNED NOT NULL,
        created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
        updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
        PRIMARY KEY (id),
        KEY idx_reaction_user_id (user_id),
        KEY idx_reaction_posts_id (posts_id),
        CONSTRAINT fk_reaction_user FOREIGN KEY (user_id) REFERENCES users (id),
        CONSTRAINT fk_reaction_posts FOREIGN KEY (posts_id) REFERENCES posts (id),
        CONSTRAINT fk_reaction_stamp FOREIGN KEY (stamp_id) REFERENCES STAMP (id)
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

    -- InnoDB：このテーブルのデータ管理システム（ストレージエンジン）には InnoDB を使う
    -- MySQLにはデータの保存・管理方法がいくつか種類がありますが、現代のMySQLではこの InnoDB（イノディービー）が標準（デフォルト）であり、最も強力です。
    -- これを使うことで、以下の超重要な機能が使えるようになります。

    -- • トランザクション（データの安全装置）：
    -- 「お金の移動」や「注文処理」のように、複数の処理をセットで行うとき、
    -- 途中でエラーが起きたら自動で最初の状態に巻き戻して（ロールバック）データの矛盾を防いでくれます。

    -- • 行ロック（同時操作の交通整理）：
    -- たくさんのユーザーが同時に同じテーブルにアクセスしても、操作している「その1行」だけをロックするため、他のユーザーを待たせずに高速に処理できます。
