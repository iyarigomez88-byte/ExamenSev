import os, json, secrets
from pathlib import Path
from collections import Counter
from tkinter import filedialog, messagebox
import customtkinter as c
import atenea as core

os.chdir(Path(__file__).resolve().parent)
c.set_appearance_mode("light")
navy="#142F46"
teal="#08776C"
def read(p):
    return json.loads(Path(p).read_text("utf-8-sig"))
def save(p,data):
    p=Path(p)
    temp=p.with_suffix(".tmp")
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),"utf8")
    temp.replace(p)
def label(parent,text,size=14,color=navy):
    c.CTkLabel(parent,text=text,text_color=color,font=("Segoe UI",size,"bold" if size>15 else "normal"),wraplength=570,justify="left").pack(anchor="w",padx=16,pady=5)
def button(parent,title,fn,color=teal):
    b=c.CTkButton(parent,text=title,command=fn,fg_color=color,hover_color="#195779",height=36,anchor="w",font=("Segoe UI",14,"bold"))
    b.pack(fill="x",padx=14,pady=4)
    return b
def field(parent,name,value=""):
    label(parent,name)
    e=c.CTkEntry(parent,height=32)
    e.pack(fill="x",padx=16)
    e.insert(0,str(value))
    return e

class Desk(c.CTk):
    def __init__(self):
        super().__init__()
        self.title("Atenea   /   Aula")
        self.geometry("980x700")
        self.minsize(830,530)
        self.configure(fg_color="#EEF3F6")
        self.bank=read("local.json" if Path("local.json").exists() else "banco.json")
        self.n,self.cols=30,5
        self.folder=None
        self.results={}
        self.pick={q["id"] for q in self.bank[:12]}
        side=c.CTkFrame(self,fg_color=navy,corner_radius=0,width=225)
        side.pack(side="left",fill="y")
        side.pack_propagate(False)
        label(side," ",12)
        label(side,"ATENEA",28,"white")
        label(side,"AULA   /   WINDOWS",12,"#87E6CF")
        self.pages=[self.questions,self.generate,self.room,self.scan,self.stats]
        self.names=["Banco de preguntas","Generar examen","Organizar salón","Calificar examen","Consultar resultados"]
        self.links=[button(side,f"{i+1:02}   {name}",lambda i=i:self.show(i),navy) for i,name in enumerate(self.names)]
        self.status=c.CTkLabel(side,text="Sin lote activo",text_color="white")
        self.status.pack(pady=14)
        button(side,"Abrir lote guardado",self.load,"#28516A")
        self.body=None
        self.show(0)

    def report_callback_exception(self,typ,err,tb):
        messagebox.showerror("Atenea",str(err))

    def show(self,i):
        if self.body: self.body.destroy()
        for j,b in enumerate(self.links): b.configure(fg_color=teal if j==i else navy)
        self.body=c.CTkScrollableFrame(self,fg_color="white",corner_radius=16)
        self.body.pack(fill="both",expand=True,padx=24,pady=24)
        label(self.body,self.names[i],26)
        self.pages[i]()

    def questions(self):
        p=self.body
        button(p,"+   Nuevo reactivo",self.edit)
        search=field(p,"Filtrar por tema, pregunta o distractor")
        box=c.CTkFrame(p,fg_color="transparent")
        box.pack(fill="x")
        def refresh(*args):
            for w in box.winfo_children(): w.destroy()
            for q in self.bank:
                if search.get().casefold() in json.dumps(q,ensure_ascii=False).casefold():
                    label(box,q["pregunta"])
                    button(box,q["tema"]+"    /    Editar",lambda q=q:self.edit(q),navy)
        search.bind("<KeyRelease>",refresh)
        refresh()

    def edit(self,q=None):
        self.body.destroy()
        p=self.body=c.CTkScrollableFrame(self,fg_color="white")
        p.pack(fill="both",expand=True,padx=24,pady=24)
        old=q or {}
        topic=field(p,"Tema",old.get("tema",""))
        prompt=field(p,"Pregunta",old.get("pregunta",""))
        values=sorted(old.get("opciones",[{}]*4),key=lambda o:o.get("tipo") is not None)
        opts=[]
        for i,o in enumerate(values):
            a=field(p,"Respuesta correcta" if not i else f"Distractor {i}",o.get("texto",""))
            b=field(p,"Posible causa del error",o.get("tipo","")) if i else None
            opts.append((a,b))
        def commit(delete=False):
            bank=self.bank.copy()
            if delete:
                if not messagebox.askyesno("Eliminar","¿Quitar este reactivo del banco local?"): return
                bank.remove(q)
            else:
                choices=[dict(texto=a.get().strip(),tipo=b.get().strip() if b else None) for a,b in opts]
                if not topic.get().strip() or not prompt.get().strip() or len({a["texto"].casefold() for a in choices})!=4 or any(not a["texto"] or a["tipo"]=="" for a in choices):
                    raise ValueError("Completa todos los campos y usa opciones distintas.")
                item=dict(id=old.get("id",secrets.token_hex(4)),tema=topic.get().strip(),pregunta=prompt.get().strip(),correcta=choices[0]["texto"],opciones=choices)
                if q: bank[bank.index(q)]=item
                else: bank.append(item)
            save("local.json",bank)
            self.bank=bank
            self.show(0)
        button(p,"Guardar",commit)
        if q: button(p,"Eliminar",lambda:commit(True),"#953D38")
        button(p,"Volver",lambda:self.show(0),navy)

    def generate(self):
        p=self.body
        n=field(p,"Alumnos · 1 a 100",self.n)
        label(p,f"Reparto en zigzag  /  {self.cols} columnas. Selecciona entre 2 y 12 preguntas.")
        for q in self.bank:
            k=q["id"]
            check=c.CTkCheckBox(p,text=q["pregunta"],command=lambda k=k:self.pick.symmetric_difference_update({k}))
            check.pack(anchor="w",padx=14,pady=8)
            if k in self.pick: check.select()
        def create():
            self.n=int(n.get())
            folder=core.generar([q for q in self.bank if q["id"] in self.pick],self.n,self.cols)
            save(folder/"salon.json",self.cols)
            self.activate(folder)
            os.startfile(str(folder.resolve()))
        button(p,"Generar PDF y abrir carpeta",create)

    def room(self):
        p=self.body
        n=field(p,"Alumnos",self.n)
        cols=field(p,"Columnas · de 1 a 10",self.cols)
        def apply():
            a,b=int(n.get()),int(cols.get())
            if not (1<=a<=100 and 1<=b<=10): raise ValueError("Revisa alumnos y columnas.")
            self.n,self.cols=a,b
            self.show(2)
        button(p,"Aplicar al próximo examen",apply)
        label(p,"PIZARRÓN    /    Reparto en zigzag",17)
        grid=c.CTkFrame(p,fg_color="transparent")
        grid.pack()
        for i in range(self.n):
            r,s=divmod(i,self.cols)
            c.CTkLabel(grid,text=f"V{i+1:02}",width=47,height=35,corner_radius=6,fg_color="#D8F3EB" if r%2==0 else "#DCEAF7").grid(row=r,column=self.cols-1-s if r%2 else s,padx=2,pady=3)

    def load(self):
        path=filedialog.askdirectory(title="Carpeta con claves.json")
        if path:self.activate(Path(path))

    def activate(self,path):
        keys=read(path/"claves.json")
        data=read(path/"resultados.json") if (path/"resultados.json").exists() else {}
        self.folder,self.keys,self.results=path,keys,data
        self.status.configure(text="Lote   "+path.name)
        self.show(3)

    def scan(self):
        if not self.folder:return label(self.body,"Genera un examen o abre la carpeta de un lote.")
        label(self.body,"Verifica las marcas con la hoja original. Los folios repetidos se omiten.")
        def batch():
            for f in filedialog.askopenfilenames(filetypes=[("Fotografías","*.png *.jpg *.jpeg")]):
                try:
                    r=core.leer(core.cv2.imdecode(core.np.fromfile(f,core.np.uint8),1),self.keys)
                    code=r["folio"]
                    if code in self.results:raise ValueError("Folio repetido")
                    self.store(code,r)
                    row(code,r)
                except Exception as e:label(self.body,Path(f).name+" · "+str(e),14,"#A22C28")
                self.update_idletasks()
        def row(code,r):
            pending=r["revisar"]
            title="Revisar "+str(pending) if pending else "Nota preliminar "+str(r["nota_preliminar"])
            button(self.body,code+"    /    "+title,lambda:self.review(code),"#975400" if pending else teal)
        button(self.body,"Seleccionar fotografías",batch,navy)
        for code,r in self.results.items():row(code,r)

    def store(self,code,r):
        data={**self.results,code:r}
        save(self.folder/"resultados.json",data)
        self.results=data

    def review(self,code):
        r=self.results[code]
        for w in self.body.winfo_children():w.destroy()
        label(self.body,code+"   /   Verificar con el original",19)
        menus=[]
        for i,q in enumerate(self.keys[code]):
            label(self.body,f'{i+1}. '+q["pregunta"])
            m=c.CTkOptionMenu(self.body,values=["?","A","B","C","D","Omisión"])
            m.set(r["detalle"][i].get("letra","?"))
            m.pack(anchor="w",padx=16)
            menus.append(m)
        def confirm():
            rows=[]
            for i,(q,m) in enumerate(zip(self.keys[code],menus)):
                a=m.get()
                if a=="?": raise ValueError("Resuelve todas las dudas.")
                o=q["opciones"][core.ABC.index(a)] if a in core.ABC else dict(texto=None,tipo="Omisión")
                rows.append(dict(numero=i+1,id=q["id"],tema=q["tema"],letra=a,marcada=o["texto"],correcta=q["correcta"],hipotesis=o["tipo"]))
            hits=sum(x["marcada"]==x["correcta"] for x in rows)
            self.store(code,dict(folio=code,detalle=rows,revisar=[],aciertos_confirmados=hits,nota_preliminar=round(10*hits/len(rows),2),revision_manual=True))
            self.show(3)
        button(self.body,"Guardar revisión · omisión vale cero",confirm)
        button(self.body,"Cancelar",lambda:self.show(3),navy)

    def stats(self):
        p=self.body
        total,hits,errors=Counter(),Counter(),Counter()
        label(p,"Resultados preliminares · se excluyen hojas pendientes del cálculo.")
        for code,r in self.results.items():
            label(p,code+"    /    "+("Pendiente" if r["revisar"] else str(r["nota_preliminar"])))
            if r["revisar"]:continue
            for d in r["detalle"]:
                total[d["tema"]]+=1
                if d["marcada"]==d["correcta"]:hits[d["tema"]]+=1
                else:errors[d["hipotesis"]]+=1
        if not total:return label(p,"Sin hojas completas en el lote actual.")
        label(p,"Aciertos por tema",19)
        for t,n in total.items():label(p,f"{t}    {hits[t]}/{n}   ·   {hits[t]/n:.0%}")
        label(p,"Posibles causas de error",19)
        for t,n in errors.most_common():label(p,f"{t}   ·   {n}")

if __name__=="__main__":
    Desk().mainloop()
