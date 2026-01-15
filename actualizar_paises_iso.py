"""
Script para actualizar códigos ISO de países en la tabla genDivPolitica
desde un archivo PDF con información de países ISO 3166
"""

import pdfplumber
import mysql.connector
import re
from typing import Dict, List, Tuple
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class ActualizadorPaisesISO:
    """Clase para gestionar la actualización de códigos ISO desde PDF a MySQL"""
    
    def __init__(self):
        """Inicializar conexión a la base de datos"""
        self.conexion = None
        self.cursor = None
        self.conectar_bd()
    
    def conectar_bd(self):
        """Establece conexión con la base de datos MySQL"""
        try:
            self.conexion = mysql.connector.connect(
                host=os.getenv('DB_HOST', 'localhost'),
                port=int(os.getenv('DATABASE_PORT', '3306')),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', ''),
                database=os.getenv('DB_NAME', 'tu_base_datos'),
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci'
            )
            self.cursor = self.conexion.cursor(dictionary=True)
            print("✓ Conexión exitosa a la base de datos")
        except mysql.connector.Error as e:
            print(f"✗ Error al conectar a la base de datos: {e}")
            raise
    
    def leer_pdf_paises(self, ruta_pdf: str) -> List[Dict]:
        """
        Lee el PDF y extrae información de países con códigos ISO
        
        Args:
            ruta_pdf: Ruta al archivo PDF
            
        Returns:
            Lista de diccionarios con información de países
        """
        paises_data = []
        
        try:
            with pdfplumber.open(ruta_pdf) as pdf:
                print(f"✓ PDF abierto: {len(pdf.pages)} páginas encontradas")
                
                for num_pagina, pagina in enumerate(pdf.pages, 1):
                    texto = pagina.extract_text()
                    
                    if texto:
                        # Buscar patrones de códigos ISO en el texto
                        # Formato esperado: NOMBRE_PAIS    ###    AA    AAA
                        # o variaciones similares
                        lineas = texto.split('\n')
                        
                        for linea in lineas:
                            pais_info = self.extraer_info_pais(linea)
                            if pais_info:
                                paises_data.append(pais_info)
                                print(f"  Encontrado: {pais_info['nombre']} - "
                                      f"Num: {pais_info['codigo_numerico']}, "
                                      f"A2: {pais_info['codigo_alpha2']}, "
                                      f"A3: {pais_info['codigo_alpha3']}")
                
                print(f"\n✓ Total de países encontrados: {len(paises_data)}")
                
        except FileNotFoundError:
            print(f"✗ Error: No se encontró el archivo {ruta_pdf}")
            raise
        except Exception as e:
            print(f"✗ Error al leer el PDF: {e}")
            raise
        
        return paises_data
    
    def extraer_info_pais(self, linea: str) -> Dict:
        """
        Extrae información de un país desde una línea de texto
        
        Patrones comunes en PDFs ISO 3166:
        - 004 AFG AF (ISO 3166-2) 🇦🇫 Afganistán
        - ARGENTINA    032    AR    ARG
        - Argentina    032    AR    ARG
        - ARGENTINA,032,AR,ARG
        
        Args:
            linea: Línea de texto del PDF
            
        Returns:
            Diccionario con datos del país o None si no se encuentra patrón
        """
        # Limpiar espacios múltiples pero preservar la línea original
        linea_limpia = re.sub(r'\s+', ' ', linea.strip())
        
        # Patrón 1: Formato ISO 3166-2 con emoji (Tu PDF)
        # 004 AFG AF (ISO 3166-2) 🇦🇫 Afganistán
        # El emoji está en formato Unicode, lo saltamos con [^\w\s]+
        patron1 = r'^(\d{3})\s+([A-Z]{3})\s+([A-Z]{2})\s+\(ISO\s+3166-2\)\s+[^\w\s]+\s+(.+)$'
        match = re.match(patron1, linea_limpia, re.IGNORECASE)
        
        if match:
            nombre_completo = match.group(4).strip()
            # Eliminar cualquier caracter especial al final
            nombre_completo = re.sub(r'[^\w\s\-áéíóúñüÁÉÍÓÚÑÜ]+$', '', nombre_completo)
            return {
                'nombre': nombre_completo,
                'codigo_numerico': match.group(1),
                'codigo_alpha2': match.group(3).upper(),
                'codigo_alpha3': match.group(2).upper()
            }
        
        # Patrón 2: Formato alternativo sin emoji
        # 004 AFG AF (ISO 3166-2) Afganistán
        patron2 = r'^(\d{3})\s+([A-Z]{3})\s+([A-Z]{2})\s+\(ISO\s+3166-2\)\s+(.+)$'
        match = re.match(patron2, linea_limpia, re.IGNORECASE)
        
        if match:
            return {
                'nombre': match.group(4).strip().title(),
                'codigo_numerico': match.group(1),
                'codigo_alpha2': match.group(3).upper(),
                'codigo_alpha3': match.group(2).upper()
            }
        
        # Patrón 3: Formato simple sin (ISO 3166-2)
        # 004 AFG AF Afganistán
        patron3 = r'^(\d{3})\s+([A-Z]{3})\s+([A-Z]{2})\s+(.+)$'
        match = re.match(patron3, linea_limpia, re.IGNORECASE)
        
        if match:
            return {
                'nombre': match.group(4).strip().title(),
                'codigo_numerico': match.group(1),
                'codigo_alpha2': match.group(3).upper(),
                'codigo_alpha3': match.group(2).upper()
            }
        
        # Patrón 4: Nombre primero (formato antiguo)
        # ARGENTINA    032    AR    ARG
        patron4 = r'^(.+?)\s+(\d{3})\s+([A-Z]{2})\s+([A-Z]{3})$'
        match = re.match(patron4, linea_limpia, re.IGNORECASE)
        
        if match:
            return {
                'nombre': match.group(1).strip().title(),
                'codigo_numerico': match.group(2),
                'codigo_alpha2': match.group(3).upper(),
                'codigo_alpha3': match.group(4).upper()
            }
        
        # Patrón 5: Con delimitadores (comas, tabulaciones, etc.)
        patron5 = r'^(.+?)[,;\t]+(\d{3})[,;\t]+([A-Z]{2})[,;\t]+([A-Z]{3})'
        match = re.match(patron5, linea_limpia, re.IGNORECASE)
        
        if match:
            return {
                'nombre': match.group(1).strip().title(),
                'codigo_numerico': match.group(2),
                'codigo_alpha2': match.group(3).upper(),
                'codigo_alpha3': match.group(4).upper()
            }
        
        return None
    
    def obtener_paises_bd(self) -> List[Dict]:
        """
        Obtiene la lista de países existentes en la tabla genDivPolitica
        
        Returns:
            Lista de países en la base de datos
        """
        try:
            query = """
                SELECT idGenDivPolitica, descripcion, 
                       codigo_iso_numerico, 
                       codigo_iso_alpha_2, 
                       codigo_iso_alpha_3
                FROM genDivPolitica
                WHERE gen_idGenDivPolitica IS NULL
            """
            self.cursor.execute(query)
            paises = self.cursor.fetchall()
            print(f"✓ {len(paises)} países encontrados en la base de datos")
            return paises
        except mysql.connector.Error as e:
            print(f"✗ Error al obtener países de la BD: {e}")
            raise
    
    def normalizar_nombre(self, nombre: str) -> str:
        """
        Normaliza el nombre del país para comparación
        
        Args:
            nombre: Nombre del país
            
        Returns:
            Nombre normalizado
        """
        # Convertir a minúsculas y eliminar acentos/caracteres especiales
        nombre = nombre.lower().strip()
        # Reemplazos comunes
        reemplazos = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'ñ': 'n', 'ü': 'u', 'â': 'a', 'ê': 'e', 'î': 'i',
            'ô': 'o', 'û': 'u', 'à': 'a', 'è': 'e', 'ì': 'i',
            'ò': 'o', 'ù': 'u'
        }
        for old, new in reemplazos.items():
            nombre = nombre.replace(old, new)
        
        # Eliminar caracteres especiales excepto espacios
        nombre = re.sub(r'[^a-z0-9\s]', '', nombre)
        return nombre
    
    def buscar_coincidencia(self, nombre_pdf: str, paises_bd: List[Dict]) -> Dict:
        """
        Busca coincidencia entre nombre del PDF y nombres en la BD
        
        Args:
            nombre_pdf: Nombre del país del PDF
            paises_bd: Lista de países de la base de datos
            
        Returns:
            País coincidente de la BD o None
        """
        nombre_pdf_norm = self.normalizar_nombre(nombre_pdf)
        
        # Primera pasada: Buscar coincidencia exacta
        for pais_bd in paises_bd:
            nombre_bd_norm = self.normalizar_nombre(pais_bd['descripcion'])
            if nombre_pdf_norm == nombre_bd_norm:
                return pais_bd
        
        # Segunda pasada: Coincidencia parcial MUY estricta
        # Solo si el nombre completo del PDF está contenido en la BD
        # Y la diferencia de longitud no es muy grande (evita falsos positivos)
        for pais_bd in paises_bd:
            nombre_bd_norm = self.normalizar_nombre(pais_bd['descripcion'])
            
            # El nombre del PDF debe estar COMPLETO en la BD
            # Y la longitud debe ser similar (diferencia máxima de 30%)
            if nombre_pdf_norm in nombre_bd_norm:
                ratio_longitud = len(nombre_pdf_norm) / len(nombre_bd_norm)
                if ratio_longitud >= 0.7:  # Al menos 70% de coincidencia en longitud
                    return pais_bd
        
        # Tercera pasada: Comparación por palabras clave
        # Solo si todas las palabras del PDF están en la BD
        palabras_pdf = set(nombre_pdf_norm.split())
        # Eliminar palabras comunes que causan falsos positivos
        palabras_comunes = {'de', 'del', 'la', 'el', 'los', 'las', 'y', 'e', 'estados', 'estado', 'republica'}
        palabras_pdf_significativas = palabras_pdf - palabras_comunes
        
        if len(palabras_pdf_significativas) >= 2:  # Solo si hay al menos 2 palabras significativas
            for pais_bd in paises_bd:
                nombre_bd_norm = self.normalizar_nombre(pais_bd['descripcion'])
                palabras_bd = set(nombre_bd_norm.split())
                
                # Todas las palabras significativas del PDF deben estar en la BD
                if palabras_pdf_significativas.issubset(palabras_bd):
                    # Y debe haber al menos 70% de palabras coincidentes en ambos lados
                    palabras_bd_significativas = palabras_bd - palabras_comunes
                    if len(palabras_bd_significativas) > 0:
                        ratio = len(palabras_pdf_significativas & palabras_bd_significativas) / len(palabras_bd_significativas)
                        if ratio >= 0.7:
                            return pais_bd
        
        return None
    
    def actualizar_pais(self, id_pais: int, codigo_numerico: str, 
                       codigo_alpha2: str, codigo_alpha3: str) -> bool:
        """
        Actualiza los códigos ISO de un país en la base de datos
        
        Args:
            id_pais: ID del país en la tabla
            codigo_numerico: Código ISO numérico
            codigo_alpha2: Código ISO Alpha-2
            codigo_alpha3: Código ISO Alpha-3
            
        Returns:
            True si la actualización fue exitosa
        """
        try:
            query = """
                UPDATE genDivPolitica 
                SET codigo_iso_numerico = %s,
                    codigo_iso_alpha_2 = %s,
                    codigo_iso_alpha_3 = %s
                WHERE idGenDivPolitica = %s
            """
            self.cursor.execute(query, (codigo_numerico, codigo_alpha2, 
                                       codigo_alpha3, id_pais))
            self.conexion.commit()
            return True
        except mysql.connector.Error as e:
            print(f"✗ Error al actualizar país ID {id_pais}: {e}")
            return False
    
    def procesar_actualizacion(self, ruta_pdf: str, modo_prueba: bool = True):
        """
        Proceso principal: lee PDF y actualiza la base de datos
        
        Args:
            ruta_pdf: Ruta al archivo PDF
            modo_prueba: Si es True, solo muestra los cambios sin aplicarlos
        """
        print("\n" + "="*70)
        print("ACTUALIZACIÓN DE CÓDIGOS ISO DE PAÍSES")
        print("="*70 + "\n")
        
        # Leer países del PDF
        print("1. Leyendo información del PDF...")
        paises_pdf = self.leer_pdf_paises(ruta_pdf)
        
        if not paises_pdf:
            print("✗ No se encontraron países en el PDF")
            return
        
        # Obtener países de la BD
        print("\n2. Obteniendo países de la base de datos...")
        paises_bd = self.obtener_paises_bd()
        
        # Procesar actualizaciones
        print("\n3. Procesando actualizaciones...")
        print("-" * 70)
        
        actualizados = 0
        no_encontrados = []
        
        for pais_pdf in paises_pdf:
            pais_bd = self.buscar_coincidencia(pais_pdf['nombre'], paises_bd)
            
            if pais_bd:
                print(f"\n✓ Coincidencia: '{pais_pdf['nombre']}' → '{pais_bd['descripcion']}'")
                print(f"  Códigos a actualizar:")
                print(f"    Numérico: {pais_bd.get('codigo_iso_numerico', 'NULL')} → {pais_pdf['codigo_numerico']}")
                print(f"    Alpha-2:  {pais_bd.get('codigo_iso_alpha_2', 'NULL')} → {pais_pdf['codigo_alpha2']}")
                print(f"    Alpha-3:  {pais_bd.get('codigo_iso_alpha_3', 'NULL')} → {pais_pdf['codigo_alpha3']}")
                
                if not modo_prueba:
                    if self.actualizar_pais(pais_bd['idGenDivPolitica'], 
                                          pais_pdf['codigo_numerico'],
                                          pais_pdf['codigo_alpha2'],
                                          pais_pdf['codigo_alpha3']):
                        actualizados += 1
                        print("  ✓ Actualizado en la BD")
                else:
                    actualizados += 1
                    print("  [MODO PRUEBA - No se aplicaron cambios]")
            else:
                no_encontrados.append(pais_pdf['nombre'])
                print(f"\n✗ No se encontró coincidencia para: '{pais_pdf['nombre']}'")
        
        # Resumen
        print("\n" + "="*70)
        print("RESUMEN DE ACTUALIZACIÓN")
        print("="*70)
        print(f"Países encontrados en PDF:     {len(paises_pdf)}")
        print(f"Países actualizados:           {actualizados}")
        print(f"Países no encontrados en BD:   {len(no_encontrados)}")
        
        if no_encontrados:
            print("\nPaíses del PDF no encontrados en la BD:")
            for pais in no_encontrados:
                print(f"  - {pais}")
        
        if modo_prueba:
            print("\n⚠ MODO PRUEBA ACTIVADO - No se aplicaron cambios a la BD")
            print("  Para aplicar los cambios, ejecuta con modo_prueba=False")
        else:
            print("\n✓ Cambios aplicados a la base de datos")
        
        print("="*70 + "\n")
    
    def cerrar(self):
        """Cierra la conexión a la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.conexion:
            self.conexion.close()
        print("✓ Conexión cerrada")


def main():
    """Función principal"""
    # Configuración
    PDF_PATH = "paises_iso3166.pdf"  # Cambia esto por la ruta a tu PDF
    MODO_PRUEBA = False  # Cambia a False para aplicar los cambios
    
    try:
        actualizador = ActualizadorPaisesISO()
        actualizador.procesar_actualizacion(PDF_PATH, modo_prueba=MODO_PRUEBA)
    except Exception as e:
        print(f"\n✗ Error general: {e}")
    finally:
        if 'actualizador' in locals():
            actualizador.cerrar()


if __name__ == "__main__":
    main()
