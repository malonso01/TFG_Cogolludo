-- Equivalencias de nombres: PDF de Castilla-La Mancha -> codigo INE de la lista de municipios
-- Entrada: municipio_base tal como sale en raw_bic_clm (sin la pedanía en minúsculas)
-- Salida: equivalencias_municipios_clm

DROP TABLE IF EXISTS equivalencias_municipios_clm;

CREATE TABLE equivalencias_municipios_clm (
    provincia     TEXT NOT NULL,
    nombre_fuente TEXT NOT NULL,
    codigo_ine    TEXT NOT NULL,
    nota          TEXT,
    PRIMARY KEY (provincia, nombre_fuente)
);

INSERT INTO equivalencias_municipios_clm (provincia, nombre_fuente, codigo_ine, nota) VALUES
    ('CUENCA',      'CAMPOS DEL PARAÍSO-CARRASCOSA DEL CAMPO', '16901', 'Campos del Paraíso'),
    ('CUENCA',      'CARBONERAS DE',                           '16055', 'Carboneras de Guadazaón (nombre cortado en el PDF)'),
    ('CUENCA',      'VALLE DE ALTOMIRA',                       '16173', 'El Valle de Altomira'),
    ('CUENCA',      'PARACUELLOS DE LA VEGA',                  '16150', 'Paracuellos'),
    ('GUADALAJARA', 'CUBILLO DE UCEDA',                        '19102', 'El Cubillo de Uceda'),
    ('GUADALAJARA', 'SACEDÓN CÓRCOLES',                        '19245', 'Córcoles es pedanía de Sacedón'),
    ('GUADALAJARA', 'SAUCA JODRA DEL PINAR',                   '19251', 'Jodra del Pinar es pedanía de Saúca'),
    ('GUADALAJARA', 'SAYATÓN ANGUIX',                          '19252', 'Anguix es pedanía de Sayatón'),
    ('TOLEDO',      'VENTAS CON PEÑA AGUILERA',                '45182', 'Las Ventas con Peña Aguilera');