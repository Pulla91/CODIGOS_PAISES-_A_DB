"""
Script para probar la conexión a la base de datos MySQL
"""

import mysql.connector
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def probar_conexion():
    """Prueba la conexión a la base de datos"""
    print("\n" + "="*70)
    print("PRUEBA DE CONEXIÓN A MYSQL")
    print("="*70 + "\n")
    
    # Mostrar configuración (sin mostrar password completo)
    print("Configuración:")
    print(f"  Host:     {os.getenv('DB_HOST', 'NO CONFIGURADO')}")
    print(f"  Puerto:   {os.getenv('DATABASE_PORT', 'NO CONFIGURADO')}")
    print(f"  Usuario:  {os.getenv('DB_USER', 'NO CONFIGURADO')}")
    print(f"  Base de datos: {os.getenv('DB_NAME', 'NO CONFIGURADO')}")
    password = os.getenv('DB_PASSWORD', '')
    if password:
        print(f"  Password: {'*' * len(password)} (configurado)")
    else:
        print(f"  Password: NO CONFIGURADO")
    print()
    
    try:
        print("Intentando conectar...")
        conexion = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DATABASE_PORT', '3306')),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'tu_base_datos'),
            charset='utf8mb4',
            collation='utf8mb4_unicode_ci'
        )
        
        print("✓ ¡Conexión exitosa!\n")
        
        # Probar consulta a la tabla genDivPolitica
        cursor = conexion.cursor(dictionary=True)
        
        print("Probando consulta a la tabla genDivPolitica...")
        query = """
            SELECT idGenDivPolitica, descripcion, 
                   codigo_iso_numerico, 
                   codigo_iso_alpha_2, 
                   codigo_iso_alpha_3
            FROM genDivPolitica
            WHERE gen_idGenDivPolitica IS NULL
            LIMIT 5
        """
        
        cursor.execute(query)
        paises = cursor.fetchall()
        
        print(f"✓ Consulta exitosa: {len(paises)} países encontrados\n")
        
        if paises:
            print("Primeros países (máximo 5):")
            print("-" * 70)
            print(f"{'ID':<8} {'Nombre':<30} {'Num':<6} {'A2':<5} {'A3':<5}")
            print("-" * 70)
            
            for pais in paises:
                print(f"{pais['idGenDivPolitica']:<8} "
                      f"{pais['descripcion'][:29]:<30} "
                      f"{str(pais.get('codigo_iso_numerico') or '-'):<6} "
                      f"{str(pais.get('codigo_iso_alpha_2') or '-'):<5} "
                      f"{str(pais.get('codigo_iso_alpha_3') or '-'):<5}")
            print()
        
        # Contar total de países
        cursor.execute("SELECT COUNT(*) as total FROM genDivPolitica WHERE gen_idGenDivPolitica IS NULL")
        total = cursor.fetchone()
        print(f"Total de países en la base de datos: {total['total']}")
        
        cursor.close()
        conexion.close()
        
        print("\n" + "="*70)
        print("✓ PRUEBA EXITOSA - La conexión y consultas funcionan correctamente")
        print("="*70 + "\n")
        
        return True
        
    except mysql.connector.Error as e:
        print(f"\n✗ ERROR DE CONEXIÓN:\n")
        print(f"Código de error: {e.errno}")
        print(f"Mensaje: {e.msg}\n")
        
        # Sugerencias según el tipo de error
        if e.errno == 2003:
            print("Sugerencias:")
            print("  - Verifica que el host sea correcto")
            print("  - Verifica que MySQL esté corriendo")
            print("  - Verifica el firewall")
        elif e.errno == 1045:
            print("Sugerencias:")
            print("  - Verifica el usuario y contraseña en el archivo .env")
            print("  - Verifica los permisos del usuario en MySQL")
        elif e.errno == 1049:
            print("Sugerencias:")
            print("  - Verifica que el nombre de la base de datos sea correcto")
            print("  - Verifica que la base de datos exista")
        elif e.errno == 1146:
            print("Sugerencias:")
            print("  - La tabla genDivPolitica no existe")
            print("  - Verifica el nombre de la tabla")
        
        print("\n" + "="*70)
        print("✗ PRUEBA FALLIDA")
        print("="*70 + "\n")
        
        return False
        
    except Exception as e:
        print(f"\n✗ ERROR INESPERADO: {e}\n")
        print("="*70)
        print("✗ PRUEBA FALLIDA")
        print("="*70 + "\n")
        return False


if __name__ == "__main__":
    probar_conexion()
