"""Render dashboard penelitian dari CSV agregat. Gunakan Python 3.10+."""
import argparse
import csv
import math
import os
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.font_manager import fontManager, FontProperties
from matplotlib.gridspec import GridSpecFromSubplotSpec
from matplotlib.ticker import FuncFormatter

GREEN, ORANGE, YELLOW, GRAY, RED = "#0F5C3A", "#F28C28", "#F2C811", "#6B7280", "#D9232E"
INK = "#202825"
BASE = Path(__file__).resolve().parent
LIMITS = (
    "Panel gabungan kecil dan mencakup 21 halaman yang sebelumnya pernah dievaluasi.",
    "Artefak V11 asli belum ditemukan. Evaluasi panel memakai baseline beku.",
    "Label tambahan berasal dari satu anotator. Irisan dengan riwayat domain belum diperiksa penuh.",
)
CONTEXT = "Kontrol V9 dan baseline memakai model, data, serta protokol evaluasi berbeda."


def angka(value, digits=0):
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def persen(value, digits=1):
    return angka(100 * value, digits) + "%"


def wilson(success, total):
    if total <= 0 or not 0 <= success <= total:
        raise ValueError("Interval Wilson memerlukan 0 ≤ pembilang ≤ penyebut dan penyebut positif.")
    z = 1.959963984540054
    p = success / total
    denom = 1 + z*z / total
    center = (p + z*z / (2*total)) / denom
    spread = z * math.sqrt(p * (1-p) / total + z*z / (4*total*total)) / denom
    return max(0, center-spread), min(1, center+spread)


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["kelompok", "kategori", "nilai", "sumber"]:
            raise ValueError("Header CSV harus memuat kelompok, kategori, nilai, sumber.")
        data = {}
        for row in reader:
            key = (row["kelompok"], row["kategori"])
            value = float(row["nilai"])
            if key in data or not math.isfinite(value) or not row["sumber"].strip():
                raise ValueError(f"Baris sumber tidak valid: {key}")
            data[key] = value
    return data


def configure():
    font_file = os.environ.get("TITILLIUM_FONT")
    font = "DejaVu Sans"
    if font_file and Path(font_file).is_file():
        fontManager.addfont(font_file)
        font = FontProperties(fname=font_file).get_name()
    plt.rcParams.update({
        "font.family": [font, "DejaVu Sans"], "font.size": 10,
        "text.color": INK, "axes.labelcolor": INK, "axes.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.spines.bottom": False,
        "xtick.color": INK, "ytick.color": INK, "svg.fonttype": "path",
    })
    return font


def plot_caption(fig, anchor, how, limit="", compact=False):
    x, y = anchor
    wrap = lambda s: textwrap.fill(s, 68 if compact else 94)
    fig.text(x, y, wrap("Cara membaca · " + how), fontsize=9, va="top")
    if limit:
        offset = .017 if compact else .043
        if len("Cara membaca · " + how) > (68 if compact else 94):
            offset *= 1.8
        fig.text(x, y-offset, wrap("Keterbatasan · " + limit), fontsize=9, va="top", color="#4B5551")


def annotate(ax, text, point, position, color=GREEN, **kw):
    ax.annotate(text, xy=point, xytext=position, fontsize=9, color=INK,
                arrowprops={"arrowstyle":"->", "color":color, "lw":1.3}, **kw)


