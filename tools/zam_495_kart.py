"""Tantuni zammı (26 Aralık 2026, 440 TL'den 495 TL'ye) paylaşım kartı (1200x1500, X, LinkedIn ve Instagram için tek kart).

index.html'deki tantuniData'dan basamaklı çizgi, yılın en yüksek değerleri ve
1 Ocak 2027 için koşullu nokta (tantuni fiyatı aynı kalırsa) çizer.
Çıktı: tools/zam-495-karti.html, sonra başsız Chrome ile çekilir.
"""
import re
import datetime as dt
from pathlib import Path

YENI_UCRET = 36521          # 2027 net asgari ücret (ÇSGB, 23 Ara 2026)
YENI_TARIH = dt.date(2027, 1, 1)

KOK = Path(__file__).resolve().parent.parent
src = (KOK / 'index.html').read_text(encoding='utf-8')
rows = re.findall(r"\{date:'(\d{4}-\d\d-\d\d)', price:([\d.]+), usd:[\d.]+, minWage:(\d+)", src)
rows = [(dt.date.fromisoformat(d), float(p), int(w)) for d, p, w in rows]
pts = [(d, w / p) for d, p, w in rows]

baz = next(c for d, c in pts if d == dt.date(2020, 12, 17))
son_d, son = pts[-1]
fiyat = rows[-1][1]
yeni = YENI_UCRET / fiyat
# geçen yılbaşı: 1 Ocak 2026 satırı
gecen_fiyat, gecen_ucret = next((p, w) for d, p, w in rows if d == dt.date(2026, 1, 1))
gecen = gecen_ucret / gecen_fiyat
ucret_zam = (YENI_UCRET / gecen_ucret - 1) * 100
tantuni_zam = (fiyat / gecen_fiyat - 1) * 100
binlik = lambda x: f'{int(x):,}'.replace(',', '.')
assert son == min(c for _, c in pts)      # 'kayıtlardaki en düşük' savı
assert yeni < max(c for d, c in pts if d.year == 2026)  # zincir sürüyor

zirve = {}
for d, c in pts:
    if d.year >= 2021 and (d.year not in zirve or c > zirve[d.year][1]):
        zirve[d.year] = (d, c)
onceki_zirve = zirve[max(zirve)][1]
esik = YENI_UCRET / onceki_zirve     # bu fiyatın üstünde 2027 zirvesi düşer

AYLAR = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos',
         'Eylül', 'Ekim', 'Kasım', 'Aralık']


def tr(x, nd=1):
    return f'{x:.{nd}f}'.replace('.', ',')


