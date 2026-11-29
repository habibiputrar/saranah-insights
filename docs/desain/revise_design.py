"""Render the single post-evaluation design revision from the project's clean CSVs."""
from pathlib import Path
import calendar, collections, copy, csv, datetime as dt, subprocess, tempfile
import xml.etree.ElementTree as E

ROOT=Path(__file__).resolve().parents[2]
DESIGN=ROOT/'docs/desain';DATA=ROOT/'data/clean'
NS='http://www.w3.org/2000/svg';E.register_namespace('',NS)
def read(name):return list(csv.DictReader((DATA/(name+'.csv')).open()))
orders=read('orders');items=read('order_items');menus={r['menu_id']:r for r in read('menu_cost')};inventory=read('inventory');feedback=read('feedback');tables=read('tables');ingredients={r['item_id']:r for r in read('ingredients')}
branches=read('branches');cities={r['branch_id']:r['city'] for r in branches}
revenue=sum(float(o['total_amount']) for o in orders)
late=sorted([o for o in orders if float(o['prep_time_min'])>20],key=lambda o:-float(o['prep_time_min']))
critical=sorted([r for r in inventory if float(r['stock_qty'])<=float(r['min_stock'])],key=lambda r:float(r['stock_qty'])/float(r['min_stock']))
counts=collections.Counter(t['branch_id'] for t in tables)
totals=collections.defaultdict(lambda:[0,0])
cost=0
for r in items:
 q=int(r['qty']);totals[r['menu_id']][0]+=q;totals[r['menu_id']][1]+=q*float(r['unit_price']);cost+=q*float(menus[r['menu_id']]['food_cost'])
top=sorted(totals,key=lambda k:(-totals[k][0],k))[:6]
margin=(revenue-cost)/revenue*100
low=sorted([r for r in menus.values() if (float(r['selling_price'])-float(r['food_cost']))/float(r['selling_price'])<.25],key=lambda r:(float(r['selling_price'])-float(r['food_cost']))/float(r['selling_price']))
prep=sum(float(o['prep_time_min']) for o in orders)/len(orders)
num=lambda n:f'{int(round(n)):,}'.replace(',','.')
rp=lambda n:'Rp'+num(n)
def dec(n,places=2):return f'{float(n):,.{places}f}'.replace(',','_').replace('.',',').replace('_','.')
def qty(n):return dec(n,3).rstrip('0').rstrip(',')
names=['Ringkasan','Penjualan','Operasional','Inventaris','Keuangan','Cabang','Ulasan','Peringatan']
files=['01_Ringkasan','02_Penjualan','03_Operasional','04_Inventaris','05_Keuangan','06_Cabang','07_Ulasan','08_Peringatan','09_Filter_Periode','10_Filter_Cabang','11_Filter_Kategori','12_Cabang_Bukittinggi','13_Cabang_Payakumbuh']
base=E.parse(DESIGN/'mockup/01_Ringkasan.svg').getroot()
shell=[]
for n in base:
 if n.tag.endswith('rect') and n.get('x')=='264' and n.get('y')=='256':break
 # Ignore previous revision overlays; rebuilding remains safe on repeated runs.
 if not n.get('id','').startswith('revision-'):shell.append(copy.deepcopy(n))
INK='#20382d';MUT='#697a70';GREEN='#216747';GOLD='#b68a32';LINE='#dfe6de';SOFT='#eaf1e8'
wire=False;root=None
def el(tag,**attrs):
 n=E.SubElement(root,'{'+NS+'}'+tag,{k.replace('_','-'):str(v) for k,v in attrs.items()});return n
def rect(x,y,w,h,fill='white',stroke=LINE,r=9,id=None):
 if wire:fill='white' if fill in ['white','#f3f6f2'] else '#ededed';stroke='#999'
 a=dict(x=x,y=y,width=w,height=h,rx=r,fill=fill,stroke=stroke)
 if id:a['id']=id
 return el('rect',**a)
def text(x,y,s,size=14,color=INK,weight=400,anchor='start'):
 n=el('text',x=x,y=y,font_family='Arial,sans-serif',font_size=size,font_weight=weight,fill='#333' if wire else color,text_anchor=anchor);n.text=str(s);return n
def path(d,stroke=LINE,sw=1,fill='none'):
 return el('path',d=d,stroke='#777' if wire else stroke,stroke_width=sw,fill=fill)
