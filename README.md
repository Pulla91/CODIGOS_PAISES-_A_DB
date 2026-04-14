<<<<<<< HEAD
# CODIGOS_PAISES-_A_DB
Poyecto para parsear los cadigos de los paises desde un pdf a la base de datos en la tabla genDivPolitica de la db srd
=======
# Actualizador de Códigos ISO 3166 para Países

Aplicación Python que lee códigos ISO de países desde un archivo PDF y actualiza automáticamente la tabla `genDivPolitica` en MySQL con los códigos numérico, alpha-2 y alpha-3.

## 📋 Características

- ✅ Lectura automática de archivos PDF con información de países ISO 3166
- ✅ Extracción inteligente de códigos numéricos, Alpha-2 y Alpha-3
- ✅ Coincidencia automática de nombres (normalización de acentos y caracteres especiales)
- ✅ Modo de prueba para verificar cambios antes de aplicarlos
- ✅ Informes detallados de las actualizaciones realizadas
- ✅ Manejo robusto de errores y conexiones a MySQL

## 🔧 Requisitos

- Python 3.8 o superior
- MySQL Server
- Archivo PDF con información de países ISO 3166

## 📦 Instalación

### 1. Instalar dependencias

```powershell
pip install -r requirements.txt
```

Las dependencias incluyen:
- `pdfplumber`: Para lectura de archivos PDF
- `mysql-connector-python`: Para conexión con MySQL
- `python-dotenv`: Para gestión de variables de entorno
- `Pillow`: Requerido por pdfplumber

### 2. Configurar base de datos

Crea un archivo `.env` basado en `.env.example`:

```powershell
copy .env.example .env
```

Edita el archivo `.env` con tus credenciales:

```env
DB_HOST=localhost
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
DB_NAME=tu_base_datos
```

## 📊 Estructura de la Tabla

La tabla `genDivPolitica` debe tener los siguientes campos:

```sql
CREATE TABLE genDivPolitica (
    id INT PRIMARY KEY AUTO_INCREMENT,
    descripcion VARCHAR(255),          -- Nombre del país
    codigo_iso_numerico VARCHAR(3),    -- Código numérico (ej: 032)
    codigo_iso_alpha_2 VARCHAR(2),     -- Código Alpha-2 (ej: AR)
    codigo_iso_alpha_3 VARCHAR(3),     -- Código Alpha-3 (ej: ARG)
    nivel INT,                         -- Nivel (1 para países)
    tipo_division VARCHAR(50)          -- Tipo (ej: 'PAIS')
    -- ... otros campos
);
```

## 📄 Formato del PDF

El PDF debe contener información de países en uno de estos formatos:

**Formato 1 (con espacios):**
```
ARGENTINA    032    AR    ARG
BOLIVIA      068    BO    BOL
BRASIL       076    BR    BRA
```

**Formato 2 (con delimitadores):**
```
ARGENTINA,032,AR,ARG
BOLIVIA,068,BO,BOL
BRASIL,076,BR,BRA
```

## 🚀 Uso

### Ejecución en Modo Prueba

Primero, ejecuta en modo prueba para ver qué cambios se aplicarían sin modificar la base de datos:

```powershell
python actualizar_paises_iso.py
```

Por defecto, el script está en modo prueba (`MODO_PRUEBA = True`).

### Aplicar Cambios

Para aplicar los cambios a la base de datos, edita el archivo [actualizar_paises_iso.py](actualizar_paises_iso.py):

```python
# En la función main(), cambia:
MODO_PRUEBA = False  # Cambia a False para aplicar los cambios
PDF_PATH = "tu_archivo.pdf"  # Ruta a tu PDF
```

Luego ejecuta:

```powershell
python actualizar_paises_iso.py
```

### Uso Programático

También puedes usar la clase `ActualizadorPaisesISO` en tus propios scripts:

```python
from actualizar_paises_iso import ActualizadorPaisesISO

actualizador = ActualizadorPaisesISO()
actualizador.procesar_actualizacion("paises.pdf", modo_prueba=False)
actualizador.cerrar()
```

