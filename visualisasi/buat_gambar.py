"""Render 20 diagram dari CSV yang dibekukan. Tidak memuat atau melatih model."""
import argparse
import csv
import os
import re
from xml.sax.saxutils import escape
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/judol-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
P = '#F26E21'
N = '#0E6333'
Y = '#F2D30F'
R = '#EC1C24'
G = '#6B7280'
INK = '#191C1F'
GRID = '#E5E7E9'
NAMES=('crisp_etl','crawl_v11','crawl_kandidat','alokasi_domain','proporsi_kelas',
       'pertumbuhan_nonpromosi','target_rasio','halaman_per_domain','distribusi_domain',
       'panjang_teks','koefisien_karakter','sumber_nonpromosi','salah_klasifikasi',
       'fold_v9','matriks_konfusi','metrik_wilson','macro_f1','wilson_ukuran_uji',
       'hasil_anotasi_uji','pca_teks')


def idn(x,d=0):
    return f'{x:,.{d}f}'.translate(str.maketrans(',.','.,'))


def percent(x,d=0):
    return idn(x*100,d)+'%'


def figure(height=3.7, **kwargs):
    fig, ax = plt.subplots(figsize=(6.3, height), layout='constrained', **kwargs)
    fig.get_layout_engine().set(w_pad=.10, h_pad=.09, wspace=.09, hspace=.10)
    return fig, ax


def axis(ax, x=None, y=None, grid='x'):
    ax.spines[['top','right']].set_visible(False)
    for key in ('bottom','left'):
        ax.spines[key].set_color(GRID)
    ax.tick_params(length=3,color=G)
    if x:
        ax.set_xlabel(x, labelpad=6)
    if y:
        ax.set_ylabel(y, labelpad=7)
    ax.grid(axis=grid,color=GRID,linewidth=.65)
    ax.set_axisbelow(True)


def mark_num(ax, x, y, number, **kw):
    ax.text(x,y,number,fontsize=8.5,fontweight='bold',**kw)


def inside(ax, x, y, text, dark=False):
    mark_num(ax,x,y,text,ha='center',va='center',color=INK if dark else 'white',
             bbox=dict(facecolor='white' if dark else N,edgecolor='none',pad=1,alpha=.90))


def box(ax,xy, size, a,b='',edge=N):
    x,y=xy; w,h=size
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.018,rounding_size=.08',
                                edgecolor=edge,facecolor='white',linewidth=1.2))
    ax.text(x+w/2,y+h*(.64 if b else .5),a,ha='center',va='center',fontweight='bold',fontsize=10)
    if b: ax.text(x+w/2,y+h*.30,b,ha='center',va='center',fontsize=8.5)


def arrow(ax,a,b):
    ax.annotate('',b,a,arrowprops=dict(arrowstyle='-|>',color=G,lw=1.1,mutation_scale=11))


def diagram_setup():
    f,a=figure(3.5);a.axis('off');a.set(xlim=(0,10),ylim=(0,6));return f,a


def gambar_01(d):
    f,a=diagram_setup()
    positions=[(.15,3.7),(3.55,3.7),(6.95,3.7),(6.95,1.0),(3.55,1.0),(.15,1.0)]
    for (x,y),r in zip(positions,d.itertuples(),strict=True):
        action=r.aktivitas.replace('Bersihkan, deduplikasi, anotasi','Bersihkan, deduplikasi,\nanotasi')
        stage=r.tahap if isinstance(r.tahap,str) else ''
        box(a,(x,y),(2.9,1.48),f'{r.fase}'+(f' · {stage}' if stage else ''),action)
    for a0,b0 in [((3.08,4.44),(3.49,4.44)),((6.48,4.44),(6.89,4.44)),
                  ((8.4,3.66),(8.4,2.54)),((6.91,1.74),(6.5,1.74)),((3.51,1.74),(3.1,1.74))]:
        arrow(a,a0,b0)
    return f


def gambar_02(d):
    f,a=diagram_setup()
    for i,y in enumerate([4.65,3.02]):
        box(a,(3.5,y),(3,1.0),idn(d.jumlah[i]),d.tahap[i],G if i==0 else N)
    arrow(a,(5,4.6),(5,4.07))
    for x,i in [(1.25,2),(5.75,3)]:
        box(a,(x,.62),(3,1.0),idn(d.jumlah[i]),d.tahap[i])
        arrow(a,(5,2.95),(x+1.5,1.68))
    return f


