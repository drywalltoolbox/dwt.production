from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor,white,black
from pathlib import Path
import fitz,glob,re
from xml.sax.saxutils import escape
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
root=Path(r'D:/AMD/projects/dwt.production'); images=root/'products/launch/media/platinum-catalog-transparent-20261231'; out=root/'output/pdf/Platinum-Drywall-Tools-Catalog-Redesign.pdf'
source=glob.glob(r'C:/Users/AMD/.codex/codex-remote-attachments/01a2ce15-adf0-78a3-9ad1-ae4b18d05ad8/A5849A39-884D-4378-89B6-67CBDB454638/2-*.pdf')[0]; doc=fitz.open(source)
sections=[('STARTER FINISHING SET','PT-FIN','platinum_pt_fin_01.png',[('PT-FIN','Drywall Starter Finishing Set','Complete system')]),('LOADING & FILLING','PT-CP','platinum_pt_cp_01.png',[('PT-CP','Drywall Pump with Filler','24 x 8 x 7 in; 9.6 lb'),('PT-GN','Gooseneck','Stainless steel'),('PT-BF','Box Filler Attachment','Pump-to-box adapter')]),('TAPING & COMPOUND DELIVERY','PT-TP','platinum_pt_tp_01.png',[('PT-TP','Semi-Automatic Drywall Taper','Bucket-fed'),('PT-CT24','Compound Tube','24 in'),('PT-CT36','Compound Tube','36 in class'),('PT-CT42','Compound Tube','42 in')]),('APPLICATOR HEADS','PT-AICA','platinum_pt_aica_01.png',[('PT-AICA','4-Wheel Inside Applicator','Four-wheel tracking'),('PT-FA','Flat Applicator','4 in'),('PT-ICA','Corner Applicator - Inside','90 degree'),('PT-OCA','Corner Applicator - Outside','90 degree')]),('FLAT FINISHING BOXES','PT-10FB','platinum_pt_10fb_01.png',[('PT-8FB','Flat Finishing Box','8 in'),('PT-10FB','Flat Finishing Box','10 in'),('PT-12FB','Flat Finishing Box','12 in'),('PT-14FB','Flat Finishing Box','14 in')]),('FLAT BOX HANDLES','PT-EBH','platinum_pt_ebh_01.png',[('PT-MNBH','Mini Box Handle','13 in'),('PT-BH34','Flat Box Handle','34 in'),('PT-BH42','Flat Box Handle','42 in'),('PT-BH54','Flat Box Handle','54 in'),('PT-EBH','Extendable Flat Box Handle','40-64 in')]),('CORNER ROLLERS','PT-CR','platinum_pt_cr_01.png',[('PT-CR','Corner Roller - Inside','90 degree'),('PT-CRE','Corner Roller - ECO Inside','Nylon wheels'),('PT-OCR','Outside Corner Bead Roller','90 degree')]),('ANGLE HEADS & CORNER APPLICATOR','PT-CA8','platinum_pt_ca8_01.png',[('PT-CF2.5','Angle Head Finisher with Wheels','2.5 in'),('PT-3CF','Angle Head Finisher with Wheels','3 in'),('PT-CF3.5','Angle Head Finisher with Wheels','3.5 in'),('PT-CA8','Corner Applicator','8 in')]),('CORNER FLUSHERS & HANDLES','PT-CAH50','platinum_pt_cah50_01.png',[('PT-2.5CF','Stainless Steel Corner Flusher','2.5 in'),('PT-3.5CF','Stainless Steel Corner Flusher','3.5 in'),('PT-CFH50','Corner Handle - Angle Head','50 in'),('PT-CAH50','Corner Handle - Corner Box','50 in'),('PT-CRH50','Corner Handle - Corner Roller','50 in'),('PT-EXT3IN1-1','Extendable Angle Head Handle','45-70 in')]),('NAIL SPOTTERS','PT-2NS','platinum_pt_2ns_02.png',[('PT-2NS','Nail Spotter','2 in'),('PT-3NS','Nail Spotter','3 in')])]
c=canvas.Canvas(str(out),pagesize=(612,792));W,H=612,792
style=ParagraphStyle('body',fontName='Helvetica',fontSize=10,leading=14,textColor=HexColor('#30343a'))
def para(t,x,y,w,sty=style):
 p=Paragraph(escape(t),sty); _,h=p.wrap(w,500);p.drawOn(c,x,y-h);return h
def img(n,x,y,w,h):
 p=images/n
 if p.exists(): c.drawImage(str(p),x,y,width=w,height=h,preserveAspectRatio=True,anchor='c',mask='auto')
def footer(n):
 c.setStrokeColor(HexColor('#cccccc'));c.line(32,35,580,35);c.setFont('Helvetica',7);c.setFillColor(HexColor('#555555'));c.drawString(32,22,'PLATINUM DRYWALL TOOLS');c.drawRightString(580,22,str(n))
def heading(t,x,y,w):
 p=Paragraph(escape(t),ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=23,leading=25,textColor=black));_,h=p.wrap(w,200);p.drawOn(c,x,y-h);return h
