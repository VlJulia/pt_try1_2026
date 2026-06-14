-- Переключаемся на базу данных Etherpad
\c etherpad;

INSERT INTO store (key, value) VALUES 
('pad:my_auto_pad', '{"dbVersion":2,"atext":{"text":"Привет! Добро пожаловать, пожалуйста соблюдай осторожность и этику\n","attribs":"*0+1m"},"pool":{"numToAttrib":{"0":["author",""]}},"head":0,"chatHead":-1,"publicStatus":false,"passwordHash":null}'),
('pad:my_auto_pad:revs:0', '{"meta":{"author":"","timestamp":1600000000000},"atext":{"text":"Привет! Эта страница создается автоматически при запуске контейнера.\n","attribs":"*0+1m"}}'),
('pad:my_auto_pad:chat:0', '[]')
ON CONFLICT (key) DO NOTHING;