def svg(W, H, pad_l=8, pad_r=70, pad_t=50, pad_b=40, yazi=1.15):
    d0, d1 = pts[0][0], dt.date(2027, 3, 1)
    ymax = 170.0
    iw, ih = W - pad_l - pad_r, H - pad_t - pad_b

    def X(d):
        return pad_l + (d - d0).days / (d1 - d0).days * iw

    def Y(v):
        return pad_t + (1 - v / ymax) * ih

    yol = []
    for i, (d, c) in enumerate(pts):
        x, y = X(d), Y(c)
        yol.append(f'M{x:.1f},{y:.1f}' if i == 0 else f'V{y:.1f}')
        sonraki = pts[i + 1][0] if i + 1 < len(pts) else son_d
        yol.append(f'H{X(sonraki):.1f}')
    cizgi = ' '.join(yol)
    alan = f'{cizgi} V{Y(0):.1f} H{X(d0):.1f} Z'

    fs = lambda n: f'{n * yazi:.1f}'
    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">',
         '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#ff8c42" stop-opacity="0.30"/>'
         '<stop offset="1" stop-color="#ff8c42" stop-opacity="0.02"/></linearGradient></defs>']
    for v in (50, 100, 150):
        o.append(f'<line x1="{pad_l}" x2="{W - 44 * yazi:.1f}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" '
                 f'stroke="rgba(255,255,255,0.07)" stroke-dasharray="4 6"/>')
        o.append(f'<text x="{W - 2}" y="{Y(v) + 5:.1f}" text-anchor="end" fill="#6e6e8c" font-size="{fs(15)}">{v}</text>')
    for y in range(2021, 2028):
        x = X(dt.date(y, 1, 1))
        o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{pad_t - 10}" y2="{Y(0):.1f}" stroke="rgba(255,255,255,0.06)"/>')
        o.append(f'<text x="{x + 6:.1f}" y="{H - 10}" fill="#8585a5" font-size="{fs(16)}" font-weight="600">{y}</text>')
    o.append(f'<line x1="{pad_l}" x2="{W - 44 * yazi:.1f}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="rgba(255,255,255,0.14)"/>')
    o.append(f'<path d="{alan}" fill="url(#g)"/>')
    o.append(f'<path d="{cizgi}" fill="none" stroke="#ff8c42" stroke-width="3.2" stroke-linejoin="round"/>')
    # koşullu 2027 adımı
    xs, ys = X(son_d), Y(son)
    xn, yn = X(YENI_TARIH), Y(yeni)
    o.append(f'<path d="M{xs:.1f},{ys:.1f} H{xn:.1f} V{yn:.1f} H{X(d1) - 4:.1f}" fill="none" stroke="#ffb347" '
             f'stroke-width="3" stroke-dasharray="6 6"/>')
    # yıllık zirveler
    zp = [zirve[y] for y in sorted(zirve)]
    o.append('<polyline points="' + ' '.join(f'{X(d):.1f},{Y(c):.1f}' for d, c in zp) +
             '" fill="none" stroke="#ff4757" stroke-width="2.2" stroke-dasharray="7 6" opacity="0.85"/>')
    o.append(f'<line x1="{X(zp[-1][0]):.1f}" y1="{Y(zp[-1][1]):.1f}" x2="{xn:.1f}" y2="{yn:.1f}" '
             f'stroke="#ffb347" stroke-width="2.2" stroke-dasharray="3 5"/>')
    for d, c in zp:
        o.append(f'<circle cx="{X(d):.1f}" cy="{Y(c):.1f}" r="{fs(6)}" fill="#ff4757" stroke="#0f0f13" stroke-width="2"/>')
        o.append(f'<text x="{X(d):.1f}" y="{Y(c) - 14:.1f}" text-anchor="middle" fill="#ff6b78" '
                 f'font-size="{fs(21)}" font-weight="800">{round(c)}</text>')
    o.append(f'<circle cx="{xn:.1f}" cy="{yn:.1f}" r="{fs(8)}" fill="#0f0f13" stroke="#ffb347" stroke-width="3"/>')
    o.append(f'<text x="{xn:.1f}" y="{yn - 18:.1f}" text-anchor="middle" fill="#ffb347" '
             f'font-size="{fs(26)}" font-weight="900">{round(yeni)}?</text>')
    xb, yb = X(dt.date(2020, 12, 17)), Y(baz)
    o.append(f'<circle cx="{xb:.1f}" cy="{yb:.1f}" r="{fs(6)}" fill="#c7c7dd"/>')
    o.append(f'<text x="{xb:.1f}" y="{yb + 30:.1f}" text-anchor="start" fill="#c7c7dd" font-size="{fs(19)}" font-weight="700">{round(baz)}</text>')
    o.append(f'<circle cx="{xs:.1f}" cy="{ys:.1f}" r="{fs(7)}" fill="#ff8c42" stroke="#0f0f13" stroke-width="2.5"/>')
    o.append(f'<text x="{xs - 12:.1f}" y="{ys + 34:.1f}" text-anchor="end" fill="#ff8c42" font-size="{fs(24)}" font-weight="900">{round(son)}</text>')
    o.append('</svg>')
    return '\n'.join(o)


