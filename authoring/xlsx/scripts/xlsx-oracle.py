#!/usr/bin/env python3
"""Create independent tiny ZIP/XML fixture and validate actual Wang output.
No XLSX/ZIP libraries shipped; this runs only in hosted qualification."""
import argparse
from decimal import Decimal
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
from xml.etree import ElementTree as ET

S="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P="http://schemas.openxmlformats.org/package/2006/relationships"
C="http://schemas.openxmlformats.org/package/2006/content-types"
X="http://www.w3.org/XML/1998/namespace"
MAIN="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"
SHEET="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"
SHARED="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"
STYLES="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"
HEADERS=[
 ["comment","Id","Label","Secret","Rate","Tags","Ids"],
 ["human","Id","Name","Secret","Rate","Tags","Ids"],
 ["CLIENT","id","name","","rate","tags","ids"],
 ["TYPE","long","string","string","float32","string[]","int64[]"],
 ["SERVER","id","name","secret","rate","tags","ids"],
]
EXPECTED=[
 ["","9223372036854775807",'Tea\tCup\n"quoted"&中',"SERVER_MARKER","0.125",'["a,b",""]',"[-9223372036854775808,9223372036854775807]"],
 ["","7","foo","SECOND_SERVER","1.0e-1","[]","[]"],
]
def q(uri,n):return f"{{{uri}}}{n}"
def node(uri,n,attrs=None):return ET.Element(q(uri,n),attrs or {})
def child(parent,uri,n,attrs=None):return ET.SubElement(parent,q(uri,n),attrs or {})
def xml(e):return ET.tostring(e,encoding="utf-8",xml_declaration=True)
def rpart(name):
    if not name:return "_rels/.rels"
    p=PurePosixPath(name);return str(p.parent/"_rels"/(p.name+".rels"))
def target(source,name):
    p=PurePosixPath(name[1:]) if name.startswith("/") else PurePosixPath(source).parent/name
    assert not p.is_absolute() and ".." not in p.parts
    return str(p)
def make_relationships(rows):
    root=node(P,"Relationships")
    for ident,kind,name in rows:child(root,P,"Relationship",{"Id":ident,"Type":R+"/"+kind,"Target":name})
    return xml(root)
def make():
    # Prefix choice is deliberately unrelated to source parser's draft fixtures.
    ET.register_namespace("m",S);ET.register_namespace("relationship",R)
    ct=node(C,"Types")
    child(ct,C,"Default",{"Extension":"rels","ContentType":"application/vnd.openxmlformats-package.relationships+xml"})
    child(ct,C,"Default",{"Extension":"xml","ContentType":"application/xml"})
    book="cfg/workbook.xml";first="cfg/worksheets/custom/first.xml";second="xl/worksheets/sheet1.xml";strings="words/shared.xml";styles="cfg/styles.xml"
    for name,kind in ((book,MAIN),(first,SHEET),(second,SHEET),(strings,SHARED),(styles,STYLES)):
        child(ct,C,"Override",{"PartName":"/"+name,"ContentType":kind})
    wb=node(S,"workbook");sheets=child(wb,S,"sheets")
    child(sheets,S,"sheet",{"name":"ActualFirst","sheetId":"2",q(R,"id"):"custom"})
    child(sheets,S,"sheet",{"name":"NotSelected","sheetId":"1",q(R,"id"):"conventional"})
    rels=make_relationships([("conventional","worksheet","/"+second),
                             ("custom","worksheet","worksheets/custom/first.xml"),
                             ("strings","sharedStrings","/"+strings),
                             ("style","styles","styles.xml")])
    sst=node(S,"sst",{"count":"1","uniqueCount":"1"});si=child(sst,S,"si")
    child(si,S,"t",{q(X,"space"):"preserve"}).text=EXPECTED[0][2]
    st=node(S,"styleSheet");base=child(st,S,"cellStyleXfs",{"count":"1"})
    child(base,S,"xf",{"numFmtId":"0", "fontId":"0", "fillId":"0", "borderId":"0"})
    xfs=child(st,S,"cellXfs",{"count":"2"});child(xfs,S,"xf",{"numFmtId":"0","xfId":"0","fontId":"0","fillId":"0","borderId":"0"})
    child(xfs,S,"xf",{"numFmtId":"49","xfId":"0","fontId":"0","fillId":"0","borderId":"0"})
    ws=node(S,"worksheet");child(ws,S,"dimension",{"ref":"A1:G9"});rows=child(ws,S,"sheetData")
    def add_row(r,values):
        row=child(rows,S,"row",{"r":str(r)})
        for j,value in enumerate(values):
            if value=="":continue
            ref=chr(65+j)+str(r)
            if r==6 and j==2:child(child(row,S,"c",{"r":ref,"t":"s"}),S,"v").text="0"
            elif r in (6,9) and (j==4 or (r==9 and j==1)):
                child(child(row,S,"c",{"r":ref,"t":"n"}),S,"v").text=value
            else:
                attrs={"r":ref,"t":"inlineStr"}
                if r==6 and j==1:attrs["s"]="1"
                child(child(child(row,S,"c",attrs),S,"is"),S,"t",{q(X,"space"):"preserve"}).text=value
    for i,values in enumerate(HEADERS,1):add_row(i,values)
    add_row(6,EXPECTED[0]);add_row(8,[]);add_row(9,EXPECTED[1])
    ignored=node(S,"worksheet");child(ignored,S,"sheetData")
    entries=[("[Content_Types].xml",xml(ct)),("_rels/.rels",make_relationships([("main","officeDocument",book)])),
             (second,xml(ignored)),(book,xml(wb)),(rpart(book),rels),(strings,xml(sst)),(styles,xml(st)),(first,xml(ws))]
    buf=BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for name,data in entries:
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,data,compresslevel=6)
    return buf.getvalue()

