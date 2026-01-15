"""
Script de ejemplo para actualizar países específicos
o ejecutar con configuraciones personalizadas
"""

from actualizar_paises_iso import ActualizadorPaisesISO


def ejemplo_actualizacion_simple():
    """Ejemplo básico de actualización"""
    print("=== Ejemplo 1: Actualización Simple ===\n")
    
    actualizador = ActualizadorPaisesISO()
    try:
        # Ejecutar en modo prueba
        actualizador.procesar_actualizacion(
            ruta_pdf="paises_iso3166.pdf",
            modo_prueba=True
        )
    finally:
        actualizador.cerrar()


def ejemplo_actualizar_pais_especifico():
    """Ejemplo de actualización de un país específico"""
    print("=== Ejemplo 2: Actualización de País Específico ===\n")
    
    actualizador = ActualizadorPaisesISO()
    try:
        # Actualizar un país específico manualmente
        resultado = actualizador.actualizar_pais(
            id_pais=1,
            codigo_numerico="032",
            codigo_alpha2="AR",
            codigo_alpha3="ARG"
        )
        
        if resultado:
            print("✓ País actualizado correctamente")
        else:
            print("✗ Error al actualizar el país")
            
    finally:
        actualizador.cerrar()


def ejemplo_consultar_paises():
    """Ejemplo de consulta de países en la BD"""
    print("=== Ejemplo 3: Consultar Países en la BD ===\n")
    
    actualizador = ActualizadorPaisesISO()
    try:
        paises = actualizador.obtener_paises_bd()
        
        print(f"Total de países: {len(paises)}\n")
        print("Primeros 10 países:")
        print("-" * 80)
        print(f"{'ID':<5} {'Nombre':<30} {'Num':<5} {'A2':<4} {'A3':<4}")
        print("-" * 80)
        
        for pais in paises[:10]:
            print(f"{pais['id']:<5} "
                  f"{pais['descripcion']:<30} "
                  f"{pais.get('codigo_iso_numerico', 'NULL'):<5} "
                  f"{pais.get('codigo_iso_alpha_2', 'NULL'):<4} "
                  f"{pais.get('codigo_iso_alpha_3', 'NULL'):<4}")
                  
    finally:
        actualizador.cerrar()


def ejemplo_con_pdf_personalizado():
    """Ejemplo con ruta de PDF personalizada"""
    print("=== Ejemplo 4: PDF Personalizado ===\n")
    
    # Ruta personalizada al PDF
    ruta_pdf = r"C:\Users\SSMT\Documents\mi_pdf_paises.pdf"
    
    actualizador = ActualizadorPaisesISO()
    try:
        actualizador.procesar_actualizacion(
            ruta_pdf=ruta_pdf,
            modo_prueba=False  # Aplicar cambios reales
        )
    finally:
        actualizador.cerrar()


def ejemplo_verificar_paises_sin_codigo():
    """Ejemplo para encontrar países sin códigos ISO"""
    print("=== Ejemplo 5: Países sin Códigos ISO ===\n")
    
    actualizador = ActualizadorPaisesISO()
    try:
        query = """
            SELECT id, descripcion, 
                   codigo_iso_numerico, 
                   codigo_iso_alpha_2, 
                   codigo_iso_alpha_3
            FROM genDivPolitica
            WHERE (nivel = 1 OR tipo_division = 'PAIS')
              AND (codigo_iso_numerico IS NULL 
                   OR codigo_iso_alpha_2 IS NULL 
                   OR codigo_iso_alpha_3 IS NULL)
            ORDER BY descripcion
        """
        
        actualizador.cursor.execute(query)
        paises_sin_codigo = actualizador.cursor.fetchall()
        
        print(f"Países sin códigos ISO completos: {len(paises_sin_codigo)}\n")
        
        if paises_sin_codigo:
            print("-" * 80)
            print(f"{'ID':<5} {'Nombre':<30} {'Num':<5} {'A2':<4} {'A3':<4}")
            print("-" * 80)
            
            for pais in paises_sin_codigo:
                print(f"{pais['id']:<5} "
                      f"{pais['descripcion']:<30} "
                      f"{str(pais.get('codigo_iso_numerico') or 'NULL'):<5} "
                      f"{str(pais.get('codigo_iso_alpha_2') or 'NULL'):<4} "
                      f"{str(pais.get('codigo_iso_alpha_3') or 'NULL'):<4}")
        else:
            print("✓ Todos los países tienen códigos ISO completos")
            
    finally:
        actualizador.cerrar()


if __name__ == "__main__":
    # Descomentar el ejemplo que quieras ejecutar
    
    # ejemplo_actualizacion_simple()
    # ejemplo_actualizar_pais_especifico()
    # ejemplo_consultar_paises()
    # ejemplo_con_pdf_personalizado()
    ejemplo_verificar_paises_sin_codigo()
