#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DXF (UTM) -> KML (WGS84) Converter
pip install ezdxf pyproj
Examples:
  python dxf_to_kml.py survey.dxf
  python dxf_to_kml.py survey.dxf --zone 39 --hemisphere N --output out.kml
"""
import argparse, math, sys
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree
from xml.dom import minidom

try:
    import ezdxf
    from pyproj import Transformer
except ImportError:
    sys.exit("pip install ezdxf pyproj")

class UTMConverter:
    def __init__(self, zone:int, hemisphere:str="N"):
        if not 1<=zone<=60: raise ValueError("Zone must be 1..60")
        hemisphere=hemisphere.upper()
        if hemisphere not in ("N","S"): raise ValueError("hemisphere N or S")
        epsg = 32600+zone if hemisphere=="N" else 32700+zone
        self.tr = Transformer.from_crs(f"EPSG:{epsg}", "EPSG:4326", always_xy=True)
        self.zone, self.hemisphere = zone, hemisphere
    def conv(self,x,y): return self.tr.transform(x,y)
    def path(self,pts): return [self.conv(x,y) for x,y in pts]

def fmt(coords): return " ".join(f"{lon:.7f},{lat:.7f},0" for lon,lat in coords)

def placemark(parent,name,conv,mode,pts_utm,desc=""):
    if not pts_utm: return
    pm=SubElement(parent,"Placemark")
    SubElement(pm,"name").text=str(name or "")
    if desc: SubElement(pm,"description").text=str(desc)
    style=SubElement(pm,"Style")
    if mode=="point":
        ic=SubElement(style,"IconStyle")
        SubElement(ic,"color").text="ff0000ff"; SubElement(ic,"scale").text="1.2"
        icon=SubElement(ic,"Icon"); SubElement(icon,"href").text="http://maps.google.com/mapfiles/kml/shapes/placemark_circle.png"
    elif mode=="polygon":
        ps=SubElement(style,"PolyStyle"); SubElement(ps,"color").text="660000ff"; SubElement(ps,"fill").text="1"; SubElement(ps,"outline").text="1"
        ls=SubElement(style,"LineStyle"); SubElement(ls,"color").text="ff0000ff"; SubElement(ls,"width").text="2"
    else:
        ls=SubElement(style,"LineStyle"); SubElement(ls,"color").text="ff0000ff"; SubElement(ls,"width").text="2"
    wgs=conv.path(pts_utm)
    if mode=="point":
        p=SubElement(pm,"Point"); SubElement(p,"coordinates").text=fmt(wgs[:1])
    elif mode=="polygon":
        if wgs[0]!=wgs[-1]: wgs.append(wgs[0])
        pol=SubElement(pm,"Polygon"); SubElement(pol,"extrude").text="1"; SubElement(pol,"altitudeMode").text="clampToGround"
        ring=SubElement(SubElement(pol,"outerBoundaryIs"),"LinearRing"); SubElement(ring,"coordinates").text=fmt(wgs)
    else:
        ln=SubElement(pm,"LineString"); SubElement(ln,"extrude").text="1"; SubElement(ln,"altitudeMode").text="clampToGround"; SubElement(ln,"coordinates").text=fmt(wgs)

def circle_pts(e,n=72):
    cx,cy,r=e.dxf.center.x,e.dxf.center.y,e.dxf.radius
    return [(cx+r*math.cos(2*math.pi*i/n), cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]

def convert_dxf_to_kml(input_path, zone, hemisphere="N", output_path=None):
    inp=Path(input_path)
    if not inp.exists(): raise FileNotFoundError(f"File not found: {inp}")
    out=Path(output_path) if output_path else inp.with_suffix(".kml")
    conv=UTMConverter(zone,hemisphere)
    doc=ezdxf.readfile(str(inp)); msp=doc.modelspace()
    kml=Element("kml", {"xmlns":"http://www.opengis.net/kml/2.2"})
    document=SubElement(kml,"Document")
    SubElement(document,"name").text=inp.stem
    SubElement(document,"description").text=f"Converted from DXF | UTM Zone {zone}{hemisphere} (EPSG:{32600+zone if hemisphere.upper()=='N' else 32700+zone}) -> WGS84"
    counts={"point":0,"line":0,"polygon":0,"text":0}
    for i,e in enumerate(msp,1):
        t=e.dxftype(); layer=e.dxf.layer if e.dxf.hasattr("layer") else ""
        if t=="POINT":
            placemark(document, layer or f"Point_{i}", conv,"point",[(e.dxf.location.x,e.dxf.location.y)]); counts["point"]+=1
        elif t=="LINE":
            placemark(document, layer or f"Line_{i}", conv,"line",[(e.dxf.start.x,e.dxf.start.y),(e.dxf.end.x,e.dxf.end.y)]); counts["line"]+=1
        elif t in ("LWPOLYLINE","POLYLINE"):
            pts=[(p[0],p[1]) for p in e.get_points()] if t=="LWPOLYLINE" else [(v.dxf.location.x,v.dxf.location.y) for v in e.vertices]
            closed = e.closed if t=="LWPOLYLINE" else bool(e.is_closed)
            mode="polygon" if closed else "line"
            placemark(document, layer or f"{t}_{i}", conv,mode,pts); counts[mode]+=1
        elif t=="CIRCLE":
            placemark(document, layer or f"Circle_{i}", conv,"polygon",circle_pts(e)); counts["polygon"]+=1
        elif t in ("TEXT","MTEXT"):
            text=e.dxf.text if t=="TEXT" else e.text
            loc=e.dxf.insert; placemark(document,text,conv,"point",[(loc.x,loc.y)],desc=f"Layer: {layer}"); counts["text"]+=1
        # ARC, SPLINE, INSERT, HATCH ignored (extend if needed)
    xml=minidom.parseString(ElementTree(kml).tostring() if False else __import__("xml.etree.ElementTree",fromlist=["tostring"]).tostring(kml)).toprettyxml(indent="  ",encoding="UTF-8")
    # fix: ElementTree.tostring returns bytes; minidom above handles it
    out.write_bytes(xml if isinstance(xml,bytes) else xml.encode("utf-8"))
    return out, counts

def main():
    ap=argparse.ArgumentParser(description="DXF (UTM) to KML (WGS84)")
    ap.add_argument("input",help="Input DXF file")
    ap.add_argument("--zone",type=int,help="UTM zone 1-60 (prompted if omitted)")
    ap.add_argument("--hemisphere",default="N",choices=["N","S","n","s"],help="N=north (default), S=south")
    ap.add_argument("--output","-o",help="Output KML (default: same name .kml)")
    a=ap.parse_args()
    zone=a.zone
    if zone is None:
        zone=int(input("UTM Zone (1-60) e.g. 39: ").strip())
    try:
        out,counts=convert_dxf_to_kml(a.input,zone,a.hemisphere,a.output)
    except Exception as ex:
        sys.exit(f"Error: {ex}")
    print(f"Done: {out}"); print(counts)

if __name__=="__main__": main()