def button(x,y,w,label,primary=False):
 rect(x,y,w,44,GREEN if primary else 'white',GREEN,r=7);text(x+w/2,y+28,label,14,'white' if primary else GREEN,600,'middle')
def badge(x,y,label):
 w=len(label)*7+24;rect(x,y,w,27,SOFT,SOFT,r=13);text(x+12,y+18,label,11,GREEN,600)
def placeholder(x,y,w,h,label):
 n=rect(x,y,w,h,'#f5f5f5','#aaa',r=5);n.set('stroke-dasharray','7 6');text(x+w/2,y+h/2+5,label,15,MUT,400,'middle')
def panel(x,y,w,h,title,sub=''):
 rect(x,y,w,h);text(x+24,y+34,title,19,INK,600)
 if sub:text(x+24,y+59,sub,12,MUT)
def kpis(data):
 for i,(lab,val,detail) in enumerate(data):
  x=264+i*442;rect(x,256,420,136,'#123e2c' if i==0 else 'white');text(x+22,284,lab,13,'#cbdcce' if i==0 else MUT);text(x+22,329,'—' if wire else val,30,'white' if i==0 else INK,600);text(x+22,366,detail,12,'#cbdcce' if i==0 else MUT)
def table(x,y,w,title,heads,rows,widths=None,sub=''):
 widths=widths or [0.3,.25,.22,.23];h=124+49*len(rows);panel(x,y,w,h,title,sub);xs=[x+24]
 for f in widths[:-1]:xs.append(xs[-1]+(w-48)*f)
 rect(x+16,y+78,w-32,38,'#f3f6f2',r=3)
 for xx,h in zip(xs,heads):text(xx+10,y+103,h,12,MUT,600)
 for j,row in enumerate(rows):
  yy=y+116+j*49
  if j==0:rect(x+16,yy,w-32,49,SOFT,SOFT,r=0)
  for xx,ww,cell in zip(xs,widths,row):
   if wire:rect(xx+10,yy+23,min(190,(w-48)*ww-24),7,'#ddd','#ddd',r=2)
   else:text(xx+10,yy+31,cell,13,INK,600 if j==0 else 400)
  if j<len(rows)-1:path(f'M{x+24} {yy+49}H{x+w-24}')
def branch_total(bid):
 a=[o for o in orders if o['branch_id']==bid];return sum(float(o['total_amount']) for o in a),len(a)
def overview():
 kpis([('Pendapatan',rp(revenue),'Total penjualan'),('Jumlah pesanan',num(len(orders)),'Jumlah transaksi'),('Waktu persiapan',dec(prep)+' menit','Rata-rata hingga siap saji')])
 panel(264,420,760,340,'Pendapatan per cabang')
 if wire:placeholder(288,484,712,248,'Grafik pendapatan cabang')
 else:
  for i,b in enumerate(branches):
   y=515+i*77;v,_=branch_total(b['branch_id']);text(288,y,b['city']);text(1000,y,rp(v),14,INK,600,'end');rect(288,y+15,712,10,SOFT,SOFT,r=5);rect(288,y+15,712*v/555136000,10,GREEN,GREEN,r=5)
 panel(1048,420,520,340,'Status restoran')
 for i,(label,val,link) in enumerate([('Pesanan terlambat',num(len(late))+' pesanan · '+dec(len(late)/len(orders)*100)+'%','Lihat pesanan'),('Stok menipis',str(len(critical))+' bahan–cabang','Lihat stok'),('Peringatan otomatis','Pesanan dan persediaan','Buka peringatan')]):
  yy=502+i*82;text(1072,yy,label,16,INK,600);text(1072,yy+24,'—' if wire else val,12,MUT);text(1544,yy+24,link+'  ›',12,GREEN,600,'end')
 panel(264,786,1304,185,'Indikator lainnya')
 used=sum(float(r['used_qty'])*float(ingredients[r['item_id']]['unit_cost']) for r in inventory);waste=sum(float(r['waste_qty'])*float(ingredients[r['item_id']]['unit_cost']) for r in inventory)
 vals=[('Pesanan terlambat',dec(len(late)/len(orders)*100)+'%'),('Okupansi meja','18,55%'),('Margin setelah bahan',dec(margin)+'%'),('Food waste',dec(waste/used*100)+'%')]
 for i,(lab,val) in enumerate(vals):
  x=288+i*320;text(x,869,lab,12,MUT);text(x,916,'—' if wire else val,27,INK,600)
 text(928,947,'Belum termasuk biaya operasional.',10,MUT)
