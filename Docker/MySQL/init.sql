-- DB接続用ユーザーの作成・権限設定はDocker Compose側で行う。

-- データベースが存在しない場合だけ作成する。
CREATE DATABASE IF NOT EXISTS cooking_sns
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

-- 以下のテーブルを作成するデータベースを選択する。
USE cooking_sns;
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
        PRIMARY KEY (id)
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

INSERT INTO stamp (content) VALUES
    ('/static/stamps/heart.png'),
    ('/static/stamps/sticky-note-plus.png'),
    ('/static/stamps/lightbulb.png'),
    ('/static/stamps/trophy.png'),
    ('/static/stamps/utensils.png'); 
    --- stamp（画像データ）の元データ保管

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
        CONSTRAINT fk_reaction_stamp FOREIGN KEY (stamp_id) REFERENCES stamp (id)
    ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

    -- InnoDB：このテーブルのデータ管理システム（ストレージエンジン）には InnoDB を使う
    -- MySQLにはデータの保存・管理方法がいくつか種類がありますが、現代のMySQLではこの InnoDB（イノディービー）が標準（デフォルト）であり、最も強力です。
    -- これを使うことで、以下の超重要な機能が使えるようになります。

    -- • トランザクション（データの安全装置）：
    -- 「お金の移動」や「注文処理」のように、複数の処理をセットで行うとき、
    -- 途中でエラーが起きたら自動で最初の状態に巻き戻して（ロールバック）データの矛盾を防いでくれます。

    -- • 行ロック（同時操作の交通整理）：
    -- たくさんのユーザーが同時に同じテーブルにアクセスしても、操作している「その1行」だけをロックするため、他のユーザーを待たせずに高速に処理できます。
