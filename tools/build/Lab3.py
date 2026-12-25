from nbgen import Lab

nb = Lab('3')
nb.header(['Розрахувати однофазний випрямляч з ємнісним фільтром за завданням варіанта',
           'Побудувати його модель у PySpice/ngspice і зняти часові діаграми',
           'Порівняти розрахунок із моделюванням, оцінити вплив реальних діодів і трансформатора',
           'Дослідити спектр струму мережі, THD і коефіцієнт потужності, вплив ємності фільтра, зовнішню характеристику',
           'Порівняти звичайний випрямляч із підвищувальним коректором коефіцієнта потужності'])
nb.toc([
    (0, 'Короткі теоретичні відомості', 'theory'),
    (0, 'Завдання та вихідні дані варіанта', 'variants'),
    (0, 'Розрахунок випрямляча', 'calc'),
    (0, 'Моделювання', 'model'),
    (1, '1. Часові діаграми ідеалізованої схеми', 'waves'),
    (1, '2. Порівняння теорії та моделі', 'compare'),
    (1, '3. Реальні діоди й трансформатор', 'real'),
    (1, '4. Спектр струму мережі, THD і коефіцієнт потужності', 'spectrum'),
    (1, '5. Вплив ємності фільтра', 'cap'),
    (1, '6. Зовнішня характеристика', 'load'),
    (1, '7. 🔬 Самостійне дослідження', 'demo'),
    (0, 'Корекція коефіцієнта потужності (для всіх варіантів)', 'pfc'),
    (0, 'Зміст звіту', 'report'),
    (0, 'Контрольні питання', 'control'),
    (0, 'Висновки', 'conclusions'),
    (0, 'Література', 'references'),
])
nb.md(r'''
**Як виконувати роботу.** Прочитайте теорію, установіть номер свого варіанта в комірці `VARIANT = …` і виконайте всі комірки (*Run → Run All Cells*). Схема, розрахунок і моделі перебудуються автоматично. До звіту внесіть власні обчислення за формулами (1)–(7), графіки та відповіді на питання після кожного пункту. Детальна теорія — у Лекціях 10 і 11.
''')
nb.md(r'''
---

## Короткі теоретичні відомості <a class="anchor" id="theory"></a>

Випрямляч живиться від мережі 230 В, 50 Гц через знижувальний трансформатор. Досліджуємо три схеми:

| Схема | Пульсність $m$ | Діодів на шляху струму $N$ | Середній струм діода | Зворотна напруга діода |
|---|---|---|---|---|
| Однопівперіодна | 1 | 1 | $I_н$ | $\approx 2U_m$ |
| Двопівперіодна із середньою точкою | 2 | 1 | $I_н/2$ | $2U_m$ |
| Мостова (схема Греца) | 2 | 2 | $I_н/2$ | $U_m$ |

$U_m = \sqrt2U_2$ — амплітуда напруги вторинної обмотки (для середньої точки — однієї півобмотки).

**Тлумачення допуску.** У завданні вихідну напругу задано як $U_{вих} \pm p$. Тут $p$ — **допустимі пульсації**: миттєва напруга на навантаженні має лишатися в межах від $(1-p)U_{вих}$ до $(1+p)U_{вих}$, тобто розмах пульсацій

$$\Delta U = 2pU_{вих}. \qquad (1)$$

**Розрахунок.** Конденсатор заряджається до $U_{max} = (1+p)U_{вих}$, отже, потрібна амплітуда обмотки

$$U_m = (1 + p)U_{вих} + N U_{VD}. \qquad (2)$$

Діоди відкриваються за кут $\theta_з$ до максимуму синусоїди, коли вона зрівнюється з напругою конденсатора:

$$\theta_з = \arccos\frac{(1-p)U_{вих}}{(1+p)U_{вих}} = \arccos\frac{1-p}{1+p}. \qquad (3)$$

Решту періоду пульсацій $1/(mf)$ навантаження живить конденсатор, звідки ємність

$$C = \frac{I_н}{\Delta U}\left(\frac{1}{mf} - \frac{\theta_з}{2\pi f}\right). \qquad (4)$$

Піковий струм діода на початку заряду

$$I_{пік} \approx I_н + 2\pi fC\,U_m\sin\theta_з. \qquad (5)$$

**Точний розрахунок** (ідеальні діоди, стала часу $k = 2\pi fR_нC$). Кути закриття й відкриття діода:

$$\theta_{викл} = \pi - \mathrm{arctg}\,k, \qquad \sin\theta_{викл}\,e^{-(2\pi/m + \theta_{вкл} - \theta_{викл})/k} = \sin\theta_{вкл}. \qquad (6)$$

**Показники струму мережі:**

$$THD = \frac{\sqrt{\sum_{n\ge2}I_n^2}}{I_1}, \qquad \lambda = \frac{P}{UI} = \frac{\cos\varphi_1}{\sqrt{1 + THD^2}}. \qquad (7)$$
''')
nb.setup(r'''
# ---------- доповнення для лабораторної роботи ----------
from scipy.optimize import brentq
BLUE, RED, GREEN, ORANGE, VIOLET, GRAY = '#2563eb', '#dc2626', '#16a34a', '#f59e0b', '#7c3aed', '#64748b'

def sin_v(c, name, a, b, Um, f=50, ph=0):
    """Синусоїдна ЕРС Um·sin(2πft + ph°) між вузлами a (+) і b."""
    c.raw_spice += f'V{name} {a} {b} SIN(0 {Um} {f} 0 0 {ph})\n'

def compare(rows, w=38):
    """Таблиця «формула / ngspice / похибка»; рядок: (назва, теорія, модель, одиниця)."""
    print(f'{"Величина":<{w}s}{"формула":>11s}{"ngspice":>11s}{"похибка":>10s}')
    for name, th, sp, unit in rows:
        print(f'{name:<{w}s}' + f'{th:11.4g}{sp:11.4g}{(sp - th)/th*100:9.1f}%  {unit}'.replace('.', ','))

def power_factor(t, u, i):
    return avg(t, u*i)/(rms(t, u)*rms(t, i))

# скорочення для креслення схем за координатами
def wire(d, *pts):
    for p, q in zip(pts, pts[1:]): d.add(elm.Line().endpoints(p, q))
def dots(d, *pts):
    for p in pts: d.add(elm.Dot().at(p))
def text(d, x, y, s, **kw):
    d.add(elm.Label().at((x, y)).theta(0).label(s, **kw))
def el(d, E, p, q, label=None, loc='top', **kw):
    e = E().endpoints(p, q)
    return d.add(e.label(label, loc=loc, **kw) if label else e)
''')

