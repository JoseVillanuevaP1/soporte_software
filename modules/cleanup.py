import subprocess
from utils.logger import log

def run():
    log("Limpieza de impresoras iniciada")
    subprocess.run(
        ["powershell", "-Command",
         "Get-Printer | Where {$_.Name -match 'Copy'} | Remove-Printer"],
        shell=True
    )
    log("Limpieza finalizada")
