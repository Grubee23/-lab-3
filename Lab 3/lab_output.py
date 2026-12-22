import pandas as pd

def make_page(folder):
    def table(name, cols=None):
        data = pd.read_csv(folder / (name + ".csv"))
        if cols:
            data = data[cols]
        if name != "01_head":
            data = data.rename(columns={"species": "Вид", "mean": "Среднее", "std": "Ст. откл.",
                                        "median": "Медиана", "min": "Мин.", "max": "Макс.",
                                        "count": "n", "Q25": "Q₀,₂₅", "Q75": "Q₀,₇₅"})
        def number(x):
            return f"{x:.6f}".rstrip("0").rstrip(".").replace(".", ",")
        return data.to_html(index=False, border=0, float_format=number)

    slides = [
        table("01_head") +
        "<div class='row'>" + table("02_info") + table("03_counts") + "</div>",
        table("04_stats", ["Признак", "count", "min", "max", "mean", "median", "std"]),
        table("04_stats", ["Признак", "Q25", "Q75", "R", "IQR"]),
        table("05_petals") + "<br>" + table("06_sorted"),
    ]
    for file in sorted(folder.iterdir()):
        if file.suffix == ".png":
            slides.append(f'<img src="{file.name}">')
        if file.suffix == ".html" and file.name != "index.html":
            slides.append(f'<iframe data-src="{file.name}"></iframe>')
        if file.name == "17_share.csv":
            slides.append(table("17_share"))
        if file.name == "19_summary.csv":
            slides.append(table("18_first") + "<br>" + table("19_summary"))
    slides.append('<h3>Все 1000 выборок versicolor</h3><button onclick="part(-1)">Предыдущие 10</button> <button onclick="part(1)">Следующие 10</button><br><br><div id="rows"></div>')
    boot = pd.read_csv(folder / "18_boot.csv").round(4)
    content = "".join("<section>" + slide + "</section>" for slide in slides)
    page = folder / "index.html"
    page.write_text("""<!doctype html><html lang="ru"><meta charset="utf-8">
<title>ЛР 3 — Статистика и визуализация — J3124</title>
<style>
body{margin:0;color:black;font:20px Arial;text-align:center}
nav{height:48px;display:flex;align-items:center;justify-content:center;gap:22px;border-bottom:1px solid #ccc}
button{font:16px Arial;padding:4px 12px;cursor:pointer}
section{display:none;margin:0 auto;width:min(96vw,1080px);padding:16px 0}
.active{display:block}
h3{font-size:21px;margin:0 0 12px}
img,iframe{border:0;width:100%;display:block}
img{max-height:calc(100vh - 86px);object-fit:contain;object-position:top}
iframe{height:min(490px,calc(100vh - 90px))}
table{border-collapse:collapse;font:clamp(17px,2.3vw,26px) 'Times New Roman';margin:auto;width:99%}
td,th{padding:3px 6px;border:2px solid #252525;text-align:center;white-space:nowrap}
.row{display:flex;justify-content:center;gap:40px;margin-top:22px}
.row table{margin:0;align-self:start;width:47%}
.bw section{filter:grayscale(1)}
</style>
<body>
<nav><button onclick="show(i-1)">← Назад</button><span id="counter"></span>
<button onclick="show(i+1)">Далее →</button>
<button onclick="document.body.classList.toggle('bw')">Цвет / чёрно-белый</button></nav>
""" + content + """
<script>
const boot=""" + boot.to_json(orient="values",force_ascii=False) + """;
let start=0;
function part(d){
    start=(start+10*d+boot.length)%boot.length;
    document.getElementById('rows').innerHTML='<table><tr><th>Номер</th><th>Среднее, см</th><th>Медиана, см</th></tr>'+
        boot.slice(start,start+10).map(row=>'<tr><td>'+row.join('</td><td>')+'</td></tr>').join('')+'</table>';
}
part(0);
const pages=document.querySelectorAll('section');
let i=0;
function show(k){
    pages[i].className='';
    i=(k+pages.length)%pages.length;
    pages[i].className='active';
    const frame=pages[i].querySelector('iframe');
    if(frame && !frame.src)frame.src=frame.dataset.src;
    document.querySelector('#counter').textContent=(i+1)+' / '+pages.length;
    window.dispatchEvent(new Event('resize'));
    window.scrollTo(0,0);
}
document.onkeydown=e=>{
    if(e.key==='ArrowRight')show(i+1);
    if(e.key==='ArrowLeft')show(i-1);
};
show(0);
</script></body></html>""", encoding="utf-8")
    return page
