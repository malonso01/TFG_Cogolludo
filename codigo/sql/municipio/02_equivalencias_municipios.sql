-- Equivalencias de nombres: PDF de Madrid -> codigo INE de la lista de municipios
-- Entrada: nombres tal como salen en raw_bic_madrid_2026
-- Salida: equivalencias_municipios

DROP TABLE IF EXISTS equivalencias_municipios;

CREATE TABLE equivalencias_municipios (
    nombre_fuente TEXT PRIMARY KEY,
    codigo_ine    TEXT NOT NULL,
    nota          TEXT
);

INSERT INTO equivalencias_municipios (nombre_fuente, codigo_ine, nota) VALUES
    ('Braojos',                     '28024', 'Braojos de la Sierra'),
    ('Buitrago de Lozoya',          '28027', 'Buitrago del Lozoya'),
    ('Colmenar de Arroyo',          '28042', 'Colmenar del Arroyo'),
    ('Fuente el Saz del Jarama',    '28059', 'Fuente el Saz de Jarama'),
    ('Paracuellos del Jarama',      '28104', 'Paracuellos de Jarama'),
    ('Talamanca del Jarama',        '28145', 'Talamanca de Jarama'),
    ('Rivas - Vaciamadrid',         '28123', 'Rivas-Vaciamadrid'),
    ('El Boalo-Cerceda-Mataelpino', '28023', 'Nombre completo de El Boalo'),
    ('Sieteiglesias',               '28901', 'Lozoyuela-Navas-Sieteiglesias'),
    ('Bustarviejo, Navalafuente',   '28028', 'Bien compartido: se asigna a Bustarviejo'),
    ('Madrid, Pozuelo de Alarcón',  '28079', 'Casa de Campo: se asigna a Madrid');