def gambar_03(d):
    f,a=diagram_setup(); positions=[(.1,3.9),(3.6,3.9),(6.9,3.9),(5.2,1.0),(1.0,1.0)]
    for i,(r,xy) in enumerate(zip(d.itertuples(),positions,strict=True)):
        box(a,xy,(2.85,1.3),idn(r.jumlah),r.tahap,R if i==3 else G if i==0 else N)
    for s,t in [((3,4.55),(3.55,4.55)),((6.5,4.55),(6.85,4.55)),((8.0,3.85),(7.1,2.35)),
                ((7.35,3.86),(3.35,2.35))]:arrow(a,s,t)
    return f


def gambar_04(d):
    f,a=figure(3.4);axis(a,'Jumlah domain')
    a.barh(d.peruntukan,d.aktif,color=N,height=.56,label='Aktif')
    a.barh(d.peruntukan,d.irisan,left=d.aktif,color=R,hatch='///',height=.56,label='Irisan',edgecolor=INK,linewidth=.4)
    for i,r in enumerate(d.itertuples()):
        inside(a,r.aktif/2,i,idn(r.aktif))
        inside(a,r.aktif+r.irisan/2,i,idn(r.irisan),True)
    a.invert_yaxis();f.legend(loc='outside lower center',ncols=2,frameon=False)
    a.set_xlim(0,(d.aktif+d.irisan).max()*1.10)
    return f


def gambar_05(d):
    f,axs=figure(3.4,ncols=2)
    for a,r in zip(axs,d.itertuples()):
        n,p=r.nonpromosi,r.promosi
        wedges,_=a.pie([n,p],colors=[N,P],startangle=90,wedgeprops=dict(width=.33,edgecolor='white'))
        wedges[1].set_hatch('///');wedges[1].set_edgecolor(INK);wedges[1].set_linewidth(.35)
        a.text(0,.12,percent(n/(n+p),2),ha='center',va='center',fontsize=15,fontweight='bold')
        a.text(0,-.11,'nonpromosi',ha='center',va='center',fontsize=9)
        a.text(0,-1.14,r.cakupan,ha='center',va='top',fontsize=9,fontweight='bold')
        a.text(0,-1.32,f'{idn(n)} nonpromosi · {idn(p)} promosi',ha='center',va='top',fontsize=8.5)
        a.set_ylim(-1.52,1.05)
    return f


def gambar_06(d):
    f,a=figure(3.5);axis(a,y='Jumlah nonpromosi',grid='y')
    x=np.arange(len(d))
    bars=a.bar(x,d.nonpromosi,color=[N,N,N,Y,Y],edgecolor=INK,linewidth=.45)
    for b in bars[3:]:b.set_hatch('//')
    for i,num in enumerate(d.nonpromosi):mark_num(a,i,num+7,idn(num),ha='center')
    a.set(xticks=x,xticklabels=['V9\nfit','V10\nfit','V11\nfit','+ ronde 1\nsemua set','+ uji\nronde 2'],ylim=(0,max(d.nonpromosi)*1.17))
    return f


def gambar_07(d):
    f,a=figure(3.4);axis(a,'Rasio terhadap 701 promosi')
    y=np.arange(len(d))
    a.barh(y,[.49]*len(d),color=GRID,height=.56)
    a.barh(y,d.rasio,color=N,height=.34)
    a.axvline(d.target_rasio.iloc[0],color=INK,linestyle='--',lw=1.1)
    for i,r in enumerate(d.itertuples()):inside(a,r.rasio/2,i,f'{idn(r.nonpromosi)}/{idn(r.promosi)} · {percent(r.rasio,2)}')
    a.text(.407,.76,f'Target {percent(d.target_rasio.iloc[0])}\n≥{idn(d.target_minimum.iloc[0])} artikel',fontsize=8.5,va='center')
    a.set(yticks=y,yticklabels=d.cakupan,xlim=(0,.53));a.invert_yaxis()
    a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:percent(x)))
    return f