def panel_specs(data):
    def group(name):
        return {k: value for (g,k),value in data.items() if g == name}

    m = group("matriks")
    tp, fn, fp, tn = (m[key] for key in ("Promosi → Promosi", "Promosi → Nonpromosi",
                                       "Nonpromosi → Promosi", "Nonpromosi → Nonpromosi"))
    train = group("latih")
    test = {"nonpromosi": tn+fp, "promosi": tp+fn}
    positive_recall = tp/(tp+fn)
    specs = []

    def add(name, title, draw, how, insights, limit=""):
        specs.append(dict(name=name,title=title,draw=draw,how=how,insights=insights,limit=limit))

    for name, label, classes in (("komposisi_latih","sisi latih",train),("komposisi_uji","panel uji",test)):
        total = sum(classes.values())
        share = classes["nonpromosi"]/total
        majority = max(classes,key=classes.get)
        def donut(ax, classes=classes, total=total, majority=majority):
            ordered = ["promosi","nonpromosi"]
            vals = [classes[k] for k in ordered]
            wedges, _ = ax.pie(vals, startangle=90, counterclock=False, colors=[ORANGE,GREEN],
                              radius=.94, wedgeprops={"width":.33,"edgecolor":"white","linewidth":2})
            wedges[0].set_hatch("//")
            ax.text(0,0,angka(total),ha="center",va="center",fontsize=17,fontweight="bold")
            for k,v,w in zip(ordered,vals,wedges):
                theta = math.radians((w.theta1+w.theta2)/2)
                x,y = math.cos(theta),math.sin(theta)
                label = f"{k.capitalize()}\n{angka(v)} · {persen(v/total)}"
                if k == majority:
                    annotate(ax,label,(.85*x,.85*y),(1.05 if x>=0 else -1.05,.68*y),
                             ha="left" if x>=0 else "right",va="center")
                else:
                    ax.text(1.05 if x>=0 else -1.05,.75*y,label,
                            ha="left" if x>=0 else "right",va="center",fontsize=9)
            ax.set(xlim=(-1.83,1.83),ylim=(-1.03,1.03))
        add(name,f"{majority.capitalize()} mencakup {persen(classes[majority]/total)} {label}",
            donut,"Bandingkan luas kedua irisan dan baca jumlah di sampingnya.",
            [f"{label.capitalize()} mencakup {angka(total)} halaman.",f"Nonpromosi mencakup {persen(share)}."])

    growth = {**group("nonpromosi"),"Sisi latih":train["nonpromosi"]}
    def growth_plot(ax):
        x=list(growth); y=list(growth.values())
        bars=ax.bar(x,y,color=GREEN,width=.59)
        ax.bar_label(bars,labels=[angka(v) for v in y],padding=3,fontsize=10)
        ax.set_ylim(0,max(y)*1.36)
        ax.set_ylabel("Halaman nonpromosi")
        annotate(ax,"Cakupan kini",(3,y[-1]),(2.08,max(y)*1.23))
    add("nonpromosi",f"Nonpromosi sisi latih tercatat {angka(train['nonpromosi'])} halaman",
        growth_plot,"Baca jumlah halaman pada tiap versi dari kiri ke kanan.",
        [f"V9 mencatat {angka(growth['V9'])} dan V11 mencatat {angka(growth['V11'])} halaman.",
         f"Cakupan sisi latih kini memuat {angka(train['nonpromosi'])} halaman."],
        "Cakupan data tiap versi berbeda.")

    first,second=group("crawl_1"),group("crawl_2")
    def crawl_plot(ax):
        labels1=["URL dicoba","Lolos","Latih","Panel ditahan"]
        labels2=["URL dicoba","Kandidat baru","Kandidat gabungan","Irisan","Kandidat aktif"]
        v1=list(first.values()); v2=list(second.values())
        vals=v1+v2
        positions=[0,1,2,3,5,6,7,8,9]
        colors=[GRAY,GREEN,GREEN,YELLOW,GRAY,GREEN,GRAY,ORANGE,GREEN]
        bars=ax.barh(positions,vals,color=colors,height=.67)
        rates=[None,v1[1]/v1[0],v1[2]/v1[1],v1[3]/v1[1],
               None,v2[1]/v2[0],None,v2[3]/v2[2],v2[4]/v2[2]]
        ax.bar_label(bars,labels=[angka(v)+(f" · {persen(p)}" if p is not None else "") for v,p in zip(vals,rates)],
                     fontsize=9,padding=4)
        ax.set_yticks(positions,["T1 · "+k for k in labels1]+["T2 · "+k for k in labels2])
        ax.invert_yaxis()
        ax.set_xlim(0,max(vals)*1.56)
        annotate(ax,"Pool gabungan",(v2[2]*.89,7),(max(vals)*.76,6.45),color=GRAY)
        ax.set_xlabel("URL atau kandidat sesuai tahap")
    add("crawling",f"Tahap 1 meloloskan {angka(first['Lolos'])} URL dan pool tahap 2 menyisakan {angka(second['Kandidat aktif'])}",
        crawl_plot,"Baca tiap tahap sendiri. Persentase latih dan panel dihitung dari URL yang lolos.",
        [f"Tahap 1 meloloskan {persen(first['Lolos']/first['URL dicoba'])} URL.",
         f"Pool tahap 2 menyisakan {persen(second['Kandidat aktif']/second['Kandidat gabungan'])} kandidat."],
        "Pool gabungan mencakup kandidat lama.")

    def matrix(ax):
        vals=((tn,fp),(fn,tp))
        ax.set(xlim=(-.55,2.04),ylim=(1.63,-.57),aspect="auto")
        for i,row in enumerate(vals):
            for j,value in enumerate(row):
                color = RED if i!=j and value else GREEN if i==j else GRAY
                alpha = (.18 if i!=j else (.18+.20*value/max(tn,tp))) if value else .09
                face=tuple(1-alpha+alpha*c for c in to_rgb(color))
                ax.add_patch(plt.Rectangle((j-.48,i-.47),.96,.94,facecolor=face,edgecolor="white"))
                ax.text(j,i,angka(value),ha="center",va="center",fontsize=18,fontweight="bold",
                        color=color if value !=0 else INK)
        ax.set_xticks([0,1],["Nonpromosi","Promosi"])
        ax.set_yticks([0,1],["Nonpromosi","Promosi"])
        ax.set_xlabel("Prediksi model")
        ax.set_ylabel("Label manusia")
        annotate(ax,"Promosi\nterlewat",(.28,1.18),(1.43,1.30),color=RED,ha="left")
    add("confusion_matrix",f"{angka(fn)} promosi terlewat dan {angka(fp)} nonpromosi ditandai keliru",
        matrix,"Baris menunjukkan label manusia dan kolom menunjukkan prediksi model.",
        [f"Model mengenali {angka(tp)} dari {angka(tp+fn)} promosi.",f"Model mengenali {angka(tn)} dari {angka(tn+fp)} nonpromosi."])

    metrics=[("Recall promosi",tp,tp+fn,ORANGE),("Precision promosi",tp,tp+fp,ORANGE),
             ("Recall nonpromosi",tn,tn+fp,GREEN),("Precision nonpromosi",tn,tn+fn,GREEN)]
    def dots(ax, entries, percent=False):
        ax.set_xlim(0,1.018)
        ax.set_xticks([0,.2,.4,.6,.8,1])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_: angka(x,1)))
        ax.grid(axis="x",color="#E6E9E7",linewidth=.65)
        ax.set_axisbelow(True)
        ax.set_yticks(range(len(entries)),[e[0] for e in entries])
        ax.set_ylim(len(entries)-.5,-.55)
        for y,(_,value,lo,hi,color) in enumerate(entries):
            ax.errorbar(value,y,xerr=[[max(0,value-lo)],[max(0,hi-value)]],fmt="o",ms=6,
                        color=color,capsize=3,lw=1.5)
            ax.text(1.045,y,persen(value) if percent else angka(value,3),va="center",fontsize=10)
    def metric_plot(ax):
        dots(ax,[(k,a/b,*wilson(a,b),c) for k,a,b,c in metrics],True)
        ax.axvline(.8,color=GRAY,ls=":",lw=1)
        annotate(ax,"Promosi terdeteksi",(positive_recall,0),(.08,.45),color=ORANGE)
    add("metrik_kelas",f"Recall promosi mencapai {persen(positive_recall)} pada panel gabungan",
        metric_plot,"Titik adalah skor. Garis mendatar menunjukkan interval Wilson 95%.",
        [f"Recall promosi {persen(positive_recall)}.", f"Precision promosi {persen(tp/(tp+fp))}."],
        "Garis 0,8 adalah acuan visual.")

    scores=group("macro_nilai")
    lo,hi=group("macro_bawah"),group("macro_atas")
    def macro_plot(ax):
        dots(ax,[(f"{k}\n{angka(lo[k],3)}–{angka(hi[k],3)}",v,lo[k],hi[k],GREEN) for k,v in scores.items()])
        annotate(ax,"Gabungan",(scores["Panel gabungan"],1),(.27,1.33))
    add("macro_f1",f"Macro-F1 baseline pada panel gabungan {angka(scores['Panel gabungan'],3)}",
        macro_plot,"Titik adalah Macro-F1. Garis menunjukkan interval bootstrap 95% per domain.",
        [f"Ronde 2 menghasilkan Macro-F1 {angka(scores['Ronde 2 saja'],3)}.",
         f"Interval panel gabungan membentang dari {angka(lo['Panel gabungan'],3)} sampai {angka(hi['Panel gabungan'],3)}."],
        "Panel gabungan mencakup ronde 2.")

    v9=group("v9")
    inside,held=v9["Dalam-fold"],v9["Grup ditahan"]
    delta=inside-held
    def v9_plot(ax):
        ax.set(xlim=(0,1),ylim=(-.58,.62),yticks=[])
        ax.set_xticks([0,.2,.4,.6,.8,1])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_: angka(x,1)))
        ax.hlines(0,held,inside,color=GRAY,lw=3)
        ax.scatter([held,inside],[0,0],c=[GREEN,ORANGE],s=95,zorder=3)
        ax.text(held,-.18,f"Grup ditahan\n{angka(held,3)}",ha="right",va="top")
        ax.text(inside,.13,f"Dalam-fold\n{angka(inside,3)}",ha="right",va="bottom")
        annotate(ax,"Acuan generalisasi",(held,0),(.19,.03))
    add("validasi_v9",f"Macro-F1 V9 berselisih {angka(delta,3)} pada grup yang ditahan",
        v9_plot,"Baca posisi kedua titik pada sumbu Macro-F1 yang sama.",
        [f"Rata-rata dalam-fold {angka(inside,3)} dan grup ditahan {angka(held,3)}.",
         f"Perbedaan keduanya {angka(delta,3)} poin Macro-F1."],
        "V9 memakai model dan data berbeda dari baseline.")
    return specs, (sum(train.values()),sum(test.values()),scores["Panel gabungan"],positive_recall)


