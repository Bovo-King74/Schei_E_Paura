import json, os, datetime as dt, urllib.request, urllib.parse
T = dt.date.today()
P = json.load(open('portfolio.json'))
try: D = json.load(open('data.json'))
except Exception: D = {}
D.setdefault('history', []); D.setdefault('alerts', [])

def px(s):
    r = urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=5d&interval=1d", headers={"User-Agent": "Mozilla/5.0"})
    c = [x for x in json.load(urllib.request.urlopen(r, timeout=20))["chart"]["result"][0]["indicators"]["quote"][0]["close"] if x]
    return c[-1], (c[-2] if len(c) > 1 else c[-1])

def tg(t):
    D['alerts'].append({'d': str(T), 't': t})
    k, c = os.getenv('TELEGRAM_TOKEN'), os.getenv('TELEGRAM_CHAT_ID')
    if k and c:
        urllib.request.urlopen(f"https://api.telegram.org/bot{k}/sendMessage", data=urllib.parse.urlencode({"chat_id": c, "text": t}).encode(), timeout=20)

pos = {}
for x in P['transactions']:
    a = pos.setdefault(x['symbol'], {'q': 0, 'c': 0})
    a['q'] += x['qty']; a['c'] += x['qty'] * x['price'] + x.get('fee', 0)
out = []
for s, a in pos.items():
    if a['q'] <= 0: continue
    try: p, pv = px(s)
    except Exception: continue
    v = a['q'] * p; day = (p / pv - 1) * 100
    out.append(dict(s=s, qty=a['q'], avg=a['c'] / a['q'], price=p, val=v, cost=a['c'], pnl=v - a['c'], pnl_pct=(v / a['c'] - 1) * 100 if a['c'] else 0, day=day))
    if abs(day) >= P.get('alert_pct', 4):
        tg(f"{'📈' if day > 0 else '📉'} {s}: {day:+.1f}% oggi (prezzo {p:.2f} €)")
watch = []
for s in P.get('watchlist', []):
    try: p, pv = px(s); watch.append(dict(s=s, price=p, day=(p / pv - 1) * 100))
    except Exception: pass

val = sum(o['val'] for o in out); inv = sum(o['cost'] for o in out)
D['history'] = [h for h in D['history'] if h['d'] != str(T)] + [{'d': str(T), 'v': round(val, 2), 'i': round(inv, 2)}]
D.update(updated=dt.datetime.utcnow().isoformat(timespec='minutes') + 'Z', value=val, invested=inv, positions=out, watch=watch, fund=P['fund'])

if T.weekday() == 4:
    lines = [f"📊 Report settimanale\nValore: {val:.2f} € | Investito: {inv:.2f} € | P&L: {val-inv:+.2f} € ({(val/inv-1)*100 if inv else 0:+.1f}%)"]
    lines += [f"• {o['s']}: {o['pnl']:+.2f} € ({o['pnl_pct']:+.1f}%)" for o in out]
    tg("\n".join(lines))
if T.weekday() == 0 and T.day <= 7:
    f = P['fund']; tg(f"🛟 Fondo di emergenza: {f['current']:.0f}/{f['target']:.0f} € ({f['current']/f['target']*100:.0f}%). Hai versato questo mese?")
D['alerts'] = D['alerts'][-30:]
json.dump(D, open('data.json', 'w'), ensure_ascii=False, indent=1)