def gambar_08(d):
    f,a=figure(4.2);axis(a,'Halaman per domain')
    a.barh(d.website,d.nonpromosi,color=N,label='Nonpromosi',height=.72)
    a.barh(d.website,d.promosi,left=d.nonpromosi,color=P,hatch='//',edgecolor=INK,lw=.4,label='Promosi',height=.72)
    for y,n in enumerate(d.total):mark_num(a,n+.05,y,idn(n),va='center')
    a.invert_yaxis();a.set_xlim(0,max(d.total)+.65);a.xaxis.set_major_locator(MaxNLocator(integer=True))
    a.legend(loc='lower right',frameon=False)
    return f


def gambar_09(d):
    f,a=figure(3.4);axis(a,'Halaman per domain','Jumlah domain',grid='y')
    x=d.halaman_per_domain; y=d.domain
    a.bar(x,y,color=G,width=.58,edgecolor=INK,lw=.4)
    for xi,yi in zip(x,y):mark_num(a,xi,yi+3,idn(yi),ha='center')
    a.set(xticks=x,ylim=(0,max(y)*1.18))
    return f


def gambar_10(d):
    f,a=figure(3.8);axis(a,'Karakter dalam snapshot (skala log)')
    labels=['Nonpromosi','Promosi']
    arrays=[d.loc[d.label.eq(x.lower()),'karakter'] for x in labels]
    b=a.boxplot(arrays,orientation='horizontal',tick_labels=labels,patch_artist=True,showfliers=True,
                medianprops=dict(color=INK,lw=1.5),flierprops=dict(marker='.',markersize=4,markeredgecolor=G))
    for k,(patch,col) in enumerate(zip(b['boxes'],[N,P])):
        patch.set(facecolor=col,alpha=.65,hatch='///' if k else '')
    for i,s in enumerate(arrays,1):
        a.text(np.median(s),i+.23,'Median '+idn(np.median(s)),fontsize=8.5,ha='center')
    a.set_xscale('log');a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:idn(x) if x>=1 else ''))
    return f


def gambar_11(d):
    f,a=figure(4.2);axis(a,'Koefisien keputusan','Potongan karakter')
    colors=[N if x=='nonpromosi' else P for x in d.kelas]
    bars=a.barh(d.potongan_karakter,d.koefisien,color=colors,edgecolor=INK,linewidth=.35,height=.68)
    for bar,val in zip(bars,d.koefisien):
        if val>0:bar.set_hatch('//')
    a.axvline(0,color=G,lw=.8)
    a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:idn(x,2)))
    a.text(.02,.98,'· = spasi',transform=a.transAxes,va='top',fontsize=8)
    return f


def gambar_12(d):
    f,axs=figure(4.1,nrows=2)
    for a,(key,group) in zip(axs,d.groupby('dimensi',sort=False)):
        axis(a,'Jumlah kandidat' if key=='Metode ambil' else None)
        y=np.arange(len(group))
        a.barh(y,group.hard,color=N,hatch='///',edgecolor=INK,lw=.35,height=.5,label='Penanda hard negative')
        a.barh(y,group.lainnya,left=group.hard,color='#BCC5C0',edgecolor=INK,lw=.35,height=.5,label='Lainnya')
        for i,r in enumerate(group.itertuples()):
            if r.hard>=8:inside(a,r.hard/2,i,idn(r.hard))
            mark_num(a,r.hard+r.lainnya+1,i,idn(r.hard+r.lainnya),va='center')
        a.set(yticks=y,yticklabels=group.kategori,xlim=(0,104))
        a.invert_yaxis()
    f.legend(handles=[Patch(facecolor=N,hatch='///',label='Penanda hard negative'),
                      Patch(facecolor='#BCC5C0',label='Lainnya')],
             loc='outside lower center',ncols=2,frameon=False)
    return f


