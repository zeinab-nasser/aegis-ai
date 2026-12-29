CREATE TABLE orders (id SERIAL PRIMARY KEY, item TEXT NOT NULL);
INSERT INTO orders (item) VALUES ('laptop'), ('keyboard'), ('mouse') , ('printer');
