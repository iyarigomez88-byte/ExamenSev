from atenea import *
import pypdfium2 as pdf
folder=generar()
keys=json.loads((folder/"claves.json").read_text("utf8"))
doc=pdf.PdfDocument(folder/"examenes.pdf")
assert len(doc)==60 and len(keys)==30
for n,(code,qs) in enumerate(keys.items()):
    img=doc[2*n+1].render(scale=2).to_numpy().copy()
    for i,q in enumerate(qs):
        j=next(k for k,o in enumerate(q["opciones"]) if o["texto"]==q["correcta"])
        cv2.circle(img,tuple(2*v for v in pos(i,j)),15,(0,0,0),-1)
    if n==0:
        cv2.imwrite(str(folder/"ejemplo.png"),img)
        double=img.copy()
        cv2.circle(double,tuple(2*v for v in pos(i,(j+1)%4)),15,(0,0,0),-1)
        r=leer(double,keys)
        assert r["nota_preliminar"] is None and r["revisar"]==[len(qs)]
        M=cv2.getPerspectiveTransform(np.float32(corners)*2,np.float32([[98,110],[1090,80],[1150,1490],[70,1510]]))
        img=cv2.warpPerspective(img,M,(1224,1584),borderValue=(255,255,255))
    r=leer(img,keys)
    assert r["folio"]==code and r["nota_preliminar"]==10,r
print("OK",folder)
