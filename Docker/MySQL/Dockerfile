# MySQL8系のイメージを指定
FROM mysql:8.0
ENV LC_ALL=C.utf8
# MySQLのローカルの設定ファイルをコンテナにコピー
COPY Docker/MySQL/my.cnf /etc/mysql/conf.d/my.cnf
RUN chmod 644 /etc/mysql/conf.d/my.cnf
# init.sqlをコンテナの/docker-entrypoint-init.db.dと共有
COPY Docker/MySQL/init.sql /docker-entrypoint-initdb.d/init.sql
