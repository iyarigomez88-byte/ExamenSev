# Atenea | Evaluación en papel desde Windows

**Un salón, versiones distintas y una clave por folio.** Prototipo de Iyari Gómez para reducir el tiempo que lleva revisar exámenes. Funciona localmente después de instalar las dependencias.

## Inicio rápido
Con Python 3.11 o 3.12 para Windows y Tcl/Tk instalado, descomprime el proyecto en una carpeta con permisos de escritura y abre Iniciar.cmd. El primer arranque necesita internet para instalar paquetes. También puedes ejecutar estos comandos desde PowerShell.

~~~powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe escritorio.py
~~~

## Primera sesión

1. **Banco de preguntas.** Filtra por tema o distractor. Los cambios se guardan en local.json. Usa enunciados breves y cuatro respuestas distintas.
2. **Organizar salón.** Define alumnos y columnas. El plano se llena en zigzag desde la izquierda. La última fila puede quedar incompleta.
3. **Generar examen.** Selecciona de 2 a 12 preguntas para 1 a 100 estudiantes. Cada par de páginas del PDF incluye un cuestionario y su hoja OMR. El motor compara 16 candidatos por asiento, dando más peso a evitar preguntas en la misma posición que a evitar letras iguales. Considera vecinos laterales y diagonales. No garantiza cero coincidencias.
4. **Calificar examen.** Abre el lote correspondiente y selecciona varias fotos JPG o PNG. Pulsa un folio para cotejar las letras con el original. El ámbar indica dudas. Las omisiones confirmadas cuentan como cero y los duplicados se omiten.
5. **Consultar resultados.** Revisa aciertos por tema y frecuencia de distractores. Los reportes incluyen lecturas automáticas completas y revisiones manuales. Las causas propuestas son hipótesis.

## Prueba sin impresora

Ejecuta prueba.py con el Python del entorno virtual. Abre la carpeta que imprime el script desde «Abrir lote guardado» y carga ejemplo.png. Debe dar 10. Ejecuta prueba_gui.py para probar la revisión y persistencia en un lote temporal.

## Piloto pendiente

Imprime en carta al 100 %. Cruza lápiz HB, pluma azul y negra con luz lateral y uniforme, papel plano y ligeramente doblado, a 30 y 40 cm. Registra lecturas correctas del QR al primer intento, errores sin alerta, revisiones y tiempo total frente al cotejo manual. Usa datos ficticios. No uses calificaciones sin verificar.

## Privacidad y límites

Los lotes, claves y resultados son archivos locales sin cifrar. Guárdalos en una carpeta privada. No compartas fotos ni claves. La aplicación no copia las fotos ni las transmite. El lector es experimental y solo admite su plantilla. No incluye cámara en vivo, sincronización, plano irregular ni instalador ejecutable.
