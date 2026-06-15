import re
import pymysql
from config import Config

def get_db_connection():
    """Establishes and returns a connection to the MySQL database."""
    return pymysql.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        port=Config.DB_PORT,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5
    )

class DatabaseError(Exception):
    """Custom exception class to handle database errors."""
    pass

class Lead:
    @staticmethod
    def validate_fields(nombre, correo, telefono, interes):
        """Validates that all fields are populated and contain valid data.
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if not nombre or not nombre.strip():
            return False, "El nombre completo es obligatorio."
        if not correo or not correo.strip():
            return False, "El correo electrónico es obligatorio."
        if not telefono or not telefono.strip():
            return False, "El teléfono es obligatorio."
        if not interes or not interes.strip():
            return False, "El interés o servicio solicitado es obligatorio."
            
        # Validate email format
        email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_regex, correo.strip()):
            return False, "El formato del correo electrónico no es válido."
            
        valid_interests = ["Desarrollo Web", "Consultoría TI", "Marketing Digital", "Soporte Técnico"]
        if interes not in valid_interests:
            return False, "El servicio solicitado no es válido."
            
        return True, None

    @staticmethod
    def email_exists(correo, exclude_id=None):
        """Checks if a lead with the same email already exists in the database.
        
        Args:
            correo (str): The email address to check.
            exclude_id (int, optional): Exclude this lead ID from the check (used for updates).
            
        Returns:
            bool: True if duplicate email exists, False otherwise.
        """
        try:
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    if exclude_id:
                        sql = "SELECT id FROM leads WHERE correo = %s AND id != %s"
                        cursor.execute(sql, (correo.strip(), exclude_id))
                    else:
                        sql = "SELECT id FROM leads WHERE correo = %s"
                        cursor.execute(sql, (correo.strip(),))
                    
                    return cursor.fetchone() is not None
            finally:
                conn.close()
        except pymysql.MySQLError as e:
            raise DatabaseError(f"Error al verificar duplicado de correo: {e}")

    @staticmethod
    def create(nombre, correo, telefono, interes):
        """Creates a new lead in the database.
        
        Returns:
            int: The ID of the newly created lead.
        """
        try:
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    sql = """
                    INSERT INTO leads (nombre, correo, telefono, interes)
                    VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(sql, (nombre.strip(), correo.strip(), telefono.strip(), interes.strip()))
                    conn.commit()
                    return cursor.lastrowid
            finally:
                conn.close()
        except pymysql.MySQLError as e:
            raise DatabaseError(f"Error al insertar el lead: {e}")

    @staticmethod
    def get_all():
        """Retrieves all leads from the database.
        
        Returns:
            list: List of dictionaries representing leads.
        """
        try:
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT id, nombre, correo, telefono, interes, fecha_registro FROM leads ORDER BY fecha_registro DESC"
                    cursor.execute(sql)
                    return cursor.fetchall()
            finally:
                conn.close()
        except pymysql.MySQLError as e:
            raise DatabaseError(f"Error al consultar los leads: {e}")

    @staticmethod
    def get_by_id(lead_id):
        """Retrieves a single lead by its database ID.
        
        Returns:
            dict: The lead's details or None if not found.
        """
        try:
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT id, nombre, correo, telefono, interes, fecha_registro FROM leads WHERE id = %s"
                    cursor.execute(sql, (lead_id,))
                    return cursor.fetchone()
            finally:
                conn.close()
        except pymysql.MySQLError as e:
            raise DatabaseError(f"Error al obtener el lead con ID {lead_id}: {e}")

    @staticmethod
    def update(lead_id, nombre, correo, telefono, interes):
        """Updates an existing lead's details by ID.
        
        Returns:
            bool: True if successfully updated, False otherwise.
        """
        try:
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    sql = """
                    UPDATE leads
                    SET nombre = %s, correo = %s, telefono = %s, interes = %s
                    WHERE id = %s
                    """
                    cursor.execute(sql, (nombre.strip(), correo.strip(), telefono.strip(), interes.strip(), lead_id))
                    conn.commit()
                    return cursor.rowcount > 0
            finally:
                conn.close()
        except pymysql.MySQLError as e:
            raise DatabaseError(f"Error al actualizar el lead con ID {lead_id}: {e}")

    @staticmethod
    def delete(lead_id):
        """Deletes a lead from the database.
        
        Returns:
            bool: True if successfully deleted, False otherwise.
        """
        try:
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    sql = "DELETE FROM leads WHERE id = %s"
                    cursor.execute(sql, (lead_id,))
                    conn.commit()
                    return cursor.rowcount > 0
            finally:
                conn.close()
        except pymysql.MySQLError as e:
            raise DatabaseError(f"Error al eliminar el lead con ID {lead_id}: {e}")
