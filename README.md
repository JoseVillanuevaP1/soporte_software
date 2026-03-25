# Soporte Over - Installer (Shalom)

![Soporte Shalom](assets/logo_soporte.png)

Una aplicación de escritorio optimizada diseñada en **Python (PyQt5)** para centralizar y agilizar la instalación de drivers y mantenimientos de impresión (Barcode, Zebra, Ticketera XPrinter/Epson y Pinpad) para los técnicos de soporte.

## ✨ Características Principales
Esta versión (v1.0.0+) se refactorizó para cambiar un modelo monolítico pesado (~250MB) por un cliente ultra-ligero y asíncrono (~38MB).

- ☁️ **Descarga Bajo Demanda:** Los drivers pesados ya no se incluyen localmente. Al dar clic en un instalador, la app lo descarga en tiempo real desde el `qafileserver` mostrando una barra de progreso.
- 📦 **Extracción ZIP Inteligente:** Soporte nativo para descargar paquetes `.zip`, extraerlos temporalmente de forma silenciosa y ejecutar el `.exe` interior, ahorrando drásticamente el ancho de banda del servidor VPN/QA.
- 🔄 **Auto-Actualización (Hot-swap):** Al iniciar, verifica remotamente un `version.json`. Si hay una nueva versión autorizada, se descarga a sí misma y se reinicia en 2 segundos, garantizando que todos los técnicos usen el mismo ejecutable.
- 🛠️ **Módulo de Mantenimiento PowerShell:** Interfaz conectada a un `.ps1` que busca y elimina automáticamente puertos fantasma (WSD/USB desconectados), impresoras erróneas y vacía la caché del Spooler de impresión para resolver problemas rápidamente.

---

## 🏗️ Requisitos y Compilación

Este proyecto usa **PyInstaller** para generar su ejecutable independiente para Windows.

### Prerrequisitos
- Python 3.10 o superior (64-bits).
- Instalación de módulos listados (vía cmd/PowerShell):
  ```bash
  pip install PyQt5 pyinstaller
  ```

### Generar el Ejecutable (`.exe`)
Ejecuta el siguiente comando en la raíz del proyecto para limpiar la caché de builds anteriores e inyectar los recursos nuevos:

```bash
py -m PyInstaller Soporte_Over.spec --clean
```

El ejecutable final optimizado aparecerá en la carpeta `/dist/Soporte_Over.exe`.

---

## 🌐 Estructura del Servidor de Archivos (QA Server)

Para que las descargas funcionen, el servidor (`https://qafileserver.shalomcontrol.com/`) debe alojar la siguiente estructura de carpetas y archivos con esos nombres exactos:

```text
📁 /files
 ├── 📁 /app
 │   └── version.json       <-- Regula si hay actualizaciones de Soporte_Over.exe
 │   └── Soporte_Over.exe   <-- El nuevo ejecutable compilado cuando actualices
 │
 └── 📁 /installers
     ├── barcode.zip        <-- Driver completo de Barcode
     ├── zsu.zip            <-- Zebra Setup Utilities
     ├── browser.zip        <-- Zebra Browser Print
     ├── xprinter.zip       <-- Driver Ticketera XPrinter
     ├── epson_ii.zip       <-- Driver Ticketera Epson II
     └── epson_iii.zip      <-- Driver Ticketera Epson III
```

_Nota: El driver del **Pinpad** actualmente redirige al navegador vía Google Drive externo por conveniencia manual, pero está diseñado para poder absorberse al file server si es necesario modificando `modules/pinpad.py`._

---
**Shalom Control - Soporte IT**
