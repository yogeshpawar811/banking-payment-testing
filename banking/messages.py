from xml.etree import ElementTree as ET
from banking.engine import RuleError
TYPES={"pain.001","pain.002","pain.008","pacs.008","pacs.009","pacs.002","pacs.004","camt.053","camt.054","camt.056","camt.029"}
def generate(kind,ref,amount):
    if kind not in TYPES or not ref or type(amount)!=int or amount<=0: raise RuleError("invalid message")
    root=ET.Element("SyntheticMessage",type=kind)
    ET.SubElement(root,"Reference").text=ref
    ET.SubElement(root,"Amount",currency="GBP").text=str(amount)
    return ET.tostring(root,encoding="unicode")
def validate(xml):
    if len(xml)>10000 or "<!" in xml: raise RuleError("unsafe XML")
    try:
        root=ET.fromstring(xml)
        ref=root.find("Reference")
        amt=root.find("Amount")
        if root.tag!="SyntheticMessage" or root.get("type") not in TYPES or set(root.attrib)!={"type"} or [x.tag for x in root]!=["Reference","Amount"] or len(ref)!=0 or len(amt)!=0 or ref.attrib or set(amt.attrib)!={"currency"} or ref is None or not ref.text or amt is None or amt.get("currency")!="GBP" or int(amt.text)<=0: raise ValueError()
        return root.get("type"),ref.text,int(amt.text)
    except (ET.ParseError,ValueError,TypeError): raise RuleError("invalid XML")
