-- 1. Удали старого пользователя (с неправильным паролем)
DELETE FROM guacamole_user WHERE entity_id = (
    SELECT entity_id FROM guacamole_entity WHERE name = 'guacadmin'
);

DELETE FROM guacamole_entity WHERE name = 'guacadmin';

-- 2. Выполни часть скрипта для создания пользователя (только INSERT)
INSERT INTO guacamole_entity (name, type) VALUES ('guacadmin', 'USER');

INSERT INTO guacamole_user (entity_id, password_hash, password_salt, password_date)
SELECT
    entity_id,
    decode('CA458A7D494E3BE824F5E1E175A1556C0F8EEF2C2D7DF3633BEC4A29C4411960', 'hex'),  -- 'guacadmin'
    decode('FE24ADC5E11E2B25288D1704ABE67A79E342ECC26064CE69C5B3177795A82264', 'hex'),
    CURRENT_TIMESTAMP
FROM guacamole_entity WHERE name = 'guacadmin' AND guacamole_entity.type = 'USER';

К

psql -U guacamole_user -d guacamole_db

\! ls -la /docker-entrypoint-initdb.d/

rm -rf var/lib/postgressdl/data/guacamole

\i /docker-entrypoint-initdb.d/initdb.sql
