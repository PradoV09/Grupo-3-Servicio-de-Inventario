CREATE TABLE IF NOT EXISTS inventario (
    id SERIAL PRIMARY KEY,
    producto VARCHAR(100) UNIQUE NOT NULL,
    cantidad INT NOT NULL DEFAULT 0
);

INSERT INTO inventario (producto, cantidad) VALUES
    ('Hamburguesa', 30),
    ('Papas', 50),
    ('Gaseosa', 40),
    ('Pizza', 25),
    ('Agua', 60)
ON CONFLICT (producto) DO NOTHING;