def independent_grid(data):
    with zipfile.ZipFile(BytesIO(data)) as z:
        assert z.testzip() is None
        root=ET.fromstring(z.read("_rels/.rels"));r=next(x for x in root if x.attrib["Type"]==R+"/officeDocument")
        workbook=target("",r.attrib["Target"])
        wb=ET.fromstring(z.read(workbook));sheet=wb.find(q(S,"sheets"))[0];rid=sheet.attrib[q(R,"id")]
        rels={x.attrib["Id"]:x.attrib for x in ET.fromstring(z.read(rpart(workbook)))}
        worksheet=target(workbook,rels[rid]["Target"])
        ss=next(x for x in rels.values() if x["Type"]==R+"/sharedStrings")
        values=[x.find(q(S,"t")).text or "" for x in ET.fromstring(z.read(target(workbook,ss["Target"])))]
        out=[]
        for row in ET.fromstring(z.read(worksheet)).find(q(S,"sheetData")):
            cells=[""]*7
            for cell in row:
                col=re.fullmatch(r"([A-G])\d+",cell.attrib["r"]).group(1)
                kind=cell.attrib.get("t")
                if kind=="s":v=values[int(cell.find(q(S,"v")).text)]
                elif kind=="inlineStr":v=cell.find(q(S,"is")).find(q(S,"t")).text or ""
                else:v=cell.find(q(S,"v")).text
                cells[ord(col)-65]=v
            if int(row.attrib["r"])<=5 or any(cells):out.append(cells)
        assert out==HEADERS+EXPECTED
        return out
def verify(path):
    rows=path.read_text().splitlines();assert len(rows)==2
    client,server=[json.loads(x,parse_float=Decimal) for x in rows]
    common=[
      {"id":9223372036854775807,"name":EXPECTED[0][2],"rate":Decimal("0.125"),"tags":["a,b",""],"ids":[-9223372036854775808,9223372036854775807]},
      {"id":7,"name":"foo","rate":Decimal("0.1"),"tags":[],"ids":[]},
    ]
    assert client==common
    assert server==[dict(x,secret=EXPECTED[i][3]) for i,x in enumerate(common)]
    print("independent workbook relationship, grid, int64, decimal and side projection OK")
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["generate","verify"]);p.add_argument("path",type=Path);args=p.parse_args()
    if args.action=="generate":
        data=make();independent_grid(data);args.path.write_bytes(data)
        print("independent tiny workbook generated",len(data))
    else:verify(args.path)
if __name__=="__main__":main()