zincir = ', '.join(str(round(zirve[y][1])) for y in sorted(zirve))
HEAD = ('<!DOCTYPE html>\n<html lang="tr">\n<head>\n<meta charset="UTF-8">\n'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">\n')

html = HEAD + f"""<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1200px; height: 1500px; }}
  body {{ font-family: 'Inter', sans-serif; color: #f0f0f5; position: relative; padding: 56px 60px 0;
    background: radial-gradient(ellipse 60% 55% at 70% 30%, rgba(255,140,66,0.12) 0%, transparent 62%),
                linear-gradient(150deg, #0f0f13 0%, #1a0f05 52%, #0f0a05 100%); }}
  .ust {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .marka {{ font-size: 23px; font-weight: 700; color: #ff8c42; }}
  .tarih {{ font-size: 19px; color: #8585a5; font-weight: 500; }}
  h1 {{ font-size: 58px; font-weight: 900; letter-spacing: -1.2px; line-height: 1.1; margin-top: 26px; }}
  h1 span {{ color: #ff8c42; }}
  .alt-yazi {{ font-size: 22px; margin-top: 16px; color: #a8a8c4; font-weight: 500; line-height: 1.45; }}
  .kutular {{ display: grid; grid-template-columns: 1fr 1fr 1.12fr; gap: 16px; margin-top: 30px; }}
  .kutu {{ background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.07); border-radius: 16px; padding: 22px 28px; }}
  .kutu-ad {{ font-size: 19px; color: #9a9ab8; font-weight: 600; margin-bottom: 6px; }}
  .sayi {{ display: flex; align-items: baseline; gap: 16px; font-size: 64px; font-weight: 900; letter-spacing: -2px; }}
  .eski {{ color: #8a8aa6; }} .ok {{ color: #ff8c42; font-weight: 700; }}
  .yeni {{ color: #ffb347; text-shadow: 0 0 34px rgba(255,179,71,0.45); }}
  .kutu-alt {{ font-size: 17px; color: #8585a5; margin-top: 4px; }}
  .grafik-ad {{ font-size: 24px; font-weight: 700; margin-top: 30px; }}
  .grafik {{ margin-top: 0; }}
  .lejant {{ display: flex; gap: 26px; color: #a8a8c4; font-size: 17px; margin-top: 12px; }}
  .lejant i {{ display: inline-block; width: 18px; height: 4px; border-radius: 2px; margin-right: 8px; vertical-align: middle; }}
  .not {{ margin-top: 26px; padding: 20px 24px; background: rgba(255,140,66,0.08); border-left: 3px solid #ff8c42;
         border-radius: 10px; font-size: 22px; color: #d8d8ea; line-height: 1.55; }}
  .not b {{ color: #ffb347; }}
  .alt {{ position: absolute; left: 60px; right: 60px; bottom: 44px; border-top: 1px solid rgba(255,255,255,0.08);
         padding-top: 20px; text-align: center; font-size: 25px; font-weight: 700; color: #ff8c42; }}
</style>
</head>
<body>
  <div class="ust"><div class="marka">🌯 Tantuni Endeksi</div><div class="tarih">{son_d.day} {AYLAR[son_d.month - 1]} {son_d.year}</div></div>
  <h1>Asgari ücret arttı<br><span>ama daha az tantuni alıyor</span></h1>
  <div class="alt-yazi">1 Ocak 2026 ile 1 Ocak 2027 arası. Et tantuni, Ankara'da aynı işletme, bugün ₺{int(fiyat)}.</div>
  <div class="kutular">
    <div class="kutu"><div class="kutu-ad">Net asgari ücret</div>
      <div class="sayi"><span class="eski">+%{tr(ucret_zam, 0)}</span></div>
      <div class="kutu-alt">₺{binlik(gecen_ucret)} → ₺{binlik(YENI_UCRET)}</div></div>
    <div class="kutu"><div class="kutu-ad">Tantuni fiyatı</div>
      <div class="sayi"><span style="color:#ff6b78">+%{tr(tantuni_zam)}</span></div>
      <div class="kutu-alt">₺{int(gecen_fiyat)} → ₺{int(fiyat)}</div></div>
    <div class="kutu"><div class="kutu-ad">Ücretle alınan tantuni</div>
      <div class="sayi"><span class="eski">{round(gecen)}</span><span class="ok">→</span><span class="yeni">{round(yeni)}</span></div>
      <div class="kutu-alt">geçen yılbaşı → bu yılbaşı</div></div>
  </div>
  <div class="grafik-ad">Asgari ücretle bir ayda kaç tantuni alınabiliyor?</div>
  <div class="grafik">{svg(1080, 610)}</div>
  <div class="lejant"><span><i style="background:#ff8c42"></i>tantuni sayısı</span><span><i style="background:#ff4757"></i>her yılın en yüksek değeri</span><span><i style="background:#ffb347"></i>1 Ocak'a kadar fiyat değişmezse</span></div>
  <div class="not">Her yılın en yüksek değeri 2021'den beri düşüyor: <b>{zincir}</b>.
    Tantuni fiyatı 1 Ocak'a kadar değişmezse 2027'de <b>{round(yeni)}</b> olacak.</div>
  <div class="alt">tantuni.oguzergin.net</div>
</body>
</html>
"""
html = html.replace('₺36,521', '₺36.521')
(KOK / 'tools' / 'zam-495-karti.html').write_text(html, encoding='utf-8', newline='\n')
print(f'son {son:.2f} yeni {yeni:.2f} onceki_zirve {onceki_zirve:.2f} esik {esik:.1f} zirveler {zincir}')
