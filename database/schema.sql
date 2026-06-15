-- Leads Tracker Database Schema
-- Database: MySQL (AWS RDS)

-- 1. CREATE TABLE
CREATE TABLE IF NOT EXISTS leads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    telefono VARCHAR(20) NOT NULL,
    interes VARCHAR(100) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================================================
-- EXAMPLES OF SQL CRUD OPERATIONS (FOR REFERENCE AND MANUAL SETUP)
-- =========================================================================

-- A. CREATE (INSERT)
-- Inserta un nuevo lead en la tabla.
-- Nota: 'fecha_registro' se calcula automáticamente por defecto.
INSERT INTO leads (nombre, correo, telefono, interes) 
VALUES ('Juan Pérez', 'juan.perez@example.com', '+34600123456', 'Desarrollo Web');

INSERT INTO leads (nombre, correo, telefono, interes) 
VALUES ('María López', 'maria.lopez@example.com', '+525551234567', 'Marketing Digital');

-- B. READ (SELECT)
-- Obtener todos los leads ordenados por la fecha de registro más reciente
SELECT id, nombre, correo, telefono, interes, fecha_registro 
FROM leads 
ORDER BY fecha_registro DESC;

-- Obtener un lead específico por su ID
SELECT id, nombre, correo, telefono, interes, fecha_registro 
FROM leads 
WHERE id = 1;

-- Obtener leads filtrados por su interés de servicio
SELECT id, nombre, correo, telefono, interes, fecha_registro 
FROM leads 
WHERE interes = 'Consultoría TI';

-- C. UPDATE (UPDATE)
-- Modificar los datos de un lead existente por su ID
UPDATE leads 
SET nombre = 'Juan Carlos Pérez', 
    correo = 'carlos.perez@example.com', 
    telefono = '+34600987654', 
    interes = 'Consultoría TI' 
WHERE id = 1;

-- D. DELETE (DELETE)
-- Eliminar un lead específico por su ID
DELETE FROM leads 
WHERE id = 2;
