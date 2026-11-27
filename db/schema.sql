-- Usuarios que abren incidencias o comentan
CREATE TABLE users (
    id    SERIAL PRIMARY KEY,                 -- id autoincremental, clave primaria
    name  VARCHAR(100) NOT NULL,              -- nombre obligatorio
    email VARCHAR(150) NOT NULL UNIQUE        -- correo obligatorio y sin repetir
);

-- Incidencias del servicio
CREATE TABLE incidents (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,                    -- título corto
    description TEXT,                                     -- descripción larga, opcional
    priority    VARCHAR(20)  NOT NULL DEFAULT 'media',    -- baja / media / alta
    status      VARCHAR(20)  NOT NULL DEFAULT 'abierta',  -- abierta / en curso / cerrada
    created_at  TIMESTAMP    NOT NULL DEFAULT NOW(),      -- fecha de creación automática
    updated_at  TIMESTAMP    NOT NULL DEFAULT NOW()       -- última modificación
);

-- Comentarios de cada incidencia
CREATE TABLE comments (
    id          SERIAL PRIMARY KEY,
    incident_id INTEGER NOT NULL REFERENCES incidents(id) ON DELETE CASCADE,  -- si borras la incidencia, se borran sus comentarios
    user_id     INTEGER NOT NULL REFERENCES users(id),                        -- quién escribió el comentario
    comment     TEXT NOT NULL,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);