## 📝 Ejemplo de Salida

```
======================================================================
ACTUALIZACIÓN DE CÓDIGOS ISO DE PAÍSES
======================================================================

1. Leyendo información del PDF...
✓ PDF abierto: 5 páginas encontradas
  Encontrado: Argentina - Num: 032, A2: AR, A3: ARG
  Encontrado: Bolivia - Num: 068, A2: BO, A3: BOL
  Encontrado: Brasil - Num: 076, A2: BR, A3: BRA

✓ Total de países encontrados: 3

2. Obteniendo países de la base de datos...
✓ 10 países encontrados en la base de datos

3. Procesando actualizaciones...
----------------------------------------------------------------------

✓ Coincidencia: 'Argentina' → 'Argentina'
  Códigos a actualizar:
    Numérico: NULL → 032
    Alpha-2:  NULL → AR
    Alpha-3:  NULL → ARG
  ✓ Actualizado en la BD

======================================================================
RESUMEN DE ACTUALIZACIÓN
======================================================================
Países encontrados en PDF:     3
Países actualizados:           3
Países no encontrados en BD:   0

✓ Cambios aplicados a la base de datos
======================================================================
```

## 🔍 Características Avanzadas

### Normalización de Nombres

El script normaliza automáticamente nombres de países para mejorar las coincidencias:
- Elimina acentos (á → a, é → e, etc.)
- Convierte a minúsculas
- Elimina caracteres especiales
- Coincidencias parciales (si un nombre contiene al otro)

### Manejo de Errores

- Conexión a base de datos con mensajes claros de error
- Validación de formato de PDF
- Rollback automático en caso de errores
- Informes detallados de países no encontrados

## 🛠️ Personalización

### Modificar Patrones de Extracción

Si tu PDF tiene un formato diferente, modifica el método `extraer_info_pais()` en [actualizar_paises_iso.py](actualizar_paises_iso.py):

```python
def extraer_info_pais(self, linea: str) -> Dict:
    # Añade tus propios patrones regex aquí
    patron_personalizado = r'tu_patron_regex'
    # ...
```

### Ajustar Lógica de Coincidencia

Personaliza `buscar_coincidencia()` para ajustar cómo se emparejan los nombres:

```python
def buscar_coincidencia(self, nombre_pdf: str, paises_bd: List[Dict]) -> Dict:
    # Modifica la lógica de coincidencia según tus necesidades
    # ...
```

## ⚠️ Consideraciones

- **Respaldo**: Haz un respaldo de tu base de datos antes de ejecutar en modo producción
- **Verificación**: Siempre ejecuta primero en modo prueba
- **Codificación**: El script maneja UTF-8 y caracteres especiales correctamente
- **Permisos**: Asegúrate de tener permisos UPDATE en la tabla genDivPolitica

## 📞 Solución de Problemas

### Error de conexión a MySQL
```
✗ Error al conectar a la base de datos: Access denied for user...
```
**Solución**: Verifica las credenciales en tu archivo `.env`

### No se encuentra el PDF
```
✗ Error: No se encontró el archivo paises_iso3166.pdf
```
**Solución**: Verifica que el archivo PDF esté en el mismo directorio o proporciona la ruta completa

### No se encuentran países en el PDF
```
✗ No se encontraron países en el PDF
```
**Solución**: Verifica que el formato del PDF coincida con los patrones esperados. Puedes ajustar los patrones regex en el método `extraer_info_pais()`

### Países no coinciden
```
✗ No se encontró coincidencia para: 'United States'
```
**Solución**: Verifica que el nombre en la BD sea similar (ej: "Estados Unidos"). Puedes ajustar la función `buscar_coincidencia()` o actualizar manualmente los nombres en la BD

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👨‍💻 Autor

Desarrollado como herramienta de actualización de datos geográficos ISO 3166.
>>>>>>> 2b7c127380c1b6851d22bbf00e74cea375cbc0a5