TYPES = {'half': 'Однопівперіодний випрямляч', 'ct': 'Двопівперіодний із середньою точкою', 'bridge': 'Мостовий випрямляч (Греца)'}
K = ['half', 'ct', 'bridge']; PAR = [(12, 10, 4), (24, 10, 2), (36, 10, 1.5), (48, 10, 1), (12, 2, 4), (24, 2, 2), (36, 2, 1.5)]
V = {}
for k in range(20):
    V[k + 1] = (K[k % 3],) + PAR[k//3]
fm = lambda x: f'{x:g}'.replace('.', ',')
nb.md('''
---

## Завдання та вихідні дані варіанта <a class="anchor" id="variants"></a>

Розрахувати, змоделювати та дослідити випрямляч за даними таблиці. Мережа — 230 В, 50 Гц, трансформатор знижувальний, фільтр — ємнісний. Знак $\\pm$ біля вихідної напруги означає допустиме відхилення миттєвої напруги (пульсації) від середнього значення.

| Варіант | Тип випрямляча | $U_{вих}$ | $I_{вих}$ |
|---|---|---|---|
''' + '\n'.join(f'| {n} | {TYPES[a]} | {u} В ± {p} % | {fm(i)} А |' for n, (a, u, p, i) in V.items()) + '\n')
nb.code('''
VARIANT = 1        # <-- номер вашого варіанта (1..20)

#      тип,      Uвих, В, ±p, %, Iвих, А
VARIANTS = {
''' + '\n'.join(f"    {n}: ({a!r}, {u}, {p}, {i})," for n, (a, u, p, i) in V.items()) + r'''
}
NAMES = {'half': 'Однопівперіодний випрямляч', 'ct': 'Двопівперіодний випрямляч із середньою точкою', 'bridge': 'Мостовий випрямляч (схема Греца)'}
KIND, U_OUT, P_TOL, I_OUT = VARIANTS[VARIANT]; P_TOL = P_TOL/100
M_P, N_D = {'half': (1, 1), 'ct': (2, 1), 'bridge': (2, 2)}[KIND]      # пульсність; діодів на шляху струму
U_NET, F_NET = 230.0, 50.0; W_NET = 2*np.pi*F_NET
print(f'Варіант {VARIANT}: {NAMES[KIND]}, Uвих = {U_OUT} В ± {P_TOL*100:g} %, Iвих = {I_OUT} А, P = {U_OUT*I_OUT:g} Вт')
''', hidden=False)
nb.code(r'''
def draw_rectifier(kind, C_txt='$C$', R_txt='$R_н$'):
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        n2 = 8 if kind == 'ct' else 5
        tr = d.add(elm.Transformer(t1=5, t2=n2).at((0, 4.5)).theta(0).anchor('p1')); (px, p1), (_, p2), (sx, s1), (_, s2) = tr.p1, tr.p2, tr.s1, tr.s2
        wire(d, (px, p1), (px - 1.8, p1)); wire(d, (px, p2), (px - 1.8, p2)); el(d, elm.SourceSin, (px - 1.8, p2), (px - 1.8, p1), '230 В\n50 Гц'); text(d, (px + sx)/2, max(p1, s1) + 0.35, 'T')
        if kind == 'half':
            y1, y0 = s1 + 0.8, s2 - 0.8; wire(d, (sx, s1), (sx, y1), (sx + 0.8, y1)); el(d, elm.Diode, (sx + 0.8, y1), (sx + 3.8, y1), 'VD1'); wire(d, (sx, s2), (sx, y0)); xo = sx + 4.4; wire(d, (sx + 3.8, y1), (xo, y1)); wire(d, (sx, y0), (xo, y0)); text(d, sx + 0.85, (s1 + s2)/2 - 0.1, '$u_2$')
        elif kind == 'ct':
            ym = (s1 + s2)/2; y1, yl = s1 + 0.8, s2 - 0.8; xj = sx + 3.8
            wire(d, (sx, s1), (sx, y1), (sx + 0.8, y1)); el(d, elm.Diode, (sx + 0.8, y1), (xj, y1), 'VD1'); wire(d, (sx, s2), (sx, yl), (sx + 0.8, yl)); el(d, elm.Diode, (sx + 0.8, yl), (xj, yl), 'VD2', 'bottom'); wire(d, (xj, yl), (xj, y1)); dots(d, (xj, y1), (sx, ym))
            xo = sx + 4.8; y0 = yl - 0.9; wire(d, (xj, y1), (xo, y1)); wire(d, (sx, ym), (xj - 0.9, ym), (xj - 0.9, y0), (xo, y0)); text(d, sx + 0.85, s1 - 0.6, '$u_2$'); text(d, sx + 0.85, s2 + 0.45, '$u_2$'); dots(d, (sx + 0.32, s1 - 0.12), (sx + 0.32, ym - 0.35), (px - 0.32, p1 - 0.12))
        else:
            a, b = sx + 2.8, sx + 4.8; y1, y0 = s1 + 2.2, s2 - 2.2; xo = b + 0.8; wire(d, (sx, s1), (a, s1)); wire(d, (sx, s2), (b, s2)); wire(d, (a, s2 - 0.2), (a, s1)); wire(d, (b, s2), (b, s1)); text(d, sx + 0.85, (s1 + s2)/2 - 0.1, '$u_2$')
            for k, p, q in [(1, (a, s1), (a, y1)), (2, (b, s1), (b, y1)), (3, (a, y0), (a, s2 - 0.2)), (4, (b, y0), (b, s2))]: el(d, elm.Diode, p, q, f'VD{k}', 'top' if k in (1, 3) else 'bottom', fontsize=11)
            wire(d, (a, y1), (xo, y1)); wire(d, (a, y0), (xo, y0)); dots(d, (a, s1), (b, s2), (b, y1), (b, y0))
        x1 = xo + 1.2; x2 = x1 + 3.2; wire(d, (xo, y1), (x2, y1)); wire(d, (xo, y0), (x2, y0)); el(d, elm.Capacitor, (x1, y1), (x1, y0), C_txt, 'bottom'); el(d, elm.Resistor, (x2, y1), (x2, y0), R_txt, 'bottom'); dots(d, (x1, y1), (x1, y0))

if SCHEMDRAW_AVAILABLE: draw_rectifier(KIND)
''')

nb.md(r'''
---

## Розрахунок випрямляча <a class="anchor" id="calc"></a>

Спершу розраховуємо **ідеалізовану** схему ($U_{VD}$ = 0) — її зручно порівняти з моделлю. Ємність округлюємо вгору до ряду E12 (великі значення набирають паралельним з'єднанням).
''')
nb.code(r'''
# Крок 1. Навантаження та допустимі пульсації (1)
R_N = U_OUT/I_OUT
DU_MAX = 2*P_TOL*U_OUT
print(f'Крок 1. Rн = {R_N:.2f} Ом, ΔU ≤ {DU_MAX:.2f} В')

# Крок 2. Амплітуда і діюче значення напруги обмотки (2), ідеальні діоди
UM_ID = (1 + P_TOL)*U_OUT
print(f'Крок 2. Um = {UM_ID:.2f} В, U2 = {UM_ID/np.sqrt(2):.2f} В, коефіцієнт трансформації n = {U_NET*np.sqrt(2)/UM_ID:.1f}')

# Крок 3. Кут заряду (3) і ємність (4)
TH_Z = np.arccos((1 - P_TOL)/(1 + P_TOL))
C_CALC = I_OUT/DU_MAX*(1/(M_P*F_NET) - TH_Z/W_NET)
print(f'Крок 3. θз = {np.degrees(TH_Z):.1f}°, C ≥ {C_CALC*1e6:.0f} мкФ')

# Крок 4. Стандартна ємність
E12 = np.array([1, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10])
dec = 10**np.floor(np.log10(C_CALC)); C_F = float(E12[np.argmax(E12*dec >= C_CALC*(1 - 1e-9))]*dec)
print(f'Крок 4. Обираємо C = {C_F*1e6:.0f} мкФ')

# Крок 5. Вимоги до діодів
I_PK5 = I_OUT + W_NET*C_F*UM_ID*np.sin(TH_Z); U_REV = UM_ID*(1 if KIND == 'bridge' else 2)
print(f'Крок 5. Середній струм діода {I_OUT/M_P:.2f} А, піковий ≈ {I_PK5:.0f} А, зворотна напруга {U_REV:.0f} В')
''', hidden=False)
nb.md(r'''
**Поміркуйте.** Чи доцільна отримана ємність? Для однопівперіодної схеми з пульсаціями ±2 % вона сягає десятків і сотень міліфарад, а розрахунковий піковий струм — до 200 А. На практиці у такому разі допускають більші пульсації та ставлять стабілізатор (Лекції 4, 5) або LC-фільтр.

---

## Моделювання <a class="anchor" id="model"></a>

### 1. Часові діаграми ідеалізованої схеми <a class="anchor" id="waves"></a>

У моделі вторинну обмотку замінено джерелом $u_2$ з опором $r_2$. Струм первинної обмотки обчислюємо зведенням: $i_1 = (i_2 - I_{2.сер})/n$. Постійна складова струму вторинної обмотки в первинну не передається — вона підмагнічує осердя (це стосується лише однопівперіодної схеми).
''')
nb.code(r'''
def simulate(Um, C, R, kind=KIND, real=False, r2=None, nT=6, step=2.5e-5):
    """Усталений режим випрямляча. real=True — мережеві діоди D_LINE та опір обмотки r2 (типово 2 % від Rн)."""
    r = (0.02*R_N if r2 is None else r2) if real else 1e-6; mdl = 'D_LINE' if real else 'D_0'; Rs = f'{r:.6g}'
    r_id = 8e-6/C/(2 if kind == 'bridge' else 1)                  # малий опір ідеалізованого діода: стала часу заряду 8 мкс
    c = Circuit('rectifier'); c.include(lib('power')); c.raw_spice += '.model D_0 D(IS=1e-6 N=0.02 RS=' + f'{r_id:.4g})\n'
    c.V('d1', 'k1', 'p', 0)
    on, off, Ud, dU, ipk = exact(Um*(0.9 if real else 1), C, R, 2 if kind != 'half' else 1); u0 = max(Ud - (0.9 if real else 0), 0.1)
    if kind == 'bridge':
        sin_v(c, 's', 's', 'b', Um); c.V('2', 's', 's1', 0); c.R('2', 's1', 'a', float(Rs)); c.D(1, 'a', 'k1', model=mdl); c.D(2, 'b', 'p', model=mdl); c.D(3, c.gnd, 'a', model=mdl); c.D(4, c.gnd, 'b', model=mdl); c.R('a', 'a', c.gnd, 1e4); c.R('b', 'b', c.gnd, 1e4)
    else:
        sin_v(c, 's', 's', '0', Um); c.V('2', 's', 's1', 0); c.R('2', 's1', 'a', float(Rs)); c.D(1, 'a', 'k1', model=mdl)
        if kind == 'ct': sin_v(c, 't', 't', '0', Um, ph=180); c.V('3', 't', 't1', 0); c.R('3', 't1', 'b', float(Rs)); c.D(2, 'b', 'p', model=mdl)
    c.V('c', 'p', 'pc', 0); c.C(1, 'pc', c.gnd, C, initial_condition=float(u0)); c.R('L', 'p', c.gnd, R)
    an = tran_checked(c, nT/F_NET, step); t = np.array(an.time); w = tail(t, 1/F_NET, 1); g = lambda x: np.array(an[x])[w]; b = lambda x: np.array(an.branches['v' + x])[w]
    i2 = b('2') - (b('3') if kind == 'ct' else 0); n = U_NET*np.sqrt(2)/Um; tt = t[w] - t[w][0]
    ud = np.array(an['p']); w0 = (t >= t[-1] - 2/F_NET) & (t < t[-1] - 1/F_NET)
    return dict(t=tt, u=ud[w], u2=g('s') - (g('b') if kind == 'bridge' else 0), id1=b('d1'), i2=i2, i1=(i2 - avg(tt, i2))/n, ic=b('c'), urev=np.max(g('p') - g('a')), u1=np.sqrt(2)*U_NET*np.sin(W_NET*tt), drift=abs(avg(t[w0], ud[w0]) - avg(tt, ud[w])), I2=np.array(rms(tt, b('2'))))

def exact(Um, C, R, m):
    """Точний усталений режим (6): (θвкл, θвикл, Uсер, ΔU, Iпік)."""
    k = W_NET*R*C; off = np.pi - np.arctan(k); T_ = 2*np.pi/m
    on = brentq(lambda x: np.sin(off)*np.exp(-(T_ + x - off)/k) - np.sin(x), 0, np.pi/2)
    return on, off, Um/T_*(np.cos(on) - np.cos(off) + k*(np.sin(off) - np.sin(on))), Um*(1 - np.sin(on)), Um*(W_NET*C*np.cos(on) + np.sin(on)/R)

q = simulate(UM_ID, C_F, R_N, nT=3, step=4e-6)
fig, ax = plt.subplots(3, 1, figsize=(10, 7.6), sharex=True); ms = q['t']*1e3
ax[0].plot(ms, q['u2'], color=GRAY, ls='--', lw=1.3, label='$u_2$'); ax[0].plot(ms, q['u'], color=BLUE, label='$u_{вих}$'); ax[0].axhspan(U_OUT*(1 - P_TOL), U_OUT*(1 + P_TOL), color=GREEN, alpha=0.15, label=f'±{P_TOL*100:g} %'); ax[0].set_ylabel('u, В'); ax[0].legend(loc='lower left', ncol=3, fontsize=9); ax[0].set_title(f'Варіант {VARIANT}: {NAMES[KIND]}')
ax[1].plot(ms, q['id1'], color=RED, label='$i_{VD1}$'); ax[1].axhline(I_OUT, color=GREEN, ls='--', lw=1.3, label='$I_н$'); ax[1].set_ylabel('i, А'); ax[1].legend(loc='upper right', fontsize=9)
ax[2].plot(ms, q['ic'], color=VIOLET, label='$i_C$'); ax[2].set_ylabel('i, А'); ax[2].set_xlabel('t, мс'); ax[2].legend(loc='upper right', fontsize=9); plt.tight_layout(); plt.show()
''')
nb.md(r'''
Ідеалізований діод має дуже малий послідовний опір (стала часу заряду 8 мкс), без якого струм наростав би стрибком. Через нього піковий струм моделі на 2–5 % менший від розрахованого за (6).

**Завдання.** Позначте на графіку інтервали заряду та розряду конденсатора. Чому площа додатної частини $i_C$ дорівнює площі від'ємної?

### 2. Порівняння теорії та моделі <a class="anchor" id="compare"></a>
''')
nb.code(r'''
on, off, Ud_t, dU_t, Ipk_t = exact(UM_ID, C_F, R_N, M_P); kt = W_NET*R_N*C_F
Urev_t = {'bridge': UM_ID, 'ct': 2*UM_ID, 'half': UM_ID*(1 + np.sin(off)*np.exp(-(1.5*np.pi - off)/kt))}[KIND]
compare([('середня вихідна напруга, (6)', Ud_t, avg(q['t'], q['u']), 'В'), ('розмах пульсацій ΔU, (6)', dU_t, np.ptp(q['u']), 'В'), ('піковий струм діода, (6)', Ipk_t, q['id1'].max(), 'А'),
         ('середній струм діода', Ud_t/R_N/M_P, avg(q['t'], q['id1']), 'А'), ('зворотна напруга діода', Urev_t, q['urev'], 'В')])
lo, hi = q['u'].min(), q['u'].max(); ok = lo >= U_OUT*(1 - P_TOL)*0.995 and hi <= U_OUT*(1 + P_TOL)*1.005
print(f'\nВихідна напруга {lo:.2f}…{hi:.2f} В; дозволено {U_OUT*(1-P_TOL):.2f}…{U_OUT*(1+P_TOL):.2f} В — ' + ('вимогу виконано' if ok else 'вимогу НЕ виконано'))
print(f'Наближений піковий струм за (5): {I_PK5:.1f} А;  струм пульсацій конденсатора {rms(q["t"], q["ic"]):.2f} А;  кут провідності {np.degrees(off - on):.0f}°')
''')
nb.md(r'''
### 3. Реальні діоди й трансформатор <a class="anchor" id="real"></a>

Тепер беремо модель мережевого кремнієвого діода `D_LINE` (спад близько 1 В) і опір вторинної обмотки $r_2 = 0{,}02R_н$. Якщо лишити розрахункову $U_2$, вихідна напруга виявиться заниженою: частина губиться на діодах і на опорі обмотки, через який протікають великі імпульси струму. Комірка підбирає $U_2$, за якої середня вихідна напруга дорівнює заданій.
''')
nb.code(r'''
def settle(Um, C, R, **kw):
    """Реальна схема: збільшуємо кількість періодів, доки середня напруга не перестане змінюватися."""
    for nT in (25, 60, 120):
        z = simulate(Um, C, R, real=True, nT=nT, step=1e-4, **kw)
        if z['drift'] < 2e-4*U_OUT: break
    return z

z0 = settle(UM_ID, C_F, R_N); U0 = avg(z0['t'], z0['u'])
Um_a, U_a = UM_ID, U0; UM_R = UM_ID + (U_OUT - U0)*1.1                     # підбір амплітуди методом січних
for _ in range(5):
    z = settle(UM_R, C_F, R_N); U_b = avg(z['t'], z['u'])
    if abs(U_b - U_OUT) < 1e-3*U_OUT: break
    Um_a, U_a, UM_R = UM_R, U_b, UM_R + (U_OUT - U_b)*(UM_R - Um_a)/(U_b - U_a)
P_R = avg(z['t'], z['u']**2)/R_N; S2 = UM_R/np.sqrt(2)*float(z['I2'])*(2 if KIND == 'ct' else 1); Pin = avg(z['t'], z['u1']*z['i1'])
print(f'{"":34s}{"U2, В":>8s}{"Uсер, В":>9s}{"ΔU, В":>8s}{"Iпік, А":>9s}')
for nm, U_, y in [('ідеальна схема', UM_ID, q), ('реальна, та сама U2', UM_ID, z0), ('реальна, U2 скориговано', UM_R, z)]:
    print(f'{nm:34s}{U_/np.sqrt(2):8.2f}{avg(y["t"], y["u"]):9.2f}{np.ptp(y["u"]):8.2f}{y["id1"].max():9.1f}'.replace('.', ','))
print(f'\nКоефіцієнт трансформації n = {U_NET*np.sqrt(2)/UM_R:.1f};  ККД {P_R/Pin*100:.0f} %;  потужність вторинної обмотки S2 = {S2:.0f} ВА при P = {P_R:.0f} Вт'.replace('.', ','))
''')
nb.md(r'''
**Завдання.** 1. Оцініть спад напруги на діодах і порівняйте його з $NU_{VD}$ у формулі (2). 2. Чому піковий струм реальної схеми менший, ніж ідеальної? 3. Обчисліть коефіцієнт використання трансформатора $P/S_2$ і порівняйте його з одногрупниками, які мають інші схеми.

### 4. Спектр струму мережі, THD і коефіцієнт потужності <a class="anchor" id="spectrum"></a>
''')
nb.code(r'''
A1 = harmonics(z['t'], z['i1'], F_NET, 40); THD1 = thd(A1); LAM = power_factor(z['t'], z['u1'], z['i1']); fi1 = 2*np.trapezoid(z['i1']*np.exp(-1j*W_NET*z['t']), z['t'])*F_NET*1j; cosf = np.cos(np.angle(fi1))
fig, ax = plt.subplots(1, 2, figsize=(14, 4.2)); ax2 = ax[0].twinx(); ax2.grid(False); ax[0].plot(z['t']*1e3, z['i1'], color=RED); ax2.plot(z['t']*1e3, z['u1'], color=GRAY, ls='--', lw=1.2); ax[0].set_ylabel('$i_1$, А', color=RED); ax2.set_ylabel('$u_1$, В', color=GRAY); ax[0].set_xlabel('t, мс'); ax[0].set_title('Напруга і струм мережі'); lim = np.abs(z['i1']).max()*1.15; ax[0].set_ylim(-lim, lim); ax2.set_ylim(-375, 375)
n_ = np.arange(1, 21); ax[1].bar(n_, A1[1:21]/A1[1]*100, color=VIOLET); ax[1].set_xticks(n_); ax[1].set_xlabel('номер гармоніки'); ax[1].set_ylabel('% першої гармоніки'); ax[1].set_title('Спектр'); plt.tight_layout(); plt.show()
compare([('λ = cosφ₁/√(1+THD²)', cosf/np.sqrt(1 + THD1**2), LAM, '')]); print(f'THD = {THD1*100:.0f} %, cosφ₁ = {cosf:.3f}, діючий струм мережі {rms(z["t"], z["i1"]):.3f} А'.replace('.', ','))
''')
nb.md(r'''
Для однопівперіодної схеми в спектрі є **парні** гармоніки: додатна й від'ємна півхвилі струму неоднакові. У двопівперіодних схемах, симетричних відносно півперіоду, лишаються тільки непарні.

### 5. Вплив ємності фільтра <a class="anchor" id="cap"></a>
''')
nb.code(r'''
ks = np.array([0.25, 0.5, 1.0, 2.0]); res = []
for k_ in ks:
    y = settle(UM_R, C_F*k_, R_N); A = harmonics(y['t'], y['i1'], F_NET, 40); res.append((avg(y['t'], y['u']), np.ptp(y['u']), y['id1'].max(), thd(A)*100, power_factor(y['t'], y['u1'], y['i1'])))
res = np.array(res); fig, ax = plt.subplots(1, 3, figsize=(15, 4)); cc = ks*C_F*1e6
ax[0].semilogx(cc, res[:, 1], 'o-', color=BLUE, label='ngspice'); ax[0].semilogx(cc, [exact(UM_R - N_D*0.9, c_/1e6, R_N, M_P)[3] for c_ in cc], 's--', color=ORANGE, label='точна формула, $r_2$ = 0'); ax[0].axhline(DU_MAX, color=GRAY, ls=':', label='допустимо'); ax[0].set_ylabel('ΔU, В'); ax[0].legend(fontsize=9)
ax[1].semilogx(cc, res[:, 2], 'o-', color=RED, label='реальна схема'); ax[1].semilogx(cc, [exact(UM_ID, c_/1e6, R_N, M_P)[4] for c_ in cc], 's--', color=ORANGE, label='ідеальна (6)'); ax[1].legend(fontsize=9); ax[1].set_ylabel('піковий струм діода, А'); ax[2].semilogx(cc, res[:, 4], 'o-', color=GREEN); ax[2].set_ylabel('λ'); ax[2].set_ylim(0, 1)
for a_ in ax: a_.set_xlabel('C, мкФ'); a_.set_xticks(cc, [f'{x:.0f}' for x in cc]); a_.minorticks_off()
plt.tight_layout(); plt.show()
print(f'{"C, мкФ":>9s}{"Uсер, В":>10s}{"ΔU, В":>8s}{"Iпік, А":>9s}{"THD, %":>8s}{"λ":>7s}')
for c_, r in zip(cc, res): print(f'{c_:9.0f}{r[0]:10.2f}{r[1]:8.2f}{r[2]:9.1f}{r[3]:8.0f}{r[4]:7.2f}'.replace('.', ','))
''')
nb.md(r'''
**Завдання.** 1. Поясніть, чому подвоєння ємності майже вдвічі зменшує пульсації. 2. За ідеальних елементів піковий струм стрімко зростає з ємністю (пунктир), а в реальній схемі майже не змінюється. Який елемент обмежує імпульс? 3. Чи доцільно збільшувати ємність понад розрахункову?

### 6. Зовнішня характеристика <a class="anchor" id="load"></a>

Змінюємо опір навантаження за сталої $U_2$. Без навантаження конденсатор заряджається до амплітуди, тому напруга холостого ходу помітно вища за номінальну.
''')
nb.code(r'''
rel = np.array([0.05, 0.25, 0.5, 1.0, 1.5]); Ir, Ur, Ii, Ui = [], [], [], []
for x in rel:
    R_ = R_N/x; y = settle(UM_R, C_F, R_); U_ = avg(y['t'], y['u']); Ur.append(U_); Ir.append(U_/R_); e_ = exact(UM_R, C_F, R_, M_P)[2]; Ui.append(e_); Ii.append(e_/R_)
fig, ax = plt.subplots(figsize=(8.5, 4.4)); ax.plot(Ii, Ui, 's--', color=ORANGE, label='ідеальні діоди, $r_2$ = 0 (розрахунок)'); ax.plot(Ir, Ur, 'o-', color=BLUE, label='реальна схема (ngspice)'); ax.axhspan(U_OUT*(1 - P_TOL), U_OUT*(1 + P_TOL), color=GREEN, alpha=0.15, label=f'$U_{{вих}}$ ± {P_TOL*100:g} %'); ax.axvline(I_OUT, color=GRAY, ls=':'); ax.set_xlabel('$I_н$, А'); ax.set_ylabel('$U_{вих}$ (середнє), В'); ax.legend(fontsize=9); ax.set_title('Зовнішня характеристика'); plt.tight_layout(); plt.show()
Rout = -(Ur[4] - Ur[2])/(Ir[4] - Ir[2]); print(f'Напруга при 5 % навантаження {Ur[0]:.2f} В, при номінальному {Ur[3]:.2f} В; еквівалентний вихідний опір поблизу номіналу {Rout:.2f} Ом (опір обмотки r2 = {0.02*R_N:.2f} Ом)'.replace('.', ','))
''')
nb.md(r'''
**Завдання.** Чому еквівалентний вихідний опір випрямляча у кілька разів більший за опір обмотки $r_2$? (Підказка: струм проходить через обмотку лише протягом малої частини періоду.)

### 7. 🔬 Самостійне дослідження <a class="anchor" id="demo"></a>

Змінюйте ємність, навантаження й опір обмотки. Знайдіть найменшу ємність, за якої реальна схема вашого варіанта ще вкладається в допуск.
''')
nb.code(r'''
def explore(kC=1.0, kI=1.0, r2_pct=2.0):
    y = simulate(UM_R, C_F*kC, R_N/kI, real=True, r2=r2_pct/100*R_N, nT=40, step=1e-4); A = harmonics(y['t'], y['i1'], F_NET, 40)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4)); ax[0].plot(y['t']*1e3, y['u'], color=BLUE); ax[0].axhspan(U_OUT*(1 - P_TOL), U_OUT*(1 + P_TOL), color=GREEN, alpha=0.15); ax[0].set_ylabel('$u_{вих}$, В'); ax[1].plot(y['t']*1e3, y['i1'], color=RED); ax[1].set_ylabel('$i_1$, А'); [a_.set_xlabel('t, мс') for a_ in ax]; plt.tight_layout(); plt.show()
    print(f'C = {C_F*kC*1e6:.0f} мкФ: Uсер = {avg(y["t"], y["u"]):.2f} В, напруга {y["u"].min():.2f}…{y["u"].max():.2f} В, Iпік = {y["id1"].max():.1f} А, THD = {thd(A)*100:.0f} %, λ = {power_factor(y["t"], y["u1"], y["i1"]):.2f}')

interact(explore, kC=widgets.SelectionSlider(options=[0.3, 0.5, 0.7, 1.0, 1.5, 2.0], value=1.0, description='C/C₀', continuous_update=False), kI=widgets.SelectionSlider(options=[0.25, 0.5, 1.0, 1.5], value=1.0, description='Iн/Iном', continuous_update=False),
         r2_pct=widgets.SelectionSlider(options=[0.5, 1.0, 2.0, 5.0], value=2.0, description='r₂, % Rн', continuous_update=False));
''')

nb.md(r'''
---

## Корекція коефіцієнта потужності (для всіх варіантів) <a class="anchor" id="pfc"></a>

Цей розділ спільний. Порівнюємо два вхідні каскади **однакової потужності** $P$ = 300 Вт, під'єднані безпосередньо до мережі 230 В:

- **А** — діодний міст із конденсатором 330 мкФ (опір мережі 0,5 Ом);
- **Б** — підвищувальний коректор (ККП): міст, дросель $L$ = 2 мГн, вихід 400 В, 220 мкФ.

Коректор керує коефіцієнтом заповнення $d(t) = 1 - |u|/U_{вих}$ так, щоб струм дроселя повторював форму $|u|$ (Лекція 11). Використано усереднену модель: ключ і діод замінено керованими джерелами, тому пульсацій частоти комутації на графіках немає. Очікувані значення:

$$I_m = \frac{\sqrt2P}{U} = 1{,}84\ \text{А}, \qquad \Delta U_{вих} = \frac{P}{\omega CU_{вих}} = 10{,}9\ \text{В}, \qquad \frac{I_3}{I_1} \approx \frac{f_{к.u}}{4f}. \qquad (8)$$
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        a, b = 2.6, 4.6; el(d, elm.SourceSin, (0, 2), (0, 4), '$u$'); wire(d, (0, 4), (a, 4)); wire(d, (0, 2), (b, 2)); wire(d, (a, 1.8), (a, 4)); wire(d, (b, 2), (b, 4))
        for k, p, q_ in [(1, (a, 4), (a, 6)), (2, (b, 4), (b, 6)), (3, (a, 0), (a, 1.8)), (4, (b, 0), (b, 2))]: el(d, elm.Diode, p, q_, f'VD{k}', 'top' if k in (1, 3) else 'bottom', fontsize=11)
        wire(d, (a, 6), (b, 6)); xs = 8.8; el(d, elm.Inductor, (b, 6), (xs, 6), '$L$'); el(d, elm.Diode, (xs, 6), (xs + 3, 6), 'VD5'); m_ = d.add(MosfetD().at((xs - 1.5, 3)).theta(0)); wire(d, tuple(m_.drain), (xs, 6)); wire(d, tuple(m_.source), (xs, 0)); text(d, xs - 1.55, 3.3, 'VT', fontsize=11)
        wire(d, (a, 0), (14.2, 0)); wire(d, (xs + 3, 6), (14.2, 6)); el(d, elm.Capacitor, (xs + 3, 6), (xs + 3, 0), '$C$', 'bottom'); el(d, elm.Resistor, (14.2, 6), (14.2, 0), '$R_н$', 'bottom'); dots(d, (a, 4), (b, 2), (b, 6), (b, 0), (xs, 6), (xs, 0), (xs + 3, 6), (xs + 3, 0))
''')
nb.code(r'''
def bridge_mains(P=300.0, C=330e-6, rs=0.5):
    Um = np.sqrt(2)*U_NET; R = (0.965*Um)**2/P; c = Circuit('A'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 's1', 0); c.R('s', 's1', 'a', rs)
    for k, (x, y) in enumerate([('a', 'p'), ('b', 'p'), ('0', 'a'), ('0', 'b')], 1): c.D(k, x, y, model='D_IDEAL')
    c.R('b', 'b', '0', 1e6); c.C(1, 'p', '0', C, initial_condition=0.93*Um); c.R('L', 'p', '0', R); an = tran_checked(c, 0.3, 4e-5); t = np.array(an.time); w = tail(t, 0.02, 1); g = lambda n: np.array(an[n])[w]
    return t[w] - t[w][0], g('s') - g('b'), np.array(an.branches['vi'])[w], g('p')

def boost_pfc(fcv=10.0, P=300.0, C=220e-6, Uo=400.0, L=2e-3, U=U_NET, nT=16):
    """Усереднена модель ККП: контур струму 4 кГц, контур напруги fcv."""
    Um = np.sqrt(2)*U; g0 = P/U**2; wci = 2*np.pi*4e3; Kpi = wci*L/Uo; Kii = Kpi*wci/5; wcv = 2*np.pi*fcv; Kpv = wcv*C*Uo/U**2; Kiv = Kpv*wcv/8
    c = Circuit('B'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 'a', 0)
    for k, (x, y) in enumerate([('a', 'r'), ('b', 'r'), ('0', 'a'), ('0', 'b')], 1): c.D(k, x, y, model='D_IDEAL')
    c.R('b', 'b', '0', 1e6); c.R('r', 'r', '0', 5e4); c.V('l', 'r', 'r1', 0); c.L(1, 'r1', 'x', L, initial_condition=0); c.C(1, 'o', '0', C, initial_condition=Uo)
    c.raw_spice += (f'Bload o 0 I={P/Uo}\nBx x 0 V=(1-v(d))*v(o)\nBo 0 o I=(1-v(d))*i(vl)\nBev ev 0 V={Uo}-v(o)\nBiv 0 qv I={Kiv}*v(ev)\nCqv qv 0 1 IC={g0}\nRqv qv 0 1e7\nBgg gg 0 V=max(0,v(qv)+{Kpv}*v(ev))\n'
                    f'Berr err 0 V=v(gg)*abs(v(s,b))-i(vl)\nBq 0 q I={Kii}*v(err)\nCq q 0 1 IC=0\nRq q 0 1e6\nBd d 0 V=min(0.98,max(0,1-abs(v(s,b))/v(o)+{Kpi}*v(err)+v(q)))\n')
    an = tran_checked(c, nT*0.02, 2e-5); t = np.array(an.time); w = tail(t, 0.02, 1); g = lambda n: np.array(an[n])[w]; return t[w] - t[w][0], g('s') - g('b'), np.array(an.branches['vi'])[w], g('o')

rA, rB = bridge_mains(), boost_pfc(); fig, ax = plt.subplots(1, 3, figsize=(16, 4.2)); nn = np.arange(1, 20, 2); SUM = []
for k, (r, col, lab) in enumerate([(rA, RED, 'А: міст + C'), (rB, GREEN, 'Б: ККП')]):
    A = harmonics(r[0], r[2], 50, 40); ax[0].plot(r[0]*1e3, r[2], color=col, label=lab); ax[1].bar(nn + (k - 0.5)*0.8, A[nn]/A[1]*100, 0.8, color=col, label=lab); ax[2].plot(r[0]*1e3, r[3], color=col, label=lab); SUM.append((lab, avg(r[0], r[1]*r[2]), rms(r[0], r[2]), np.abs(r[2]).max(), thd(A)*100, power_factor(r[0], r[1], r[2]), A))
ax[0].plot(rA[0]*1e3, rA[1]/100, color=GRAY, ls='--', lw=1.2, label='u/100, В'); ax[0].set_ylabel('i, А'); ax[0].set_xlabel('t, мс'); ax[0].legend(loc='lower left', fontsize=9); ax[0].set_title('Струм мережі'); ax[1].set_xticks(nn); ax[1].set_xlabel('номер гармоніки'); ax[1].set_ylabel('% першої'); ax[1].legend(fontsize=9); ax[2].set_ylabel('$u_{вих}$, В'); ax[2].set_xlabel('t, мс'); ax[2].legend(loc='center right', fontsize=9); plt.tight_layout(); plt.show()
print(f'{"":14s}{"P, Вт":>8s}{"I, А":>8s}{"Iпік, А":>9s}{"THD, %":>9s}{"λ":>8s}')
for r in SUM: print(f'{r[0]:14s}{r[1]:8.0f}{r[2]:8.2f}{r[3]:9.2f}{r[4]:9.1f}{r[5]:8.3f}'.replace('.', ','))
print(); AB = SUM[1][6]; compare([('ККП: амплітуда струму √2·P/U', np.sqrt(2)*300/230, AB[1], 'А'), ('ККП: пульсації ΔUвих', 300/(W_NET*220e-6*400), np.ptp(rB[3]), 'В'), ('ККП: третя гармоніка, fк.u = 10 Гц', 5.0, AB[3]/AB[1]*100, '%')])
''')
nb.code(r'''
# Вплив смуги контуру напруги ККП на струм мережі
def explore_pfc(fcv=10, P=300):
    r = boost_pfc(float(fcv), float(P)); A = harmonics(r[0], r[2], 50, 40); fig, ax = plt.subplots(1, 2, figsize=(13, 3.9)); ax[0].plot(r[0]*1e3, r[2], color=RED); ax[0].plot(r[0]*1e3, A[1]*np.sin(W_NET*r[0]), color=GRAY, ls='--', lw=1.2); ax[0].set_ylabel('i мережі, А'); ax[1].plot(r[0]*1e3, r[3], color=BLUE); ax[1].set_ylabel('$u_{вих}$, В'); [a_.set_xlabel('t, мс') for a_ in ax]; plt.tight_layout(); plt.show()
    print(f'I₃/I₁ = {A[3]/A[1]*100:.1f} % (за (8): {fcv/2:.1f} %), THD = {thd(A)*100:.1f} %, λ = {power_factor(r[0], r[1], r[2]):.3f}, ΔUвих = {np.ptp(r[3]):.1f} В')

interact(explore_pfc, fcv=widgets.SelectionSlider(options=[5, 10, 20, 40], value=20, description='fк.u, Гц', continuous_update=False), P=widgets.SelectionSlider(options=[100, 200, 300, 500], value=300, description='P, Вт', continuous_update=False));
''')
nb.md(r'''
**Завдання.** 1. У скільки разів ККП зменшує діючий струм мережі за тієї самої потужності? 2. Чому вихідна напруга ККП пульсує з частотою 100 Гц? 3. Як зміниться третя гармоніка, якщо розширити смугу контуру напруги з 10 до 40 Гц? Перевірте повзунком.

---

## Зміст звіту <a class="anchor" id="report"></a>

1. Титульний аркуш, мета роботи, номер варіанта та вихідні дані.
2. Схема електрична принципова свого випрямляча.
3. Розрахунок за формулами (1)–(5) з проміжними значеннями; вибір діодів (струм, зворотна напруга) і конденсатора (ємність, напруга, струм пульсацій) із запасом.
4. Часові діаграми $u_2$, $u_{вих}$, струмів діода й конденсатора з позначеними інтервалами заряду й розряду.
5. Таблиця «розрахунок — моделювання — похибка» та пояснення розбіжностей; параметри реальної схеми після корекції $U_2$.
6. Спектр струму мережі, THD, $\cos\varphi_1$, $\lambda$.
7. Залежності $\Delta U(C)$, $I_{пік}(C)$, $\lambda(C)$ та зовнішня характеристика.
8. Порівняння випрямляча та ККП потужністю 300 Вт.
9. Висновки.
''')
nb.md(r'''
---

## Контрольні питання <a class="anchor" id="control"></a>

1. Чому однопівперіодна схема потребує приблизно вдвічі більшої ємності, ніж двопівперіодна, за однакових пульсацій?
2. Порівняйте зворотну напругу діодів у трьох досліджених схемах. Яку схему ви оберете для 12 В, 4 А і чому?
3. Чому середній струм діода не залежить від ємності фільтра, а піковий — залежить?
4. Як змінюється напруга випрямляча з ємнісним фільтром від холостого ходу до номінального навантаження? Чим визначається її нахил?
5. Звідки беруться парні гармоніки струму в однопівперіодній схемі та чим вони шкідливі для трансформатора?
6. Чому $\cos\varphi_1$ випрямляча з ємнісним фільтром близький до одиниці, а коефіцієнт потужності — лише 0,5–0,75?
7. Чому в ККП застосовують саме підвищувальний перетворювач?
8. Навіщо контур напруги ККП роблять повільним? Які наслідки цього для стрибка навантаження?
9. Які втрати матиме міст на 12 В, 4 А зі спадом 1 В на діоді? Як їх зменшити?
''')
nb.conclusions()
nb.md(r'''
---

## Література <a class="anchor" id="references"></a>

1. Лекція 10 «Некеровані випрямлячі та згладжувальні фільтри» і Лекція 11 «Керовані та активні випрямлячі» цього курсу.
2. Erickson R. W., Maksimović D. Fundamentals of Power Electronics. — 3rd ed. — Springer, 2020.
3. Mohan N., Undeland T. M., Robbins W. P. Power Electronics: Converters, Applications, and Design. — 3rd ed. — Wiley, 2003.
''')
nb.footer()
nb.save()