def gambar_13(d):
    f,a=figure(3.5);axis(a,'Probabilitas promosi')
    d=d.sort_values('probabilitas_promosi')
    x=d.probabilitas_promosi
    y=np.arange(len(d))
    a.hlines(y,0,x,color=R,lw=1.35);a.scatter(x,y,color=R,marker='x',s=40,zorder=3)
    threshold=d.batas_probabilitas.iloc[0]
    a.axvline(threshold,color=G,ls='--')
    for yy,xx in zip(y,x):mark_num(a,xx-.012,yy+.16,percent(xx,1),ha='right')
    a.set(yticks=y,yticklabels=d.website, xlim=(0,.73),ylim=(-.45,4.6))
    a.text(threshold+.015,4.48,'Ambang '+percent(threshold,2),fontsize=8.5,va='top')
    a.xaxis.set_major_formatter(FuncFormatter(lambda v,_:percent(v)))
    return f


def gambar_14(d):
    f,a=figure(3.5);axis(a,'Macro-F1 kontrol V9')
    y=np.arange(len(d))
    a.hlines(y,d.ditahan,d.dalam_fold,color=G,lw=1)
    a.scatter(d.ditahan,y,marker='s',color=N,label='Grup ditahan',zorder=3)
    a.scatter(d.dalam_fold,y,marker='o',color=Y,edgecolor=INK,label='Dalam fold',zorder=3)
    a.set(yticks=y,yticklabels=d.fold,xlim=(.66,1.025));a.invert_yaxis()
    a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:idn(x,2)))
    a.legend(loc='lower left',frameon=False)
    for x in (d.ditahan.iloc[-1],d.dalam_fold.iloc[-1]):
        mark_num(a,x,3.78,idn(x,3),ha='center',va='bottom')
    return f


def gambar_15(d):
    f,a=figure(3.65)
    labels=['Nonpromosi','Promosi']
    m=d.pivot(index='acuan',columns='prediksi',values='jumlah').loc[labels,labels].to_numpy()
    for i in range(2):
        for j in range(2):
            error=i!=j and m[i,j]>0
            color=R if error else (N if i==j==0 else P if i==j==1 else GRID)
            a.add_patch(plt.Rectangle((j,i),1,1,facecolor=color,edgecolor='white',linewidth=3,
                                      hatch='/' if error else None))
            ink='white' if error or i==j==0 else INK
            backing=dict(facecolor=color, edgecolor='none', pad=2) if error else None
            a.text(j+.5,i+.43,idn(m[i,j]),fontsize=22,fontweight='bold',ha='center',va='center',
                   color=ink,bbox=backing)
            a.text(j+.5,i+.68,[['TN','FP'],['FN','TP']][i][j],fontsize=9,ha='center',va='center',
                   color=ink,bbox=backing)
    a.set(xlim=(0,2),ylim=(2,0),xticks=[.5,1.5],yticks=[.5,1.5],xticklabels=labels,yticklabels=labels,
          xlabel='Prediksi',ylabel='Acuan manual')
    a.set_aspect('equal');a.tick_params(length=0)
    for spine in a.spines.values():spine.set_visible(False)
    return f


def forest(a,d,color,marker):
    for y,(v,lo,hi) in enumerate(zip(d.nilai,d.bawah,d.atas)):
        a.errorbar(v,y,xerr=[[max(0,v-lo)],[max(0,hi-v)]],fmt=marker,color=color,capsize=3,lw=1.25)
    return np.arange(len(d))


def gambar_16(d):
    f,a=figure(3.5);axis(a,'Skor dan interval Wilson 95%')
    for i,r in enumerate(d.itertuples()):
        color=N if r.kelas=='Nonpromosi' else P
        a.errorbar(r.nilai,i,xerr=[[max(0,r.nilai-r.bawah)],[max(0,r.atas-r.nilai)]],
                   fmt='o' if r.metrik=='recall' else 's',color=color,capsize=3)
        mark_num(a,.58,i,f'{r.pembilang}/{r.penyebut}',va='center')
    a.set(xlim=(.57,1.018),yticks=range(len(d)),yticklabels=[f'{r.kelas} · {r.metrik}' for r in d.itertuples()])
    a.invert_yaxis();a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:percent(x)))
    return f


