"""Helper unico de red via curl (subprocess), compartido por coords y actualizar_origenes_web
(ronda 4 E4: antes el mismo patron curl -sL con manejo de rc/timeout se duplicaba en
coords.resolver_enlace y actualizar_origenes_web.principal). curl sigue siendo la via
elegida (aprobada por linter/usuario en rondas previas); aqui solo se unifica la invocacion.
"""
import subprocess


def curl(args, max_time=None, timeout=None, capturar=True):
    """Ejecuta 'curl -sL' con los argumentos dados y devuelve el CompletedProcess.
    max_time: --max-time de curl (segundos). timeout: timeout del subprocess. capturar:
    capture_output/text (False para descargas a archivo con -o, salida en pantalla)."""
    cmd = ['curl', '-sL']
    if max_time:
        cmd += ['--max-time', str(max_time)]
    cmd += args
    return subprocess.run(cmd, capture_output=capturar, text=capturar, timeout=timeout)
