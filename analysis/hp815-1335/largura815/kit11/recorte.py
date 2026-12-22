import fitz, numpy as np
def raster(doc,d,y,h):
 p=doc[0]
 x=round(p.rect.width/144,5)-2
 mat=fitz.Matrix(d/72,0,0,d/72,-x*d,-y*d)
 clip=fitz.Rect(x*72,y*72,(x+4)*72,(y+h)*72)
 g=p.get_pixmap(matrix=mat,clip=clip,colorspace=fitz.csGRAY)
 b=np.frombuffer(g.samples,np.uint8).reshape(g.height,g.width)
 a=b[-g.y:round(d*h)-g.y,-g.x:4*d-g.x].copy()
 assert a.shape==(round(d*h),4*d),(x,y,g.x,g.y,g.width,g.height)
 return a
def pair(doc,d):return [raster(doc,d,4.2,4),raster(doc,d,19.5,2.5)]