def gambar_17(d):
    f,axs=figure(3.7,ncols=2,gridspec_kw={'width_ratios':[2.1,1.1]})
    a,b=axs;base=d[d.model=='Baseline']
    axis(a,'Macro-F1 baseline dan IK 95%')
    forest(a,base,N,'o')
    for i,v in enumerate(base.nilai):mark_num(a,v,i-.15,idn(v,4),ha='center',va='bottom')
    a.set(xlim=(.77,1.005),ylim=(1.55,-.55), yticks=[0,1],yticklabels=base.panel)
    a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:idn(x,2)))
    b.axis('off')
    v=d[d.model=='V9'].nilai.iloc[0]
    b.add_patch(FancyBboxPatch((.04,.18),.91,.66,transform=b.transAxes,boxstyle='round,pad=.02',
                              facecolor='#F7F8F9',edgecolor=GRID))
    b.text(.5,.66,'Kontrol V9',ha='center',transform=b.transAxes,fontsize=9,fontweight=600)
    b.text(.5,.53,idn(v,3),ha='center',transform=b.transAxes,fontsize=15,fontweight='bold')
    b.text(.5,.35,'Model dan data berbeda,\ntidak sebanding langsung',ha='center',
           transform=b.transAxes,fontsize=8.5,fontstyle='italic')
    return f


def gambar_18(d):
    f,a=figure(3.5);axis(a,'Jumlah nonpromosi uji','Batas bawah Wilson 95%',grid='both')
    a.plot(d.n,d.wilson_bawah,color=N)
    p=d[d.titik]
    a.scatter(p.n,p.wilson_bawah,color=Y,edgecolor=INK,zorder=3)
    for r in p.itertuples():a.annotate(f'n={r.n} · {percent(r.wilson_bawah,1)}',
        xy=(r.n,r.wilson_bawah),xytext=(7,-16 if r.n==44 else 4),textcoords='offset points',fontsize=8.5)
    a.set(xlim=(5,100),ylim=(.54,1));a.yaxis.set_major_formatter(FuncFormatter(lambda x,_:percent(x)))
    return f


def gambar_19(d):
    f,a=figure(3.4);axis(a,'Jumlah halaman uji ronde 2')
    for i,r in enumerate(d.itertuples()):
        color=N if r.alokasi=='Nonpromosi' else P
        a.barh(i,r.lolos_label,color=color,height=.52,edgecolor=INK,lw=.45,hatch='//' if i else '')
        a.barh(i,r.dibuang,left=r.lolos_label,color=R,height=.52,edgecolor=INK,lw=.45,hatch='xx')
        inside(a,r.lolos_label/2,i,idn(r.lolos_label),bool(i))
        mark_num(a,r.dikunci+.7,i,'+'+idn(r.dibuang)+' dibuang',va='center')
    a.set(yticks=[0,1],yticklabels=d.alokasi,xlim=(0,39));a.invert_yaxis()
    return f


def gambar_20(d):
    f,axs=figure(4.1,ncols=2,sharex=True,sharey=True)
    p1='PC1 ('+percent(d.var1.iloc[0],1)+')'; p2='PC2 ('+percent(d.var2.iloc[0],1)+')'
    left,right=axs
    for a in axs:
        axis(a,p1,p2 if a is left else None,grid='both')
        a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:idn(x,2)))
        a.yaxis.set_major_formatter(FuncFormatter(lambda x,_:idn(x,2)))
    for label,(c,m) in {'nonpromosi':(N,'o'),'promosi':(P,'^')}.items():
        data=d[d.label==label]
        left.scatter(data.pc1,data.pc2,color=c,marker=m,s=15,alpha=.75,label=label.capitalize(),linewidths=.35,edgecolors=INK)
    split=d.assign(blok=d.peruntukan.map({'uji_baru':'Uji awal','uji_baru_np':'Uji ronde 2',
                                         'uji_baru_promosi':'Uji ronde 2','train':'Latih','audit_train':'Audit latih'}))
    for label,(c,m) in {'Latih':(G,'o'),'Audit latih':(N,'s'),'Uji awal':(Y,'D'),'Uji ronde 2':(P,'^')}.items():
        group=split[split.blok==label]
        right.scatter(group.pc1,group.pc2,color=c,marker=m,s=15,alpha=.70,label=label,linewidths=.35,edgecolors=INK)
    for a in axs:a.legend(loc='best',frameon=True,edgecolor=GRID,fontsize=8)
    return f


