from escritorio import *
from tempfile import TemporaryDirectory
with TemporaryDirectory() as t:
    w=Desk()
    w.withdraw()
    original=Path.cwd()
    os.chdir(t)
    folder=core.generar(w.bank,7,3)
    w.activate(folder)
    code=next(iter(w.keys))
    w.store(code,dict(revisar=[1],detalle=[{} for q in w.bank]))
    w.review(code)
    for widget in w.body.winfo_children():
        if isinstance(widget,c.CTkOptionMenu):widget.set("A")
    for widget in w.body.winfo_children():
        if isinstance(widget,c.CTkButton) and widget.cget("text").startswith("Guardar"):
            widget.invoke()
            break
    w.activate(folder)
    assert w.results[code]["revision_manual"]
    w.show(4)
    w.update()
    w.destroy()
    os.chdir(original)
    print("GUI OK")