def sales():
 kpis([('Pendapatan',rp(revenue),'Total penjualan'),('Jumlah pesanan',num(len(orders)),'Jumlah transaksi'),('Rata-rata pesanan',rp(revenue/len(orders)),'Per transaksi')])
 table(264,420,1304,'Menu terlaris',['Peringkat','Menu','Kategori','Terjual','Pendapatan'],[[str(i+1),menus[k]['menu_name'],menus[k]['category'],num(totals[k][0])+' porsi',rp(totals[k][1])] for i,k in enumerate(top)],[.09,.30,.20,.17,.24],sub='Diurutkan dari jumlah porsi terbanyak')
def operations():
 kpis([('Waktu persiapan',dec(prep)+' menit','Rata-rata hingga siap saji'),('Pesanan terlambat',num(len(late)),'Persiapan lebih dari 20 menit'),('Persentase terlambat',dec(len(late)/len(orders)*100)+'%','Dari total pesanan')])
 table(264,420,1304,'Pesanan terlambat',['ID pesanan','Tanggal','Cabang','Persiapan','Lewat batas'],[[r['order_id'],r['order_datetime'][:10],cities[r['branch_id']],qty(r['prep_time_min'])+' menit',qty(float(r['prep_time_min'])-20)+' menit'] for r in late[:7]],[.19,.20,.23,.19,.19],sub='Diurutkan dari waktu persiapan terlama')
def stock():
 kpis([('Stok menipis',str(len(critical)),'Pada atau di bawah batas minimum'),('Persediaan tercatat',str(len(inventory)),'Pasangan bahan dan cabang'),('Tanggal stok','3 Nov 2026','Stok akhir periode')])
 table(264,420,1304,'Bahan yang stoknya menipis',['Bahan','Cabang','Stok saat ini','Minimum','Kebutuhan minimum'],[[r['item_name'],cities[r['branch_id']],qty(r['stock_qty'])+' '+r['unit'],qty(r['min_stock'])+' '+r['unit'],qty(max(0,float(r['min_stock'])-float(r['stock_qty'])))+' '+r['unit']] for r in critical[:8]],[.27,.18,.18,.17,.20],sub='Diurutkan dari stok terendah terhadap batas minimum')
 text(288,1005,'Menampilkan 8 dari '+str(len(critical))+' bahan–cabang.',12,MUT)
def finance():
 kpis([('Pendapatan',rp(revenue),'Total penjualan'),('Biaya bahan',rp(cost),'Berdasarkan porsi terjual'),('Margin setelah bahan',dec(margin)+'%','Belum termasuk biaya operasional')])
 table(264,420,1304,'Menu dengan margin di bawah 25%',['Menu','Harga jual','Biaya bahan','Margin'],[[r['menu_name'],rp(float(r['selling_price'])),rp(float(r['food_cost'])),dec((float(r['selling_price'])-float(r['food_cost']))/float(r['selling_price'])*100)+'%'] for r in low],[.4,.2,.2,.2])
def reviews():
 rating=sum(int(r['rating']) for r in feedback)/len(feedback)
 kpis([('Rating rata-rata',dec(rating)+' / 5','Penilaian pelanggan'),('Jumlah ulasan',num(len(feedback)),'Pada periode terpilih'),('Cakupan ulasan',dec(len(feedback)/len(orders)*100)+'%','Pesanan dengan ulasan')])
 panel(264,420,1304,340,'Penilaian pelanggan','Jumlah ulasan menurut rating')
 if wire:placeholder(288,500,1256,230,'Grafik distribusi rating')
 else:
  dist=collections.Counter(int(r['rating']) for r in feedback)
  for i,star in enumerate([5,4,3,2,1]):
   yy=513+i*44;text(288,yy,str(star)+' bintang',13);rect(402,yy-10,1000,10,SOFT,SOFT,r=5);rect(402,yy-10,1000*dist[star]/max(dist.values()),10,GREEN,GREEN,r=5);text(1544,yy,num(dist[star]),13,INK,600,'end')