def plot(ax, spec, compact=False, title_size=12):
    ax.set_title(textwrap.fill(spec["title"], 38 if compact else 64),loc="left",fontsize=title_size,pad=9)
    ax.tick_params(length=0,labelsize=9)
    spec["draw"](ax)


def render(data_path=BASE/"data_dashboard.csv", out=BASE):
    font=configure()
    data=load(Path(data_path))
    specs,kpis=panel_specs(data)
    out=Path(out)
    images=out/"gambar"
    images.mkdir(parents=True,exist_ok=True)
    # Kanvas orientasi lanskap untuk pembacaan di layar.
    fig=plt.figure(figsize=(19.2,12),facecolor="white")
    gs=fig.add_gridspec(5,6,left=.125,right=.935,top=.80,bottom=.105,
                        height_ratios=[1,1.43,1.12,.04,.01],hspace=.66,wspace=1.8)
    fig.text(.06,.956,"Klasifikasi konten promosi",fontsize=24,fontweight="bold")
    fig.text(.06,.922,"Ringkasan data dan evaluasi · hasil indikatif pada panel uji terbatas",fontsize=13)
    for i,(name,value) in enumerate(zip(("Sisi latih proyek","Panel uji gabungan","Macro-F1 baseline","Recall promosi"),
                         (angka(kpis[0]),angka(kpis[1]),angka(kpis[2],3),persen(kpis[3])))):
        x=.06+i*.225
        fig.text(x,.871,value,fontsize=22,fontweight="bold",color=GREEN)
        fig.text(x+.074,.875,name,fontsize=10)
    slots=[gs[0,:2],gs[0,2:4],gs[0,4:],gs[1,:3],gs[1,3:],gs[2,:2],gs[2,2:4],gs[2,4:]]
    for spec,slot in zip(specs,slots):
        inner=GridSpecFromSubplotSpec(2,1,slot,height_ratios=[1,.28],hspace=.38)
        ax=fig.add_subplot(inner[0,0])
        plot(ax,spec,compact=True)
        cap=inner[1,0].get_position(fig)
        plot_caption(fig,(cap.x0,cap.y1),spec["how"],spec["limit"],compact=True)
    fig.text(.06,.102,"Keterbatasan",fontsize=12,fontweight="bold")
    fig.text(.06,.084,"\n".join(f"• {line}" for line in (*LIMITS,CONTEXT)),
             fontsize=10,va="top",linespacing=1.35)
    fig.savefig(out/"dashboard_utama.png",dpi=300)
    plt.close(fig)

    with (out/"captions.csv").open("w",newline="",encoding="utf-8") as file:
        writer=csv.writer(file)
        writer.writerow(["file","caption","cara_membaca","insight","keterbatasan"])
        for i,spec in enumerate(specs,1):
            name=f"{i:02d}_{spec['name']}"
            fig,ax=plt.subplots(figsize=(6.3,3.6),facecolor="white")
            fig.subplots_adjust(left=.27 if i in (4,6,7) else .20 if i==5 else .13,
                                right=.88 if i in (6,7) else .95,bottom=.31,top=.81 if i==4 else .84)
            plot(ax,spec)
            plot_caption(fig,(.045,.125),spec["how"],spec["limit"])
            for ext in ("png","svg"):
                fig.savefig(images/f"{name}.{ext}",dpi=300)
            plt.close(fig)
            writer.writerow([f"{name}.png",f"Gambar {i}. {spec['title']}.",spec["how"],
                            " ".join(spec["insights"]),spec["limit"]])
    return font


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=BASE/"data_dashboard.csv")
    parser.add_argument("--out",type=Path,default=BASE)
    args=parser.parse_args()
    print("Font:",render(args.data,args.out))