def gallery(images,output,font):
    canvas=Image.new('RGB',(1800,1560),'white')
    draw=ImageDraw.Draw(canvas)
    textfont=ImageFont.truetype(str(font),22) if font.exists() else ImageFont.load_default(size=22)
    for i,path in enumerate(images):
        x=(i%4)*450; y=(i//4)*312
        with Image.open(path) as orig:
            pic=orig.convert('RGB'); pic.thumbnail((422,267),Image.Resampling.LANCZOS)
            canvas.paste(pic,(x+(450-pic.width)//2,y+32+(267-pic.height)//2))
        draw.text((x+17,y+4),f'{i+1:02d}',font=textfont,fill=INK)
        draw.line((x+54,y+19,x+429,y+19),fill=GRID,width=1)
        draw.rectangle((x+4,y+3,x+446,y+309),outline=GRID,width=1)
    canvas.save(output/'galeri.png',dpi=(300,300))



def report_preview(images, output, fonts, available):
    """Susun dua gambar per halaman A4 dengan caption di luar grafik."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Paragraph, Table, TableStyle

    if available:
        for kind in ('Regular','Bold','Italic'):
            pdfmetrics.registerFont(TTFont(f'Titillium-{kind}', str(fonts/f'TitilliumWeb-{kind}.ttf')))
        regular,bold,italic='Titillium-Regular','Titillium-Bold','Titillium-Italic'
        pdfmetrics.registerFontFamily(regular, normal=regular, bold=bold, italic=italic)
    else:
        regular,bold='Helvetica','Helvetica-Bold'
    with (HERE/'captions.csv').open(encoding='utf-8',newline='') as file:
        captions=list(csv.DictReader(file))

    width,height=A4
    image_width=6.3*72
    side=(width-image_width)/2
    output_file=output/'pratinjau_laporan.pdf'
    pdf=canvas.Canvas(str(output_file),pagesize=A4,invariant=1,initialFontName=regular)
    pdf.setTitle('Pratinjau diagram laporan klasifikasi')
    style=ParagraphStyle('Caption',fontName=regular,fontSize=10,leading=14,
                         alignment=TA_CENTER,textColor=colors.HexColor(INK))
    for index in range(0,len(images),2):
        pdf.setFillColor(colors.HexColor(INK))
        pdf.setFont(bold,12)
        pdf.drawString(side,height-47,'Diagram klasifikasi promosi dan nonpromosi')
        pdf.setStrokeColor(colors.HexColor(GRID))
        pdf.line(side,height-57,width-side,height-57)
        y=height-75
        for img,meta in zip(images[index:index+2],captions[index:index+2],strict=True):
            with Image.open(img) as view:
                h=image_width*view.height/view.width
            pdf.drawImage(str(img),side,y-h,width=image_width,height=h)
            label, title=meta['caption'].split('. ',1)
            title=re.sub(r'\*([^*]+)\*',r'<i>\1</i>',escape(title))
            cap=Paragraph(f'<b>{escape(label)}.</b> {title}',style)
            _,cap_height=cap.wrap(image_width,100)
            cap.drawOn(pdf,side,y-h-4-cap_height)
            y-=h+cap_height+38
        pdf.setFont(regular,9)
        pdf.setFillColor(colors.HexColor(G))
        pdf.drawCentredString(width/2,35,str(index//2+1))
        pdf.showPage()
    appendix_style=ParagraphStyle('Table',fontName=regular,fontSize=9,leading=12,
                                  textColor=colors.HexColor(INK))
    domain_table=pd.read_csv(HERE/'data/gambar_08.csv',keep_default_na=False)
    error_table=pd.read_csv(HERE/'data/gambar_13.csv',keep_default_na=False)
    error_table=error_table.sort_values('probabilitas_promosi',ascending=False)
    tables=[
        ('Gambar 8 · Situs, label acuan, dan merek',
         [('Situs', 'Label acuan', 'Hal.', 'Merek tercatat', 'Asal label')] +
         [(r.website,r.label_acuan.capitalize(),r.total,r.merek_tercatat or 'Tidak tercatat',r.sumber_label)
          for r in domain_table.itertuples()],
         [146,61,31,117,98],
         'Merek mencatat penanda yang ditemukan pada halaman arsip. Angka dalam kurung adalah jumlah halaman.'),
        ('Gambar 13 · Rincian lima salah klasifikasi',
         [('Situs', 'Label manual', 'Prediksi', 'Prob.', 'Merek / domain dirujuk')] +
         [(r.website,r.label.capitalize(),r.prediksi.capitalize(),percent(r.probabilitas_promosi,2),
           r.contoh_merek or r.domain_dirujuk or 'Merek eksternal tidak teridentifikasi')
          for r in error_table.itertuples()],
         [128,63,66,48,148],
         'Merek atau domain yang dirujuk berasal dari isi halaman. Label manual berlaku pada halaman yang dievaluasi.')
    ]
    for title, rows, columns, note in tables:
        pdf.setFillColor(colors.HexColor(INK))
        pdf.setFont(bold,13)
        pdf.drawString(side,height-49,title)
        cells=[[Paragraph(('<b>' if i==0 else '')+escape(str(value))+('</b>' if i==0 else ''),appendix_style)
                for value in row] for i,row in enumerate(rows)]
        table=Table(cells,colWidths=columns)
        table.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.HexColor(GRID)),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F8F9F9')]),
            ('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor(G)),
            ('LINEBELOW',(0,-1),(-1,-1),.6,colors.HexColor(GRID)),
            ('VALIGN',(0,0),(-1,-1),'TOP'),
        ]))
        _, table_height=table.wrap(image_width,height)
        bottom=height-66-table_height
        table.drawOn(pdf,side,bottom)
        foot=Paragraph(escape(note),appendix_style)
        _, note_height=foot.wrap(image_width,100)
        foot.drawOn(pdf,side,bottom-note_height-12)
        pdf.setFont(regular,9)
        pdf.setFillColor(colors.HexColor(G))
        pdf.drawCentredString(width/2,35,str(pdf.getPageNumber()))
        pdf.showPage()
    pdf.save()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tampilkan_domain',action='store_true')
    p.add_argument('--pratinjau_pdf',action='store_true')
    args=p.parse_args()
    fonts=HERE/'fonts'
    available=all((fonts/f'TitilliumWeb-{k}.ttf').is_file() for k in ('Regular','SemiBold','Bold','Italic'))
    if available:
        for kind in ('Regular','SemiBold','Bold','Italic'):font_manager.fontManager.addfont(fonts/f'TitilliumWeb-{kind}.ttf')
    else:
        print('PERINGATAN: Titillium Web tidak lengkap. Menggunakan DejaVu Sans.')
    plt.rcParams.update({'font.family':'Titillium Web' if available else 'DejaVu Sans',
                         'font.size':9,'axes.labelsize':10,'axes.labelweight':'semibold','xtick.labelsize':9,'ytick.labelsize':9,
                         'legend.fontsize':8.5,'text.color':INK,'axes.labelcolor':INK,
                         'xtick.color':INK,'ytick.color':INK,'axes.facecolor':'white',
                         'figure.facecolor':'white','savefig.facecolor':'white','svg.fonttype':'path',
                         'svg.hashsalt':'judol-visualisasi'})
    out=HERE/'_private' if args.tampilkan_domain else HERE
    dest=out/'pilihan';dest.mkdir(parents=True,exist_ok=True)
    mapping={}
    if args.tampilkan_domain:
        names=pd.read_csv(HERE/'_private/peta_domain.csv')
        mapping=dict(zip(names.domain_anonim,names.domain_asli))
    paths=[]
    for n,name in enumerate(NAMES,1):
        data=pd.read_csv(HERE/f'data/gambar_{n:02}.csv')
        if 'domain' in data and mapping and data.domain.dtype==object:
            data['domain']=data.domain.map(lambda x:mapping.get(x,x))
        fig=globals()[f'gambar_{n:02}'](data)
        target=dest/f'{n:02}_{name}'
        fig.savefig(target.with_suffix('.png'),dpi=300)
        svg=target.with_suffix('.svg')
        fig.savefig(svg,metadata={'Date':None})
        svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
        plt.close(fig);paths.append(target.with_suffix('.png'))
    gallery(paths,out,fonts/'TitilliumWeb-Bold.ttf')
    if args.pratinjau_pdf:
        report_preview(paths,out,fonts,available)


if __name__=='__main__':
    main()