def warnings():
 for i,(title,status,body,action,link) in enumerate([('Pesanan terlambat',num(len(late))+' pesanan',dec(len(late)/len(orders)*100)+'% pesanan melebihi 20 menit.','Dahulukan pesanan dengan waktu tunggu terlama.','Lihat pesanan'),('Stok menipis',str(len(critical))+' bahan–cabang','Stok berada pada atau di bawah batas minimum.','Pesan bahan yang kurang dari kebutuhan minimum.','Lihat stok')]):
  y=256+i*278;panel(264,y,1304,250,title);badge(1360,y+20,status)
  text(288,y+83,'Status',12,MUT,600);text(288,y+111,'—' if wire else body,16)
  text(288,y+151,'Tindakan',12,MUT,600);text(288,y+179,action,15)
  button(1360,y+186,184,link)
def map_screen(selected=0):
 panel(264,256,1304,756,'Lokasi cabang')
 for j,b in enumerate(branches):
  x=288+j*184;button(x,322,168,b['city'],j==selected)
  if j==selected and not wire:text(x+149,350,'✓',13,'white',600)
 x,y,w,h=288,390,822,556
 if wire:placeholder(x,y,w,h,'Peta ilustrasi · pin cabang')
 else:
  rect(x,y,w,h,'#eef2e8',LINE,r=7)
  # Fictional street network drawn entirely as editable vectors; no real tiles.
  for xx,yy,ww,hh in [(x+25,y+35,180,95),(x+335,y+30,185,116),(x+60,y+325,195,140),(x+555,y+320,220,190)]:rect(xx,yy,ww,hh,'#dbe8d2','#dbe8d2',r=18)
  path(f'M{x+80} {y+h} C{x+250} {y+380},{x+400} {y+520},{x+520} {y+300} S{x+760} {y+80},{x+w} {y+50}',stroke='#b6d7dd',sw=36)
  roads=[f'M{x} {y+170}L{x+822} {y+170}',f'M{x+255} {y}L{x+255} {y+556}',f'M{x+605} {y}L{x+605} {y+556}',f'M{x} {y+330}L{x+822} {y+430}']
  for d in roads:path(d,'#d1d8cb',23);path(d,'white',18)
  text(x+350,y+158,'Jalan Utama',11,MUT);text(x+35,y+312,'Jalan Melati',11,MUT);text(x+626,y+63,'Jalan Kenanga',11,MUT)
  pins=[(x+157,y+285),(x+395,y+105),(x+676,y+350)]
  for j,(px,py) in enumerate(pins):
   if j==selected:el('circle',cx=px,cy=py,r=26,fill='#f5dfaa',opacity='.8')
   el('circle',cx=px,cy=py,r=15,fill=GREEN if j==selected else '#7d9c80',stroke='white',stroke_width=4)
   rect(px-68,py+25,136,32,'white',GREEN if j==selected else LINE,r=6);text(px,py+46,branches[j]['city'],12,GREEN if j==selected else INK,600,'middle')
  rect(x+14,y+14,38,76,'white',r=5);text(x+33,y+43,'+',23,INK,400,'middle');text(x+33,y+75,'−',23,INK,400,'middle')
  map_nodes=list(root)[list(root).index(next(n for n in root if n.tag.endswith('rect') and n.get('x')==str(x) and n.get('y')==str(y)))+1:]
  defs=el('defs');clip=E.SubElement(defs,'{'+NS+'}clipPath',{'id':'map-clip'});E.SubElement(clip,'{'+NS+'}rect',dict(x=str(x),y=str(y),width=str(w),height=str(h),rx='7'))
  group=el('g',clip_path='url(#map-clip)')
  for node in map_nodes:root.remove(node);group.append(node)
 b=branches[selected];bid=b['branch_id'];v,n=branch_total(bid);xx=1138
 text(xx,420,'Nama cabang' if wire else b['branch_name'],21,INK,600)
 badge(xx,443,'Cabang dipilih')
 address=[('Blok A, Jalan Melati 12','Padang'),('Blok B, Jalan Utama 8','Bukittinggi'),('Blok C, Jalan Kenanga 6','Payakumbuh')][selected]
 for yy,label,val in [(510,'Alamat ilustrasi',address[0]),(594,'Jam buka','10.00–22.00'),(678,'Kapasitas',str(counts[bid])+' meja'),(762,'Pendapatan',rp(v)),(846,'Pesanan',num(n)+' pesanan')]:
  text(xx,yy,label,11,MUT);text(xx,yy+30,'—' if wire else val,17,INK,600)
 text(288,983,'Peta dan alamat merupakan ilustrasi lokasi.',12,MUT)
