import json, random, secrets, sys
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
import qrcode
import numpy as np
import cv2

ABC = "ABCD"
corners = [(36,36),(576,36),(576,756),(36,756)]
def pos(i,j):
    return 200+j*82, 252+i*40

def generar(bank=None,total=30,cols=5):
    if not 1<=total<=100 or not 1<=cols<=10: raise ValueError("Usa 1–100 alumnos y 1–10 columnas")
    if bank is None:
        bank=json.loads(Path("banco.json").read_text("utf-8-sig"))
    if not 1<=len(bank)<=12 or len({q["id"] for q in bank})!=len(bank):
        raise ValueError("Usa 1 a 12 reactivos con ID único")
    for q in bank:
        opts=q["opciones"]
        if (len(opts)!=4 or len({o["texto"] for o in opts})!=4 or
            [o["texto"] for o in opts if o["tipo"] is None]!=[q["correcta"]] or
            not q["tema"] or any(o["tipo"]=="" for o in opts)):
            raise ValueError(q["id"])
    if len(bank)==1:
        raise ValueError("Se necesitan al menos dos reactivos para 30 versiones")
    folder=Path(secrets.token_hex(4))
    folder.mkdir()
    c=Canvas(str(folder/"examenes.pdf"),pagesize=(612,792))
    def label(x,y,s,size=12,bold=False,width=510):
        font="Helvetica-Bold" if bold else "Helvetica"
        if c.stringWidth(s,font,size)>width:
            raise ValueError("Acorta el texto: "+s)
        c.setFont(font,size)
        c.drawString(x,792-y,s)
    keys={}
    seen=set()
    seats={}
    for n in range(1,total+1):
        row,col=divmod(n-1,cols)
        if row%2: col=cols-1-col
        near=[v for (r,s),v in seats.items() if abs(row-r)<=1 and abs(col-s)<=1]
        def cost(qs):
            def key(q): return next(i for i,o in enumerate(q["opciones"]) if o["tipo"] is None)
            return sum(4*(a["id"]==b["id"])+(key(a)==key(b)) for v in near for a,b in zip(v,qs))
        choices=[]
        code=f"{folder.name}-V{n:02}"
        while len(choices)<16:
            qs=[dict(q,opciones=random.sample(q["opciones"],4)) for q in random.sample(bank,len(bank))]
            sig=json.dumps(qs)
            if sig not in seen:
                choices.append(qs)
        qs=min(choices,key=cost)
        seen.add(json.dumps(qs))
        seats[row,col]=qs
        keys[code]=qs
        c.setFillColorRGB(.05,.23,.34)
        label(48,62,"ATENEA    /    Evaluación",21,True)
        label(432,60,code,11)
        label(432,77,f"Fila {row+1}   Lugar {col+1}",10)
        label(48,94,"Resuelve cada problema y marca una opción en la hoja del mismo folio.")
        c.setFillColorRGB(0,0,0)
        for i,q in enumerate(qs):
            y=143+i*min(84,570//len(qs))
            label(48,y,f'{i+1}.  '+q["pregunta"],12,True)
            for j,o in enumerate(q["opciones"]):
                label(62+125*j,y+23,ABC[j]+") "+o["texto"],11,width=120)
        c.showPage()
        for x,y in corners:
            c.rect(x-9,792-y-9,18,18,fill=1,stroke=0)
        c.drawImage(ImageReader(qrcode.make(code).convert("RGB")),432,642,96,96)
        label(66,89,"ATENEA   /   Respuestas",19,True)
        label(66,116,code,13)
        label(66,153,"Nombre __________________________________________")
        label(66,182,"Rellena un solo círculo por fila con tinta oscura. Conserva las cuatro esquinas.",11)
        for j,a in enumerate(ABC):
            label(pos(0,j)[0]-5,220,a,14,True)
        for i in range(len(qs)):
            label(116,pos(i,0)[1]+4,str(i+1),12,True)
            for j in range(4):
                x,y=pos(i,j)
                c.circle(x,792-y,9)
        c.showPage()
    c.save()
    (folder/"claves.json").write_text(json.dumps(keys,ensure_ascii=False),"utf8")
    return folder

def leer(img,keys):
    if img is None:
        raise ValueError("Foto ilegible")
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    mask=cv2.threshold(g,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]
    cnt=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
    candidates=[]
    for contour in cnt:
        x,y,w,h=cv2.boundingRect(contour)
        area=cv2.contourArea(contour)
        if .00014*g.size<area<.003*g.size and .55<w/h<1.8 and area>.56*w*h:
            candidates.append((x+w/2,y+h/2))
    if len(candidates)<4:
        raise ValueError("Repite la foto con las cuatro marcas visibles")
    H,W=g.shape
    src=[min(candidates,key=lambda p:(p[0]-x)**2+(p[1]-y)**2) for x,y in [(0,0),(W,0),(W,H),(0,H)]]
    for k in range(4):
        M=cv2.getPerspectiveTransform(np.float32(src[k:]+src[:k]),np.float32(corners)*2)
        page=cv2.warpPerspective(g,M,(1224,1584))
        code=cv2.QRCodeDetector().detectAndDecode(page[90:320,830:1090])[0]
        if code in keys:
            break
    else:
        raise ValueError("QR desconocido o ilegible. Verifica lote y foto.")
    rows=[]
    correct=0
    pending=[]
    for i,q in enumerate(keys[code]):
        levels=[]
        for j in range(4):
            x,y=pos(i,j)
            levels.append(float(np.mean(page[2*y-8:2*y+8,2*x-8:2*x+8]<145)))
        marks=[j for j,v in enumerate(levels) if v>.65]
        if len(marks)!=1 or any(.10<v<=.65 for v in levels):
            pending.append(i+1)
            rows.append(dict(numero=i+1,estado="Revisar",id=q["id"]))
            continue
        j=marks[0]
        o=q["opciones"][j]
        correct+=int(o["texto"]==q["correcta"])
        rows.append(dict(numero=i+1,id=q["id"],tema=q["tema"],letra=ABC[j],
                         marcada=o["texto"],correcta=q["correcta"],hipotesis=o["tipo"]))
    return dict(folio=code,aciertos_confirmados=correct,revisar=pending,
                nota_preliminar=None if pending else round(10*correct/len(rows),2),detalle=rows)

if __name__=="__main__":
    if len(sys.argv)==1:
        print(generar())
    else:
        keys=json.loads((Path(sys.argv[1])/"claves.json").read_text("utf8"))
        print(json.dumps(leer(cv2.imdecode(np.fromfile(sys.argv[2],np.uint8),1),keys),ensure_ascii=False,indent=2))