c.setFillColor(HexColor('#101419'));c.rect(0,0,W,H,fill=1,stroke=0);img('platinum_pt_10fb_01.png',240,190,350,480);c.setFillColor(white);c.setFont('Helvetica-Bold',34);c.drawString(38,700,'PLATINUM');c.setFont('Helvetica',12);c.drawString(40,677,'D R Y W A L L  T O O L S');c.setFillColor(HexColor('#e0a128'));c.rect(40,650,90,4,fill=1,stroke=0);c.setFillColor(white);c.setFont('Helvetica-Bold',23);c.drawString(40,590,'PRODUCT');c.drawString(40,560,'CATALOG');c.setFont('Helvetica',10);c.drawString(40,525,'Professional finishing tools');c.drawString(40,510,'for the trade.');c.setFont('Helvetica',9);c.drawString(40,45,'platinumdrywalltools.com  |  612-978-1007');c.showPage()
c.setFont('Helvetica-Bold',27);c.drawString(36,728,'PRODUCT CATALOG');c.setFont('Helvetica',11);c.drawString(36,703,'Find the right tool for every stage of the work.');
for i,(title,sku,pic,rows) in enumerate(sections):
 y=653-i*51;c.setFillColor(HexColor('#15191e'));c.setFont('Helvetica-Bold',12);c.drawString(38,y,title);c.setFont('Helvetica',10);c.drawRightString(575,y,str(i+3));c.setStrokeColor(HexColor('#dddddd'));c.line(38,y-12,575,y-12)
footer(2);c.showPage()
for i,(title,sku,pic,rows) in enumerate(sections):
 page=i+3;left=(i%2==0);panelx=310 if left else 25;textx=35 if left else 330
 c.setFillColor(HexColor('#11151a'));p=c.beginPath();p.moveTo(panelx+35,755);p.lineTo(panelx+277,755);p.lineTo(panelx+245,82);p.lineTo(panelx,82);p.close();c.drawPath(p,fill=1,stroke=0)
 img(pic,panelx+15,195,245,440);c.setFillColor(white);c.setFont('Helvetica-Bold',10);c.drawString(panelx+50,125,sku+'  |  PLATINUM')
 c.setFillColor(black);c.setFont('Helvetica-Bold',8);c.drawString(textx,743,'PLATINUM DRYWALL TOOLS');h=heading(title,textx,718,245)
 y=706-h;c.setFillColor(HexColor('#11151a'));c.rect(textx,y-32,242,24,fill=1,stroke=0);c.setFillColor(white);c.setFont('Helvetica-Bold',9);c.drawCentredString(textx+121,y-24,'BUILT FOR THE TRADE')
 txt=doc[i+2].get_text(); lines=txt.splitlines(); start=next((j for j,l in enumerate(lines) if l.startswith(('Everything a','The pump is','Apply compound','Interchangeable heads','Coat and feather','Leverage and braking','Embed paper tape','Wipe and feather','Stainless corner','Uniform compound'))),None)
 if start is not None:
  end=next((j for j in range(start,len(lines)) if lines[j].isupper() and len(lines[j])>8),start+6); body=' '.join(lines[start:end]).replace('\ufffd','-');para(body,textx,y-48,238)
 tabley=390 if len(rows)<5 else 415;c.setFillColor(black);c.rect(textx,tabley,242,22,fill=1,stroke=0);c.setFillColor(white);c.setFont('Helvetica-Bold',7);c.drawString(textx+6,tabley+7,'ITEM NO.');c.drawString(textx+88,tabley+7,'DESCRIPTION / SIZE')
 ty=tabley-18
 for item,desc,size in rows:
  c.setFillColor(black);c.setFont('Helvetica-Bold',7);c.drawString(textx+5,ty,item);c.setFont('Helvetica',7);c.drawString(textx+88,ty,desc[:31]);c.setFillColor(HexColor('#666666'));c.drawString(textx+88,ty-10,size);c.setStrokeColor(HexColor('#dddddd'));c.line(textx,ty-15,textx+242,ty-15);ty-=32
 if i==8: para('Corner flusher product photographs are to be supplied. Item numbers remain the ordering reference.',textx,ty-12,235,ParagraphStyle('note',fontName='Helvetica-Oblique',fontSize=8,leading=11,textColor=HexColor('#555555')))
 footer(page);c.showPage()
c.setFillColor(black);c.setFont('Helvetica-Bold',27);c.drawString(35,730,'SCHEMATICS & SUPPORT');para('Match the item number to your tool model when requesting schematics, service or dealer support.',35,690,360);img('platinum_pt_cp_01.png',330,180,240,400);c.setFont('Helvetica-Bold',12);c.drawString(36,480,'CONTACT PLATINUM');c.setFont('Helvetica',11);c.drawString(36,455,'platinumdrywalltools.com');c.drawString(36,436,'info@platinumdrywalltools.com');c.drawString(36,417,'612-978-1007');footer(13);c.showPage()
c.setFont('Helvetica-Bold',26);c.drawString(35,738,'ITEM NUMBER INDEX');items=sorted([(sku,desc,idx+3) for idx,(_,_,_,rows) in enumerate(sections) for sku,desc,size in rows]);
for j,(sku,desc,p) in enumerate(items):
 col=j//19;row=j%19;x=35+col*285;y=695-row*32;c.setFont('Helvetica-Bold',8);c.drawString(x,y,sku);c.setFont('Helvetica',8);c.drawString(x+85,y,desc[:25]);c.drawRightString(x+265,y,str(p));c.setStrokeColor(HexColor('#dddddd'));c.line(x,y-8,x+265,y-8)
footer(14);c.showPage();c.setFillColor(HexColor('#101419'));c.rect(0,0,W,H,fill=1,stroke=0);img('platinum_pt_ca8_01.png',280,180,300,380);c.setFillColor(white);c.setFont('Helvetica-Bold',30);c.drawString(35,700,'FINISH STRONG.');c.setFont('Helvetica',11);c.drawString(38,665,'Professional tools for drywall finishers.');c.drawString(38,120,'platinumdrywalltools.com');c.drawString(38,102,'info@platinumdrywalltools.com  |  612-978-1007');c.setFont('Helvetica',8);c.drawString(38,55,'Confirm current specifications, availability, pricing and warranty terms when ordering.');c.save();print(out, out.stat().st_size)