def overlay(kind):
 el('rect',x=0,y=0,width=1600,height=1160,fill='#10291e',opacity='.38')
 x,y,w,h=500,235,600,690 if kind=='period' else 610
 rect(x,y,w,h);titles={'period':'Pilih periode','branch':'Pilih cabang','category':'Pilih kategori'};text(x+32,y+48,titles[kind],25,INK,600)
 if kind=='period':
  text(x+32,y+80,'Tanggal tersedia: 5 Okt–3 Nov 2026',13,MUT)
  button(x+32,y+104,248,'Semua tanggal',True);button(x+296,y+104,272,'28 Okt–3 Nov')
  for xx,label,value in [(x+32,'Tanggal mulai','5 Okt 2026'),(x+312,'Tanggal akhir','3 Nov 2026')]:
   text(xx,y+187,label,13,INK,600);rect(xx,y+202,256,48);text(xx+14,y+233,value,15)
  for j,month in enumerate([10,11]):
   xx=x+32+j*280;text(xx,y+291,['Oktober 2026','November 2026'][j],14,INK,600)
   for k,d in enumerate(['S','S','R','K','J','S','M']):text(xx+16+k*34,y+323,d,11,MUT,600,'middle')
   for row,week in enumerate(calendar.monthcalendar(2026,month)):
    for col,day in enumerate(week):
     if not day:continue
     px=xx+col*34;py=y+337+row*31;available=dt.date(2026,10,5)<=dt.date(2026,month,day)<=dt.date(2026,11,3)
     if available:rect(px,py,32,28,SOFT,SOFT,r=4)
     if (month,day) in [(10,5),(11,3)]:rect(px,py,32,28,GREEN,GREEN,r=4)
     text(px+16,py+19,str(day),12,'white' if (month,day) in [(10,5),(11,3)] else INK if available else '#b5beb5',600 if available else 400,'middle')
  text(x+32,y+582,'5 Okt–3 Nov 2026 · 30 hari',13,GREEN,600)
 else:
  opts=['Semua cabang','Padang','Bukittinggi','Payakumbuh'] if kind=='branch' else ['Semua kategori']+sorted({m['category'] for m in menus.values()})
  text(x+32,y+87,'Cabang' if kind=='branch' else 'Kategori menu',13,MUT)
  chosen='Padang' if kind=='branch' else 'Lauk Utama'
  for j,label in enumerate(opts):
   yy=y+110+j*54;selected=label==chosen;rect(x+32,yy,w-64,46,SOFT if selected else 'white',GREEN if selected else LINE,r=6);text(x+48,yy+29,label,15,GREEN if selected else INK,600 if selected else 400)
   if selected:text(x+w-56,yy+30,'✓',16,GREEN,600,'end')
  text(x+32,y+h-100,'Tekan Terapkan untuk menyimpan pilihan.',12,MUT)
 button(x+w-280,y+h-70,104,'Batal');button(x+w-160,y+h-70,128,'Terapkan',True)
