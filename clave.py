"""La clave de Garmin: se pide en una ventana y se guarda en el almacén de contraseñas del ordenador
(Administrador de credenciales en Windows, Llavero en Mac). Nunca se muestra ni pasa por el chat.

  uv run clave.py            # dice si hay una clave guardada, sin enseñarla
  uv run clave.py olvidar    # la borra de este ordenador
"""
import os
import pathlib
import sys
import webbrowser

import keyring
from keyring.errors import KeyringError, PasswordDeleteError

SERVICIO, USUARIO = "Garmin Personal API", "clave"  # los demás proyectos de Automatrillo la buscan con estos nombres
PAGINA = "https://connect.garmin.com/app/settings/personalApiToken"
AQUI = pathlib.Path(__file__).parent


def del_archivo():
    """La otra opción: la clave escrita en el archivo .env. Si está vacío, se usa la ventana."""
    for nombre in (".env", ".env.txt"):  # el Bloc de notas a veces añade .txt
        archivo = AQUI / nombre
        if archivo.exists():
            for linea in archivo.read_text(encoding="utf-8-sig").splitlines():
                nombre_clave, _, valor = linea.partition("=")
                valor = valor.strip().strip("\"'")
                if nombre_clave.strip() == "GARMIN_API_KEY" and valor:
                    return valor
    return os.environ.get("GARMIN_API_KEY")


def guardada():
    try:
        return keyring.get_password(SERVICIO, USUARIO)
    except KeyringError:
        return None


def guarda(clave):
    try:
        keyring.set_password(SERVICIO, USUARIO, clave)
        print("Clave guardada en el almacén de contraseñas de este ordenador.")
    except KeyringError:
        print("No he podido guardar la clave: la uso solo esta vez.")


def olvida():
    try:
        keyring.delete_password(SERVICIO, USUARIO)
        print("Clave borrada de este ordenador. Bórrala también en Garmin: " + PAGINA)
    except PasswordDeleteError:
        print("No había ninguna clave guardada.")


def pregunta(aviso=""):
    """Abre la ventana y devuelve la clave, o None si la persona cancela o pasan 15 minutos."""
    try:
        import tkinter as tk

        if sys.platform == "win32":  # para que no se vea borrosa
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        ventana = tk.Tk()
    except Exception as error:  # sin pantalla, o Python sin ventanas
        sys.exit(f"No puedo abrir la ventana para pedir la clave ({type(error).__name__}). Pon la clave en el archivo .env")
    respuesta = []

    def acepta(_evento=None):
        if campo.get().strip():
            respuesta.append(campo.get().strip())
            ventana.destroy()

    ventana.title("Tu clave de Garmin")
    ventana.resizable(False, False)
    marco = tk.Frame(ventana, padx=28, pady=22)
    marco.pack()
    letra = ("Segoe UI" if sys.platform == "win32" else "Helvetica", 11)
    if aviso:
        tk.Label(marco, text=aviso, font=letra, fg="#b3261e", wraplength=460, justify="left").pack(anchor="w", pady=(0, 10))
    tk.Label(marco, text="1. Crea tu clave en la página de Garmin y cópiala.", font=letra).pack(anchor="w")
    tk.Button(marco, text="Abrir la página de Garmin", font=letra, command=lambda: webbrowser.open(PAGINA)).pack(anchor="w", pady=(6, 16))
    tk.Label(marco, text="2. Pégala aquí:", font=letra).pack(anchor="w")
    campo = tk.Entry(marco, show="•", width=48, font=letra)
    campo.pack(anchor="w", pady=(6, 10), ipady=4)
    tk.Label(marco, text="Se guarda en el almacén de contraseñas de tu ordenador, no en el chat.", font=(letra[0], 9), fg="#555").pack(anchor="w")
    botones = tk.Frame(marco)
    botones.pack(anchor="e", pady=(16, 0))
    tk.Button(botones, text="Cancelar", font=letra, command=ventana.destroy).pack(side="left", padx=(0, 8))
    tk.Button(botones, text="Guardar", font=letra, command=acepta, default="active").pack(side="left")
    ventana.bind("<Return>", acepta)
    ventana.bind("<Escape>", lambda _evento: ventana.destroy())
    ventana.after(15 * 60 * 1000, ventana.destroy)
    ventana.eval("tk::PlaceWindow . center")
    ventana.attributes("-topmost", True)
    ventana.lift()
    ventana.after(200, campo.focus_force)
    ventana.mainloop()
    return respuesta[0] if respuesta else None


if __name__ == "__main__":
    for salida in (sys.stdout, sys.stderr):
        salida.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["olvidar"]:
        olvida()
    else:
        print("Hay una clave guardada." if guardada() else "No hay ninguna clave guardada.")
