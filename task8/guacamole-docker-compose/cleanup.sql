DELETE FROM guacamole_connection_permission;
DELETE FROM guacamole_user_permission;
DELETE FROM guacamole_sharing_profile_permission;
DELETE FROM guacamole_connection;
DELETE FROM guacamole_user WHERE username != 'guacadmin';
DELETE FROM guacamole_entity WHERE name != 'guacadmin' AND type = 'USER';