def shell_for(page):
 global root
 root=E.Element('{'+NS+'}svg',dict(base.attrib));root.set('viewBox','0 0 1600 1160');root.set('width','1600');root.set('height','1160')
 for n in shell:root.append(copy.deepcopy(n))
 active=names.index(page)
 for n in list(root):
  if n.tag.endswith('rect') and n.get('x')=='16' and n.get('width')=='200':root.remove(n)
  elif n.tag.endswith('rect') and n.get('x')=='31' and n.get('width')=='14':root.remove(n)
  if n.tag.endswith('text'):
   if n.text in ['Habibi Putra','Habibi Putra Rizqullah']:n.text='Pengguna'
   elif n.text in ['HP','P'] and n.get('y') in ['1101','1102']:n.text='P';n.set('x','38');n.set('y','1101');n.set('text-anchor','middle')
   elif n.get('x')=='264' and n.get('y')=='124':n.text=page
   elif n.get('x')=='264' and n.get('y')=='39':n.text='Dashboard  /  '+page
   elif n.text=='Reset filter':n.text='Reset filter';n.set('x','1258');n.set('text-anchor','middle');n.set('font-weight','600')
   elif n.get('x')=='64' and n.text in names:n.set('font-weight','600' if n.text==page else '400')
 # Background of active nav row goes underneath its label.
 nav=E.Element('{'+NS+'}rect',dict(x='16',y=str(210+54*active),width='200',height='44',rx='6',fill='#2b5941'))
 root.insert(4,nav)
 icons=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M4 20V10h4v10 M10 20V4h4v16 M16 20V8h4v12','M12 8v5l3 2 M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18','M3 7l9-4 9 4-9 4z M3 7v10l9 4 9-4V7 M12 11v10','M3 5h18v14H3z M12 8a4 4 0 1 0 0 8 4 4 0 1 0 0-8','M12 22S4 14 4 9a8 8 0 1 1 16 0c0 5-8 13-8 13 M12 6a3 3 0 1 0 0 6 3 3 0 1 0 0-6','M3 4h18v13h-9l-6 4v-4H3z M7 8h10 M7 12h7','M12 3L2 21h20z M12 9v5 M12 17v1']
 # Drop previously generated icons/avatar before rebuilding them.
 for n in list(root):
  if n.get('id','').startswith('revision-') and n.get('id')!='revision-reset':root.remove(n)
 for j,d in enumerate(icons):
  g=el('g',id='revision-icon-'+str(j),transform=f'translate(29 {220+j*54}) scale(.8)');E.SubElement(g,'{'+NS+'}path',dict(d=d,fill='none',stroke='#c5d7c9' if not wire else '#555',**{'stroke-width':'1.6','stroke-linecap':'round','stroke-linejoin':'round'}))
 avatar=E.Element('{'+NS+'}circle',dict(id='revision-avatar',cx='38',cy='1096',r='18',fill='#2b5941' if not wire else '#e5e5e5'))
 ptext=next(n for n in root if n.tag.endswith('text') and n.text=='P' and n.get('y')=='1101');root.insert(list(root).index(ptext),avatar)
 # Make reset a visible outlined button rather than small plain text.
 reset=E.Element('{'+NS+'}rect',dict(x='1160',y='172',width='196',height='44',rx='7',fill='white',stroke=GREEN,**{'stroke-width':'1.5','id':'revision-reset'}))
 reset_text=next(n for n in root if n.tag.endswith('text') and n.text=='Reset filter');root.insert(list(root).index(reset_text),reset)
 if wire:
  for n in list(root):
   if n.tag.endswith('image'):root.remove(n)
   elif n.tag.endswith('text'):n.set('fill','#333')
   elif n.tag.endswith('rect'):
    n.set('fill','white' if n.get('x')=='0' or n.get('fill')=='white' else '#ededed');n.set('stroke','#aaa')
   elif n.tag.endswith('path'):n.set('stroke','#777')
  placeholder(28,24,176,118,'Logo')
for wire in [False,True]:
 for i,file in enumerate(files):
  page=names[i] if i<8 else 'Penjualan' if i<11 else 'Cabang';shell_for(page)
  if i==0:overview()
  elif i in [1,8,9,10]:sales()
  elif i==2:operations()
  elif i==3:stock()
  elif i==4:finance()
  elif i in [5,11,12]:map_screen({5:0,11:1,12:2}[i])
  elif i==6:reviews()
  elif i==7:warnings()
  if i in [8,9,10]:overlay({8:'period',9:'branch',10:'category'}[i])
  mode='wireframe' if wire else 'mockup';out=DESIGN/mode/(file+'.svg')
  E.ElementTree(root).write(out,encoding='unicode',xml_declaration=False)
  subprocess.run(['inkscape',str(out),'--export-type=png','--export-width=1000','--export-filename='+str(DESIGN/'preview'/(mode+'_'+file+'.png'))],check=True,capture_output=True)
with tempfile.TemporaryDirectory(prefix='saranah-pdf-') as temp:
 for mode in ['mockup','wireframe']:
  pages=[]
  for i,file in enumerate(files):
   page=Path(temp)/(mode+'_'+str(i)+'.pdf');pages.append(str(page))
   subprocess.run(['inkscape',str(DESIGN/mode/(file+'.svg')),'--export-type=pdf','--export-filename='+str(page)],check=True,capture_output=True)
  name='Saranah Mockup.pdf' if mode=='mockup' else 'Saranah Wireframe.pdf'
  subprocess.run(['pdfunite',*pages,str(DESIGN/mode/name)],check=True,capture_output=True)
print('Rebuilt 26 SVGs, 26 PNG previews, and 2 PDF collections.')
