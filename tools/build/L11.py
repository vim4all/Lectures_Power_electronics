from nbgen import NB

nb = NB('11')
nb.header(['Тиристорні випрямлячі: фазове керування, коефіцієнт потужності', 'Синхронне випрямлення',
           'Норми на гармоніки струму та пасивна корекція', 'Підвищувальний ККП: режими неперервного та граничного струму, керування, вибір елементів',
           'Напівмостовий, мостовий і безмостовий активні випрямлячі', 'Трифазний активний випрямляч, керування в осях dq',
           'Синхронізація з мережею: фазове автопідстроювання частоти (ФАПЧ)'])
nb.toc([
    (0, 'Керовані випрямлячі на тиристорах', 'thyristor'),
    (1, '🔬 Мостовий тиристорний випрямляч', 'demo-scr'),
    (0, 'Синхронне випрямлення', 'sync'),
    (0, 'Норми на гармоніки. Пасивна корекція', 'limits'),
    (1, '⚙️ PySpice: гармоніки випрямляча 200 Вт і мережевий дросель', 'spice-passive'),
    (0, 'Підвищувальний коректор коефіцієнта потужності', 'boost-pfc'),
    (1, 'Струм дроселя і вибір індуктивності', 'pfc-inductor'),
    (1, '⚙️ PySpice: комутаційна модель ККП', 'spice-pfc-sw'),
    (1, 'Двоконтурне керування за середнім струмом', 'pfc-control'),
    (1, 'Пульсації подвоєної частоти й вихідний конденсатор', 'pfc-cap'),
    (1, '🔬 Контур напруги і спотворення струму', 'demo-pfc'),
    (1, 'Граничний режим струму', 'bcm'),
    (0, 'Активні випрямлячі', 'active'),
    (1, 'Напівмостовий активний випрямляч', 'half-bridge'),
    (1, 'Мостовий активний випрямляч', 'full-bridge'),
    (1, '⚙️ PySpice: порівняння напівмоста і моста', 'spice-active'),
    (1, 'Безмостовий ККП (totem-pole)', 'totem'),
    (0, 'Трифазний активний випрямляч', 'three-phase-active'),
    (0, 'Синхронізація з мережею: ФАПЧ', 'pll'),
    (1, '🔬 ФАПЧ в осях dq', 'demo-pll'),
    (0, 'Приклад проєктування ККП 500 Вт', 'design'),
    (0, '📌 Підсумок лекції', 'summary'),
    (0, '📚 Рекомендована література', 'references'),
])
nb.setup(r'''
# ---------- доповнення для цієї лекції ----------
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
def fet(d, x, ybot, ytop, label=None, cls=None):
    """n-МДН ключ з діодом у вертикальній гілці x між ybot і ytop (стік угорі)."""
    ym = (ybot + ytop)/2; q = d.add((cls or MosfetD)().at((x - 1.5, ym)).theta(0))
    top, bot = (q.drain, q.source) if cls is None else (q.collector, q.emitter)
    wire(d, top, (x, ytop)); wire(d, bot, (x, ybot))
    if label: text(d, x - 1.55, ym + 0.3, label, fontsize=11)
    return q
def block(d, x, y, w, h, s, **kw):
    d.add(elm.Rect(corner1=(0, 0), corner2=(w, h)).at((x, y)).theta(0)); text(d, x + w/2, y + h/2 - 0.13 - 0.18*s.count('\n'), s, **kw)
def arrow(d, p, q, label=None, **kw):
    a = elm.Arrow().endpoints(p, q); d.add(a.label(label, **kw) if label else a)

def diode_bridge(c, a='a', b='b', p='p', n='0', model='D_IDEAL'):
    for i, (x, y) in enumerate([(a, p), (b, p), (n, a), (n, b)], 1): c.D(i, x, y, model=model)

def draw_bridge(d, x=0, E=None, pre='VD', y=0):
    """Діодний міст двома стійками; повертає x правої стійки (полюси — на висотах y+6 і y)."""
    E = E or elm.Diode; a, b = x + 2.6, x + 4.6
    el(d, elm.SourceSin, (x, y + 2), (x, y + 4), '$u$'); wire(d, (x, y + 4), (a, y + 4)); wire(d, (x, y + 2), (b, y + 2)); wire(d, (a, y + 1.8), (a, y + 4)); wire(d, (b, y + 2), (b, y + 4))
    for k, p, q in [(1, (a, y + 4), (a, y + 6)), (2, (b, y + 4), (b, y + 6)), (3, (a, y), (a, y + 1.8)), (4, (b, y), (b, y + 2))]:
        el(d, E, p, q, f'{pre}{k}', 'top' if k in (1, 3) else 'bottom', fontsize=11)
    wire(d, (a, y + 6), (b, y + 6)); wire(d, (a, y), (b, y)); dots(d, (a, y + 4), (b, y + 2), (b, y + 6), (b, y))
    return b
''')

# ------------------------------------------------------------------ 1
nb.md(r'''
---

# Керовані випрямлячі на тиристорах <a class="anchor" id="thyristor"></a>

''' + nb.goals([
    'Розраховувати вихідну напругу і коефіцієнт потужності тиристорного випрямляча',
    'Порівнювати втрати діодного та синхронного випрямляча',
    'Пояснювати принцип дії підвищувального ККП, обирати його дросель і конденсатор',
    'Описувати роботу напівмостового, мостового та трифазного активних випрямлячів',
    'Налаштовувати контури струму й напруги та ФАПЧ за заданою смугою']) + '\n' + nb.concepts([
    ('Кут керування $\\alpha$', 'Затримка відкривання тиристора відносно точки природної комутації'),
    ('Синхронний випрямляч', 'Випрямляч, у якому замість діодів працюють транзистори, відкриті в потрібні інтервали'),
    ('ККП (power factor corrector, PFC)', 'Коректор коефіцієнта потужності: перетворювач, що формує синусоїдний струм мережі'),
    ('Активний випрямляч', 'Транзисторний міст із вхідним дроселем: синусоїдний струм, можливий двонапрямлений потік енергії'),
    ('ФАПЧ (PLL)', 'Фазове автопідстроювання частоти: система, що стежить за фазою напруги мережі')]))
nb.md(r'''
Діодний випрямляч (Лекція 10) дає напругу, жорстко пов'язану з мережею. Якщо замість діодів поставити **тиристори**, відкривання можна затримати на кут $\alpha$. Закривається тиристор сам, коли його струм спадає до нуля.

**Повністю керований однофазний міст, неперервний струм.** Кожна пара тиристорів проводить рівно пів періоду, але зі зсувом $\alpha$:

$$U_d = \frac1\pi\int_\alpha^{\pi+\alpha}U_m\sin\theta\,d\theta = \frac{2U_m}{\pi}\cos\alpha = 0{,}9\,U\cos\alpha. \qquad (1)$$

За $\alpha > 90^\circ$ середня напруга від'ємна. Якщо в колі постійного струму є джерело (якір двигуна, що гальмує), енергія повертається в мережу — це **режим інвертора, веденого мережею**. Струм при цьому не змінює напрямку.

**Трифазний керований міст:** $U_d = 1{,}35\,U_л\cos\alpha$. **Напівкерований міст** (два тиристори, два діоди) не допускає від'ємної напруги: $U_d = 0{,}45\,U(1 + \cos\alpha)$.

**Ціна регулювання.** Струм мережі залишається прямокутним, але зсувається на той самий кут: $\varphi_1 = \alpha$. Тому

$$\lambda = \frac{2\sqrt2}{\pi}\cos\alpha = 0{,}9\cos\alpha. \qquad (2)$$

Глибоке регулювання супроводжується великою реактивною потужністю. Попри це тиристорні випрямлячі незамінні за потужностей від сотень кіловат: електролізери, потужне зварювання, лінії передачі постійного струму.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        b = draw_bridge(d, 0, elm.SCR, 'VS')
        wire(d, (b, 6), (7.6, 6)); el(d, elm.Inductor, (7.6, 6), (7.6, 3), '$L_н$', 'bottom'); el(d, elm.Resistor, (7.6, 3), (7.6, 0), '$R_н$', 'bottom'); wire(d, (7.6, 0), (b, 0))
        arrow(d, (5.2, 6.35), (6.6, 6.35)); text(d, 5.9, 6.6, '$i_d$'); text(d, 4, -0.9, 'повністю керований міст (VS1, VS4 — пара; VS2, VS3 — пара)')
''')
nb.md(r'''
### 🔬 Мостовий тиристорний випрямляч <a class="anchor" id="demo-scr"></a>

Тиристор у моделі — ключ, відкритий протягом 180° від моменту подачі імпульсу, з послідовним діодом. $U$ = 230 В, $R_н$ = 10 Ом, $L_н$ = 200 мГн. Поки струм неперервний, результат збігається з (1) і (2).
''')
nb.code(r'''
def scr_bridge(alpha=45, U=230, R=10.0, L=0.2):
    c = Circuit('scr'); c.include(lib('power')); sin_v(c, 's', 's', 'b', np.sqrt(2)*U); c.V('i', 's', 'a', 0); T = 0.02
    for k, (x, y, ph) in enumerate([('a', 'p', 0), ('b', 'p', 0.5), ('0', 'a', 0.5), ('0', 'b', 0)], 1):
        dl = (alpha/360 + ph)*T
        c.PulseVoltageSource(f'g{k}', f'g{k}', c.gnd, initial_value=0, pulsed_value=1, delay_time=dl, rise_time=1e-6, fall_time=1e-6, pulse_width=T/2 + 2e-6, period=T)      # невелике перекриття: струм дроселя не розривається
        c.S(k, x, f'm{k}', f'g{k}', c.gnd, model='SW_10M'); c.D(k, f'm{k}', y, model='D_IDEAL')
    I0 = max(0.9*U*np.cos(np.radians(alpha))/R, 0)
    c.R('b', 'b', '0', 1e5); c.R('sn', 'p', '0', 3e3); c.L(1, 'p', 'm', L, initial_condition=I0); c.V('d', 'm', 'r', 0); c.R('L', 'r', '0', R)
    an = tran_checked(c, 0.16, 5e-5); t = np.array(an.time); w = tail(t, T, 1); g = lambda n: np.array(an[n])[w]
    return t[w] - t[w][0], g('s') - g('b'), g('p'), np.array(an.branches['vi'])[w], np.array(an.branches['vd'])[w]

def demo_scr(alpha=45):
    t, us, ud, i, idc = scr_bridge(alpha); ms = t*1e3
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.2))
    ax[0].plot(ms, us, color=GRAY, ls='--', lw=1.2, label='$u$'); ax[0].plot(ms, ud, color=BLUE, label='$u_d$'); ax[0].axhline(avg(t, ud), color=GREEN, ls=':', label='$U_d$'); ax[0].set_ylabel('u, В'); ax[0].legend(loc='lower left', ncol=3, fontsize=9)
    ax[1].plot(ms, i, color=RED, label='$i$ мережі'); ax[1].plot(ms, harmonics(t, i, 50, 2)[1]*np.sin(100*np.pi*t - np.radians(alpha)), color=ORANGE, ls='--', label='перша гармоніка'); ax[1].plot(ms, idc, color=GRAY, lw=1.3, label='$i_d$')
    ax[1].set_ylabel('i, А'); ax[1].legend(loc='lower left', ncol=3, fontsize=9); [a_.set_xlabel('t, мс') for a_ in ax]; plt.tight_layout(); plt.show()
    if idc.min() > 0.05: compare([('U_d = 0,9U·cosα', 0.9003*230*np.cos(np.radians(alpha)), avg(t, ud), 'В'), ('λ = 0,9cosα', 0.9003*np.cos(np.radians(alpha)), power_factor(t, us, i), '')])
    else: print(f'Струм переривчастий, формула (1) не діє: U_d = {avg(t, ud):.1f} В (за формулою {0.9*230*np.cos(np.radians(alpha)):.1f} В)')

interact(demo_scr, alpha=widgets.IntSlider(min=0, max=85, step=5, value=45, description='α, град', continuous_update=False));
''')

# ------------------------------------------------------------------ 2
nb.md(r'''
---

# Синхронне випрямлення <a class="anchor" id="sync"></a>

На виході 5 В, 20 А діод Шотткі зі спадом 0,5 В розсіює 10 Вт — десяту частину корисної потужності. Спад на діоді майже не залежить від його розміру, а спад на каналі МДН-транзистора — це просто $I R_{DS(on)}$, і його можна зменшити, взявши більший кристал або кілька транзисторів паралельно.

У **синхронному випрямлячі** транзистор увімкнено «навпаки»: струм тече від витоку до стоку, у тому ж напрямку, що й через внутрішній діод. Коли канал відкрито, струм обходить діод.

$$P_{VD} \approx U_0I_{сер} + r_дI_{діюч}^2, \qquad P_{VT} = R_{DS(on)}I_{діюч}^2 + Q_gU_{др}f_к + U_{VD}I\,2t_{мч}f_к. \qquad (3)$$

Останній доданок з'являється через **мертвий час** $t_{мч}$, коли обидва транзистори закриті й струм тече через внутрішній діод. Транзистор вигідніший від діода, поки $IR_{DS(on)} < U_{VD}$, тобто до граничного струму $I_{гр} = U_{VD}/R_{DS(on)}$.

**Керування** має бути точним: канал, відкритий після спаду струму до нуля, пропустить струм **назад**, розрядить вихідний конденсатор і створить викид напруги. Тому контролер або бере сигнали від первинної сторони, або вимірює напругу стік–витік і закриває ключ біля нуля струму.
''')
nb.code(r'''
# Пряма напруга у відкритому стані: діод Шотткі, внутрішній діод транзистора і відкритий канал (моделі power.lib)
def on_state(kind, I=np.linspace(0.2, 30, 60)):
    c = Circuit('on'); c.include(lib('power')); c.I('x', c.gnd, 'x', 1)
    if kind == 'sch': c.D(1, 'x', c.gnd, model='D_SCHOTTKY')
    else:
        c.V('g', 'g', 'x', 12 if kind == 'ch' else 0); c.raw_spice += 'M1 0 g x NMOS_100V\n'       # витік — вузол x, стік — земля
    an = c.simulator(temperature=27, nominal_temperature=27).dc(Ix=slice(I[0], I[-1], I[1] - I[0])); u = np.array(an['x'])
    return np.linspace(I[0], I[-1], len(u)), u

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        el(d, elm.Diode, (0, 3), (3.2, 3), 'VD'); d.add(elm.Dot(open=True).at((0, 3))); d.add(elm.Dot(open=True).at((3.2, 3))); arrow(d, (0.3, 2.4), (2.9, 2.4)); text(d, 1.6, 1.9, '$I$'); text(d, 1.6, 0.7, '(а) діод')
        q = d.add(MosfetD().at((7.5, 1.2)).theta(90)); (xd, yd), (xs, ys) = q.drain, q.source
        d.add(elm.Line().endpoints((xs, ys), (xs + 1.2, ys))); d.add(elm.Line().endpoints((xd, yd), (xd - 1.2, yd)))
        text(d, xs + 1.3, ys + 0.25, 'витік'); text(d, xd - 1.3, yd + 0.25, 'стік'); text(d, 7.5, 0.7, 'затвор'); arrow(d, (xs + 0.9, ys - 0.45), (xs - 0.1, ys - 0.45)); text(d, xs + 1.1, ys - 0.95, '$I$'); text(d, 7.5, -0.2, '(б) синхронний ключ: струм від витоку до стоку')
''')
nb.code(r'''
curves = {k: on_state(k) for k in ('sch', 'bd', 'ch')}
Rds = np.polyfit(*curves['ch'], 1)[0]
fig, ax = plt.subplots(1, 2, figsize=(13, 4.2))
for k, col, lab in [('bd', GRAY, 'внутрішній діод (канал закрито)'), ('sch', ORANGE, 'діод Шотткі'), ('ch', GREEN, 'канал відкрито, $U_{ЗВ}$ = 12 В')]:
    I, u = curves[k]; ax[0].plot(I, u, color=col, label=lab); ax[1].plot(I, I*u, color=col, label=lab)
ax[0].set_ylabel('спад напруги, В'); ax[1].set_ylabel('миттєві втрати, Вт'); [a_.set_xlabel('I, А') for a_ in ax]; ax[0].legend(fontsize=9, loc='upper left'); ax[0].set_ylim(0, 1.8); ax[1].legend(fontsize=9)
plt.tight_layout(); plt.show()
i20 = lambda k: np.interp(20, *curves[k])
Igr = curves['sch'][0][np.argmax(curves['sch'][1] < curves['ch'][1])]
print(f'R_DS(on) узагальненої моделі ≈ {Rds*1e3:.1f} мОм;  при 20 А: діод Шотткі {i20("sch"):.2f} В → {20*i20("sch"):.1f} Вт, канал {i20("ch"):.2f} В → {20*i20("ch"):.1f} Вт')
print('Канал вигідніший у всьому показаному діапазоні' if Igr == curves['sch'][0][0] else f'Граничний струм ≈ {Igr:.0f} А')
''')
nb.md(r'''
**Приклад 1.** Вихід 5 В, 20 А, частота 200 кГц. Порівняти діод Шотткі ($U_{VD}$ = 0,5 В) з транзистором $R_{DS(on)}$ = 3 мОм, $Q_g$ = 60 нКл, $U_{др}$ = 10 В, мертвий час 40 нс двічі за період, спад внутрішнього діода 0,8 В. Вважати, що в кожен момент струм 20 А проводить один ключ.

- **Крок 1.** Діод: $P = 0{,}5\cdot20 = 10$ Вт.
- **Крок 2.** Канал: $20^2\cdot0{,}003 = 1{,}2$ Вт.
- **Крок 3.** Затвори двох ключів: $2\cdot60\cdot10^{-9}\cdot10\cdot2\cdot10^5 = 0{,}24$ Вт.
- **Крок 4.** Мертвий час: $0{,}8\cdot20\cdot2\cdot40\cdot10^{-9}\cdot2\cdot10^5 = 0{,}26$ Вт.
- **Крок 5.** Разом 1,70 Вт замість 10 Вт: ККД ланки випрямлення $100/101{,}7 = 98{,}3\,\%$ проти $100/110 = 90{,}9\,\%$.
''')

# ------------------------------------------------------------------ 3
nb.md(r'''
---

# Норми на гармоніки. Пасивна корекція <a class="anchor" id="limits"></a>

Мільйони випрямлячів з ємнісним фільтром споживають струм одночасно — на верхівці синусоїди. Наслідки: спотворена напруга мережі, перегрів трансформаторів, а в чотирипровідних мережах — ще й перевантажений нульовий провід, бо третя гармоніка трьох фаз у ньому **додається**.

Тому стандарт **IEC 61000-3-2** (в Україні — ДСТУ EN 61000-3-2) обмежує гармоніки струму обладнання до 16 А на фазу. Обладнання поділено на класи:

| Клас | Обладнання (загалом) | Як задано межі |
|---|---|---|
| A | симетричне трифазне, побутова техніка та все, що не ввійшло до інших класів | абсолютні значення, А |
| B | переносний інструмент | у 1,5 раза більші, ніж для класу A |
| C | освітлення | у відсотках першої гармоніки |
| D | персональні комп'ютери, монітори, телевізори потужністю 75–600 Вт | у мА на ват, найжорсткіше |

Для класу D межі, зокрема, такі: 3-тя гармоніка — 3,4 мА/Вт, 5-та — 1,9, 7-ма — 1,0, 9-та — 0,5, 11-та — 0,35 мА/Вт. Конкретні числа й винятки під час проєктування беруть із чинної редакції стандарту.

**Пасивна корекція** — дросель у колі змінного або постійного струму, розрахований на частоту мережі. Він розтягує імпульс струму. Надійно й просто, але дросель важкий, вихідна напруга знижується, а $\lambda$ рідко перевищує 0,8–0,9.
''')
nb.md(r'''
### ⚙️ PySpice: гармоніки випрямляча 200 Вт і мережевий дросель <a class="anchor" id="spice-passive"></a>

Міст з конденсатором 220 мкФ споживає близько 200 Вт від мережі 230 В. Змінюємо індуктивність у колі змінного струму і порівнюємо гармоніки з межами класу D.
''')
nb.code(r'''
def passive_rect(Ls, P=200.0, U=230, C=220e-6, rs=0.5):
    Um = np.sqrt(2)*U; Lh = Ls*1e-3; Ud = 0.98*Um - 95*np.sqrt(Lh); R = Ud**2/P
    c = Circuit('passive'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 's1', 0); c.L('s', 's1', 's2', Lh); c.R('p', 's1', 's2', 3e4*np.sqrt(Lh)); c.R('s', 's2', 'a', rs)
    diode_bridge(c); c.R('b', 'b', '0', 1e6); c.C(1, 'p', '0', C, initial_condition=Ud); c.R('L', 'p', '0', R)
    an = tran_checked(c, 0.5, 5e-5); t = np.array(an.time); w = tail(t, 0.02, 1); g = lambda n: np.array(an[n])[w]
    return t[w] - t[w][0], g('s') - g('b'), np.array(an.branches['vi'])[w], g('p')

LIM_D = {3: 3.4, 5: 1.9, 7: 1.0, 9: 0.5, 11: 0.35, 13: 3.85/13, 15: 3.85/15, 17: 3.85/17, 19: 3.85/19}
fig, ax = plt.subplots(1, 2, figsize=(14, 4.4)); nh = np.array(list(LIM_D)); pas = []
for k, (Ls, col) in enumerate([(0.5, RED), (5, ORANGE), (20, BLUE), (50, GREEN)]):
    t, us, i, ud = passive_rect(Ls); P_ = avg(t, us*i); A = harmonics(t, i, 50, 40)
    ax[0].plot(t*1e3, i, color=col, label=f'$L_s$ = {Ls:g} мГн'.replace('.', ',')); ax[1].bar(nh + (k - 1.5)*0.42, A[nh]/np.sqrt(2)/P_*1e3, 0.42, color=col, label=f'{Ls:g} мГн'.replace('.', ','))
    pas.append((Ls, P_, avg(t, ud), thd(A)*100, power_factor(t, us, i), all(A[n]/np.sqrt(2)/P_*1e3 <= v for n, v in LIM_D.items())))
for j, (n, v) in enumerate(LIM_D.items()): ax[1].plot([n - 0.95, n + 0.95], [v, v], 'k', lw=2, label='межа класу D' if j == 0 else None)
ax[0].set_xlabel('t, мс'); ax[0].set_ylabel('i, А'); ax[0].legend(loc='lower left', fontsize=9); ax[1].set_xticks(nh); ax[1].set_xlabel('номер гармоніки'); ax[1].set_ylabel('мА/Вт (діюче)'); ax[1].legend(fontsize=9)
plt.tight_layout(); plt.show()
print(f'{"L, мГн":>8s}{"P, Вт":>8s}{"U_d, В":>9s}{"THD, %":>9s}{"λ":>7s}  клас D (3–19)')
for r in pas: print(f'{r[0]:8g}{r[1]:8.0f}{r[2]:9.0f}{r[3]:9.0f}{r[4]:7.2f}'.replace('.', ',') + ('   виконано' if r[5] else '   порушено'))
''')
nb.questions('керовані й синхронні випрямлячі, гармоніки', [
    ('Чому коефіцієнт потужності тиристорного випрямляча падає зі збільшенням $\\alpha$?', 'Струм мережі зсувається відносно напруги на кут $\\alpha$, тому $\\cos\\varphi_1 = \\cos\\alpha$. Форма струму при цьому не змінюється.'),
    ('Чому МДН-транзистор у синхронному випрямлячі вмикають «навпаки» — струмом від витоку до стоку?', 'Щоб внутрішній діод був спрямований так само, як замінюваний діод. Інакше він проводив би в закритому інтервалі й випрямлення не було б.'),
    ('Що станеться, якщо синхронний ключ закрити запізно?', 'Струм змінить напрямок, вихідний конденсатор почне розряджатися через обмотку. Після закривання енергія індуктивності викличе викид напруги.'),
    ('Чому третя гармоніка небезпечна для нульового проводу?', 'У трьох фазах вона має однакову фазу (зсув $3\\cdot120^\\circ = 360^\\circ$), тому в нульовому проводі струми третьої гармоніки додаються, а не компенсуються.')])

# ------------------------------------------------------------------ 4
nb.md(r'''
---

# Підвищувальний коректор коефіцієнта потужності <a class="anchor" id="boost-pfc"></a>

Ідея активного ККП: змусити випрямляч виглядати для мережі як **резистор**, тобто $i(t) = u(t)/R_e$. Для цього між діодним мостом і конденсатором ставлять підвищувальний перетворювач (Лекція 6) і керують ним так, щоб струм дроселя повторював форму $|u|$.

Саме підвищувальна схема підходить найкраще:

- дросель стоїть на вході, тому струм мережі неперервний і потребує лише малого фільтра;
- вихідна напруга 380–400 В вища за амплітуду мережі, тож схема працює протягом **усього** півперіоду;
- запасена на 400 В енергія дає змогу пережити короткий провал мережі.
''')
nb.code(r'''
def draw_boost_pfc(d, x=0):
    b = draw_bridge(d, x); xs = b + 4.2
    el(d, elm.Inductor, (b, 6), (xs, 6), '$L$'); el(d, elm.Diode, (xs, 6), (xs + 3, 6), 'VD5'); fet(d, xs, 0, 6, 'VT')
    wire(d, (b, 0), (xs + 5.4, 0)); wire(d, (xs + 3, 6), (xs + 5.4, 6)); el(d, elm.Capacitor, (xs + 3, 6), (xs + 3, 0), '$C$', 'bottom'); el(d, elm.Resistor, (xs + 5.4, 6), (xs + 5.4, 0), '$R_н$', 'bottom')
    dots(d, (xs, 6), (xs, 0), (xs + 3, 6), (xs + 3, 0)); return b, xs

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        draw_boost_pfc(d); text(d, 8, -0.9, '(а) підвищувальний ККП')
        for y0, on, ttl in [(3.6, True, '(б) VT відкрито: $u_L = |u|$'), (-1.6, False, '(в) VT закрито: $u_L = |u| - U_{вих}$')]:
            x0 = 18
            el(d, elm.SourceSin, (x0, y0), (x0, y0 + 2.8), '$|u|$'); el(d, elm.Inductor, (x0, y0 + 2.8), (x0 + 3, y0 + 2.8), '$L$'); wire(d, (x0, y0), (x0 + 7, y0)); wire(d, (x0 + 5, y0 + 2.8), (x0 + 7, y0 + 2.8))
            el(d, elm.Capacitor, (x0 + 5, y0 + 2.8), (x0 + 5, y0), '$C$', 'bottom'); el(d, elm.Resistor, (x0 + 7, y0 + 2.8), (x0 + 7, y0), '$R_н$', 'bottom'); dots(d, (x0 + 5, y0))
            if on: wire(d, (x0 + 3, y0 + 2.8), (x0 + 3, y0)); dots(d, (x0 + 3, y0), (x0 + 5, y0 + 2.8))
            else: wire(d, (x0 + 3, y0 + 2.8), (x0 + 5, y0 + 2.8)); dots(d, (x0 + 5, y0 + 2.8))
            text(d, x0 + 3.4, y0 - 0.75, ttl)
''')
nb.md(r'''
**Закон зміни коефіцієнта заповнення.** Частота комутації (десятки кілогерц) набагато вища за частоту мережі, тому на кожному періоді діє співвідношення сталого режиму підвищувального перетворювача $|u| = (1 - d)U_{вих}$:

$$d(\theta) = 1 - \frac{U_m|\sin\theta|}{U_{вих}}. \qquad (4)$$

Біля нуля напруги $d \to 1$, на вершині синусоїди $d_{min} = 1 - U_m/U_{вих}$.

## Струм дроселя і вибір індуктивності <a class="anchor" id="pfc-inductor"></a>

Амплітуда струму мережі: $I_m = \dfrac{\sqrt2P}{\eta U}$. Пульсації струму протягом півперіоду змінюються:

$$\Delta I(\theta) = \frac{|u|\,d}{Lf_к} = \frac{U_{вих}}{Lf_к}\,d(1 - d), \qquad \Delta I_{max} = \frac{U_{вих}}{4Lf_к}\;\text{ при }|u| = \frac{U_{вих}}2. \qquad (5)$$

Якщо амплітуда мережі менша від $U_{вих}/2$, найбільші пульсації — на вершині синусоїди. Індуктивність обирають за допустимими пульсаціями (20–40 % від $I_m$) при **найнижчій** мережі: там струм найбільший.
''')
nb.code(r'''
# Струм дроселя і d(θ) за півперіод: слайдер індуктивності (аналітично, частоту комутації занижено для наочності)
def pfc_waves(L_mH=1.0, U=230, f_k=20):
    Uo, P = 400.0, 500.0; fk = f_k*1e3; L = L_mH*1e-3; Um = np.sqrt(2)*U; Im = 2*P/Um; Nc = int(round(fk/100))
    t_, i_ = [], []
    for k in range(Nc):
        th_ = np.pi*(k + 0.5)/Nc; um = Um*np.sin(th_); dk = 1 - um/Uo; dI = um*dk/(L*fk); ia = Im*np.sin(th_)
        if dI/2 <= ia: ts, vs = [0, dk, 1], [ia - dI/2, ia + dI/2, ia - dI/2]
        else:                                                       # біля нуля напруги — переривчастий струм із тим самим середнім
            d1 = np.sqrt(2*ia*L*fk*(Uo - um)/(um*Uo)); ts, vs = [0, d1, min(d1*Uo/(Uo - um), 1), 1], [0, um*d1/(L*fk), 0, 0]
        t_ += [(k + x)/fk for x in ts]; i_ += vs
    t_, i_ = np.array(t_)*1e3, np.array(i_); x = np.linspace(0, np.pi, 300)
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.2), gridspec_kw=dict(width_ratios=[1.6, 1]))
    ax[0].plot(t_, i_, color=RED, lw=0.9, label='$i_L$'); ax[0].plot(x/np.pi*10, Im*np.sin(x), 'k', lw=2, label='середнє за період'); ax[0].set_xlabel('t, мс'); ax[0].set_ylabel('$i_L$, А'); ax[0].legend(loc='upper right')
    d_ = 1 - Um*np.sin(x)/Uo; ax[1].plot(x/np.pi*10, d_, color=BLUE, label='$d$'); ax[1].plot(x/np.pi*10, Uo*d_*(1 - d_)/(L*fk), color=ORANGE, label='ΔI, А'); ax[1].set_xlabel('t, мс'); ax[1].legend(); plt.tight_layout(); plt.show()
    print(f'I_m = {Im:.2f} А, ΔI_max = {(Uo*d_*(1-d_)/(L*fk)).max():.2f} А, d_min = {d_.min():.2f}'.replace('.', ','))

interact(pfc_waves, L_mH=widgets.SelectionSlider(options=[0.5, 1.0, 2.0, 4.0], value=2.0, description='L, мГн', continuous_update=False),
         U=widgets.SelectionSlider(options=[90, 115, 180, 230, 264], value=230, description='U, В', continuous_update=False),
         f_k=widgets.SelectionSlider(options=[10, 20, 50], value=20, description='$f_к$, кГц', continuous_update=False));
''')
nb.md(r'''
### ⚙️ PySpice: комутаційна модель ККП <a class="anchor" id="spice-pfc-sw"></a>

Модель з реальною комутацією ключа: $P$ = 300 Вт, $U$ = 230 В, $U_{вих}$ = 400 В, $L$ = 2 мГн, $f_к$ = 50 кГц. Регулятор струму — ПІ-ланка, реалізована керованими джерелами, плюс попереднє задання $d$ за формулою (4). Моделюємо один півперіод мережі (500 періодів комутації); вихідну напругу утримує великий конденсатор.
''')
nb.code(r'''
def pfc_switching(P=300.0, U=230, Uo=400.0, L=2e-3, fk=50e3):
    Um = np.sqrt(2)*U; Im = 2*P/Um; T = 1/fk
    c = Circuit('pfc sw'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 'a', 0); diode_bridge(c, p='r'); c.R('b', 'b', '0', 1e6); c.R('r', 'r', '0', 2e4); c.C('in', 'r', '0', 47e-9, initial_condition=0)
    c.V('l', 'r', 'r1', 0); c.L(1, 'r1', 'x', L, initial_condition=0); c.S(1, 'x', c.gnd, 'g', 'saw', model='SW_50M'); c.R('sn', 'x', 'sn', 100); c.C('sn', 'sn', '0', 100e-12, initial_condition=0); c.D(5, 'x', 'o', model='D_IDEAL'); c.C(1, 'o', '0', 2e-3, initial_condition=Uo); c.R('L', 'o', '0', Uo**2/P)
    wc = 2*np.pi*4e3; Kp = wc*L/Uo; Ki = Kp*wc/5
    c.PulseVoltageSource('saw', 'saw', c.gnd, initial_value=0, pulsed_value=1, delay_time=0, rise_time=T*0.98, fall_time=T*0.01, pulse_width=T*0.005, period=T)
    c.raw_spice += (f'Berr err 0 V={Im}*abs(v(s,b))/{Um}-i(vl)\nBint 0 q I={Ki}*v(err)\nCq q 0 1 IC=0\nRq q 0 1e6\n'
                    f'Bd d 0 V=min(0.97,max(0,1-abs(v(s,b))/{Uo}+{Kp}*v(err)+v(q)))\nBg g 0 V=v(d)+0.5\n')
    an = tran_checked(c, 0.01, T/60); t = np.array(an.time)
    return t, np.array(an.branches['vl']), np.array(an['s']) - np.array(an['b']), np.array(an['d']), np.array(an.branches['vi'])

ts, isw, usw, dsw, ig_sw = pfc_switching(); Im3 = 2*300/(np.sqrt(2)*230)
k_ = 50; Tk = 20e-6; ic = np.arange(0, 0.01 - Tk/2, Tk); cum = np.concatenate([[0], np.cumsum(0.5*(isw[1:] + isw[:-1])*np.diff(ts))]); iav = np.diff(np.interp(np.append(ic, 0.01), ts, cum))/Tk; tc = ic + Tk/2
fig, ax = plt.subplots(1, 2, figsize=(14, 4.4), gridspec_kw=dict(width_ratios=[1.5, 1]))
ax[0].plot(ts*1e3, isw, color=RED, lw=0.7, label='$i_L$ (ngspice)'); ax[0].plot(tc*1e3, iav, 'k', lw=2, label='середнє за $T_к$'); ax[0].plot(tc*1e3, Im3*np.sin(100*np.pi*tc), color=GREEN, ls='--', lw=1.5, label='задання'); ax[0].set_xlabel('t, мс'); ax[0].set_ylabel('$i_L$, А'); ax[0].legend(loc='upper right', fontsize=9); ax[0].set_ylim(-0.1, 3.4)
z = (ts > 5e-3) & (ts < 5.1e-3); ax[1].plot((ts[z] - 5e-3)*1e6, isw[z], color=RED); ax[1].set_xlabel('t − 5 мс, мкс'); ax[1].set_ylabel('$i_L$, А'); ax[1].set_title('На вершині синусоїди'); plt.tight_layout(); plt.show()
Um3 = np.sqrt(2)*230; dmin = 1 - Um3/400; mm = (ts > 5e-3) & (ts < 5e-3 + 10*Tk); t30 = np.arcsin(200/Um3)/(100*np.pi); mh = (ts > t30) & (ts < t30 + Tk)
Ah = harmonics(np.append(tc, tc + 0.01), np.append(iav, -iav), 50, 40)
compare([('амплітуда 1-ї гармоніки струму', Im3, Ah[1], 'А'), ('ΔI на вершині синусоїди', Um3*dmin/(2e-3*50e3), np.ptp(isw[mm]), 'А'), ('ΔI_max при |u| = U_вих/2', 400/(4*2e-3*50e3), np.ptp(isw[mh]), 'А')])
print(f'THD струму мережі після фільтрації пульсацій комутації: {thd(Ah)*100:.1f} %'.replace('.', ','))
''')
nb.md(r'''
## Двоконтурне керування за середнім струмом <a class="anchor" id="pfc-control"></a>

- **Внутрішній контур струму** — швидкий (смуга $f_{к.і} \approx f_к/10$, 5–10 кГц). Він утримує середній струм дроселя рівним завданню $i^* = g\,|u|$. З усередненої моделі $L\,di_L/dt = |u| - (1-d)U_{вих}$ передавальна функція від $d$ до струму $G_{id}(s) = U_{вих}/(sL)$, тому пропорційний коефіцієнт $K_{p.i} = 2\pi f_{к.і}L/U_{вих}$.
- **Зовнішній контур напруги** — повільний (смуга 5–20 Гц). Він змінює провідність $g$, тобто потужність $P = gU^2$. З балансу енергії конденсатора $CU_{вих}\,dU_{вих}/dt = P_{вх} - P_{вих}$ маємо $K_{p.u} = \omega_{к.u}CU_{вих}/U^2$.

Помножувач формує завдання струму з трьох сигналів: форми $|u|$, виходу регулятора напруги і ділення на $U^2$ (щоб коефіцієнт підсилення не залежав від мережі).
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.0) as d:
        circ = lambda x, y, s: (d.add(elm.Dot(radius=0.38, open=True).at((x, y)).zorder(1)), d.add(elm.Label().at((x, y - 0.14)).theta(0).label(s).zorder(9)))
        y = 3
        text(d, -0.5, y - 0.12, '$U^*_{вих}$'); arrow(d, (0, y), (1.12, y)); circ(1.5, y, 'Σ'); arrow(d, (1.88, y), (2.9, y)); block(d, 2.9, y - 0.7, 2.4, 1.4, 'ПІ напруги\n5–20 Гц', fontsize=11)
        arrow(d, (5.3, y), (6.62, y)); text(d, 5.95, y + 0.2, '$g$'); circ(7, y, '×'); arrow(d, (7.38, y), (8.62, y)); text(d, 7.95, y + 0.2, '$i^*$'); circ(9, y, 'Σ')
        arrow(d, (9.38, y), (10.3, y)); block(d, 10.3, y - 0.7, 2.4, 1.4, 'ПІ струму\n5–10 кГц', fontsize=11); arrow(d, (12.7, y), (13.8, y)); text(d, 13.2, y + 0.2, '$d$'); block(d, 13.8, y - 0.7, 1.6, 1.4, 'ШІМ'); arrow(d, (15.4, y), (16.6, y)); block(d, 16.6, y - 0.7, 2.4, 1.4, 'силова\nчастина', fontsize=11)
        arrow(d, (7, 5), (7, 3.38)); text(d, 7, 5.15, '$|u|$ (форма струму)'); wire(d, (17.2, 2.3), (17.2, 1.3), (9, 1.3)); arrow(d, (9, 1.3), (9, 2.62)); text(d, 12.8, 1.45, '$i_L$'); text(d, 9.3, 2.2, '–')
        wire(d, (18.4, 2.3), (18.4, 0.3), (1.5, 0.3)); arrow(d, (1.5, 0.3), (1.5, 2.62)); text(d, 10, 0.45, '$U_{вих}$'); text(d, 1.8, 2.2, '–')
''')
nb.md(r'''
## Пульсації подвоєної частоти й вихідний конденсатор <a class="anchor" id="pfc-cap"></a>

Навіть ідеальний ККП має пульсації виходу 100 Гц. За синусоїдних напруги й струму миттєва потужність мережі пульсує:

$$p(t) = U_mI_m\sin^2\omega t = P(1 - \cos2\omega t),$$

а навантаження споживає сталу $P$. Різницю $-P\cos2\omega t$ приймає конденсатор. Його струм $i_C \approx \dfrac{-P\cos2\omega t}{U_{вих}}$, отже, розмах пульсацій

$$\Delta U_{вих} = \frac{P}{\omega CU_{вих}}. \qquad (6)$$

Друга вимога — **час утримання** $t_{утр}$: при зникненні мережі вихід має бути вищим за $U_{min}$ ще 10–20 мс:

$$C \ge \frac{2Pt_{утр}}{U_{вих}^2 - U_{min}^2}. \qquad (7)$$

**Компроміс контуру напруги.** Пульсації 100 Гц проходять через регулятор напруги, модулюють $g$ і породжують **третю гармоніку** струму. Якщо $g = g_0(1 + m\sin2\omega t)$, то добуток $g\,\sin\omega t$ містить гармоніку $3\omega$ з відносною амплітудою $m/2$. Підставивши $m = K_{p.u}\Delta U_{вих}/(2g_0)$ і (6), дістанемо

$$\frac{I_3}{I_1} \approx \frac{f_{к.u}}{4f}. \qquad (8)$$

Для смуги 10 Гц третя гармоніка близько 5 %, для 50 Гц — уже 25 %. Тому контур напруги навмисно роблять повільним, а швидкі зміни навантаження згладжує конденсатор.
''')
nb.md(r'''
### 🔬 Контур напруги і спотворення струму <a class="anchor" id="demo-pfc"></a>

Усереднена модель ngspice: ключ і діод замінено керованими джерелами ($u_x = (1-d)U_{вих}$, $i_{VD} = (1-d)i_L$). Кроки комутації не розраховуються, тому можна моделювати десятки періодів мережі.
''')
nb.code(r'''
def pfc_average(fcv=10.0, P=300.0, C=220e-6, U=230, Uo=400.0, L=2e-3, nT=16, step=None):
    """Усереднений ККП; step=(t0, k) — стрибок навантаження в k разів у момент t0."""
    Um = np.sqrt(2)*U; g0 = P/U**2; wci = 2*np.pi*4e3; Kpi = wci*L/Uo; Kii = Kpi*wci/5; wcv = 2*np.pi*fcv; Kpv = wcv*C*Uo/U**2; Kiv = Kpv*wcv/8
    c = Circuit('pfc avg'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 'a', 0); diode_bridge(c, p='r'); c.R('b', 'b', '0', 1e6); c.R('r', 'r', '0', 5e4)
    c.V('l', 'r', 'r1', 0); c.L(1, 'r1', 'x', L, initial_condition=0); c.C(1, 'o', '0', C, initial_condition=Uo)
    k = '1' if step is None else f'(time>{step[0]} ? {step[1]} : 1)'
    c.raw_spice += (f'Bload o 0 I={P/Uo}*{k}\nBx x 0 V=(1-v(d))*v(o)\nBo 0 o I=(1-v(d))*i(vl)\n'
                    f'Bev ev 0 V={Uo}-v(o)\nBiv 0 qv I={Kiv}*v(ev)\nCqv qv 0 1 IC={g0}\nRqv qv 0 1e7\nBgg gg 0 V=max(0,v(qv)+{Kpv}*v(ev))\n'
                    f'Berr err 0 V=v(gg)*abs(v(s,b))-i(vl)\nBq 0 q I={Kii}*v(err)\nCq q 0 1 IC=0\nRq q 0 1e6\nBd d 0 V=min(0.98,max(0,1-abs(v(s,b))/v(o)+{Kpi}*v(err)+v(q)))\n')
    an = tran_checked(c, nT*0.02, 2e-5); t = np.array(an.time); g = lambda n: np.array(an[n])
    return t, g('s') - g('b'), np.array(an.branches['vi']), g('o'), g('gg')

def demo_pfc(fcv=10, C_uF=220):
    t, us, i, uo, gg = pfc_average(float(fcv), C=C_uF*1e-6); w = tail(t, 0.02, 1); tw = t[w] - t[w][0]; A = harmonics(t[w], i[w], 50, 40)
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.2), gridspec_kw=dict(width_ratios=[1, 1, 0.8]))
    ax[0].plot(tw*1e3, us[w]/100, color=GRAY, ls='--', lw=1.3, label='u/100, В'); ax[0].plot(tw*1e3, i[w], color=RED, label='i, А'); ax[0].legend(loc='lower left', fontsize=9); ax[0].set_title('Мережа')
    ax[1].plot(tw*1e3, uo[w], color=BLUE); ax[1].set_ylabel('$u_{вих}$, В'); ax[1].set_title('Вихідна напруга')
    n = np.arange(3, 20, 2); ax[2].bar(n, A[n]/A[1]*100, 1.2, color=VIOLET); ax[2].set_xticks(n); ax[2].set_xlabel('номер гармоніки'); ax[2].set_ylabel('% першої'); [a_.set_xlabel('t, мс') for a_ in ax[:2]]; plt.tight_layout(); plt.show()
    compare([('ΔU_вих = P/(ωCU_вих)', 300/(100*np.pi*C_uF*1e-6*400), np.ptp(uo[w]), 'В'), ('I₃/I₁ ≈ f_к.u/(4f)', fcv/200*100, A[3]/A[1]*100, '%')])
    print(f'THD = {thd(A)*100:.1f} %, λ = {power_factor(t[w], us[w], i[w]):.4f}'.replace('.', ','))

interact(demo_pfc, fcv=widgets.SelectionSlider(options=[5, 10, 20, 40], value=10, description='$f_{к.u}$, Гц', continuous_update=False),
         C_uF=widgets.SelectionSlider(options=[100, 220, 470], value=220, description='C, мкФ', continuous_update=False));
''')
nb.code(r'''
# Реакція на стрибок навантаження 150 → 300 Вт для двох налаштувань контуру напруги
fig, ax = plt.subplots(1, 2, figsize=(14, 4.2))
for fcv, col in [(5, BLUE), (20, ORANGE)]:
    t, us, i, uo, gg = pfc_average(float(fcv), P=150.0, nT=20, step=(0.1, 2)); ax[0].plot(t*1e3, uo, color=col, label=f'$f_{{к.u}}$ = {fcv} Гц'); ax[1].plot(t*1e3, i, color=col, lw=1.2, label=f'$f_{{к.u}}$ = {fcv} Гц')
ax[0].set_ylabel('$u_{вих}$, В'); ax[1].set_ylabel('i мережі, А'); ax[1].set_xlim(60, 260); [(a_.set_xlabel('t, мс'), a_.legend(loc='lower right')) for a_ in ax]; ax[0].set_title('Вихідна напруга'); ax[1].set_title('Струм мережі'); plt.tight_layout(); plt.show()
''')
nb.md(r'''
## Граничний режим струму <a class="anchor" id="bcm"></a>

За потужності до 200–300 Вт поширений **граничний режим** (boundary, або critical conduction mode). Транзистор відкривається щойно струм дроселя спав до нуля, а час відкритого стану $t_{on}$ протягом півперіоду **сталий**. Тоді піки струму $i_{пік} = |u|t_{on}/L$ самі повторюють форму напруги, а середній струм рівно вдвічі менший:

$$i_{сер}(\theta) = \frac{|u|\,t_{on}}{2L} \quad\Rightarrow\quad t_{on} = \frac{2LP}{\eta U^2}. \qquad (9)$$

Форму $|u|$ для регулятора вимірювати не потрібно: достатньо таймера та детектора нуля струму. Діод закривається при нульовому струмі, тож немає втрат на зворотне відновлення. Недоліки: піковий струм $2I_m$ і змінна частота

$$f_к(\theta) = \frac{1}{t_{on}}\left(1 - \frac{U_m|\sin\theta|}{U_{вих}}\right). \qquad (10)$$

Найнижча частота — на вершині синусоїди (для 230 В і 400 В вона вп'ятеро менша, ніж біля нуля).
''')
nb.code(r'''
def bcm_wave(P=150.0, U=230, Uo=400.0, L=2e-3):
    Um = np.sqrt(2)*U; ton = 2*L*P/U**2; t = 0.0; T_, I_, F_, X_ = [0], [0], [], []
    while t < 0.01:
        um = max(Um*np.sin(100*np.pi*(t + ton/2)), 1e-3); ip = um*ton/L; toff = L*ip/(Uo - um); T_ += [t + ton, t + ton + toff]; I_ += [ip, 0]; F_.append(1/(ton + toff)); X_.append(t); t += ton + toff
    return np.array(T_), np.array(I_), np.array(X_), np.array(F_), ton

tb, ib, xb, fb, ton_b = bcm_wave(); fig, ax = plt.subplots(1, 2, figsize=(14, 4.2), gridspec_kw=dict(width_ratios=[1.5, 1])); x = np.linspace(0, 0.01, 200); Imb = 2*150/(np.sqrt(2)*230)
ax[0].plot(tb*1e3, ib, color=RED, lw=0.7, label='$i_L$'); ax[0].plot(x*1e3, Imb*np.sin(100*np.pi*x), 'k', label='середнє'); ax[0].plot(x*1e3, 2*Imb*np.sin(100*np.pi*x), color=GRAY, ls='--', lw=1.3, label='обвідна піків'); ax[0].set_ylabel('$i_L$, А'); ax[0].legend(loc='upper right', fontsize=9); ax[0].set_ylim(0, 2.4)
ax[1].plot(xb*1e3, fb/1e3, color=BLUE, label='чисельно'); ax[1].plot(x*1e3, (1 - np.sqrt(2)*230*np.sin(100*np.pi*x)/400)/ton_b/1e3, color=ORANGE, ls='--', label='формула (10)'); ax[1].set_ylabel('$f_к$, кГц'); ax[1].legend(); [a_.set_xlabel('t, мс') for a_ in ax]; plt.tight_layout(); plt.show()
print(f't_on = {ton_b*1e6:.1f} мкс, f_к від {fb.min()/1e3:.0f} до {fb.max()/1e3:.0f} кГц'.replace('.', ',') + f'; енергія за півперіод: {np.sum(0.5*(ib[1:]+ib[:-1])*np.diff(tb)*np.sqrt(2)*230*np.sin(np.pi*100*0.5*(tb[1:]+tb[:-1]))):.3f} Дж (150 Вт × 10 мс = 1,5 Дж)'.replace('.', ',', 1))
''')
nb.md(nb.box('mistake', 'ККП не «вирівнює» пульсації виходу', r'''
Коректор робить синусоїдним **струм мережі**, але саме тому вихідна напруга неминуче пульсує з частотою 100 Гц. Намагання усунути ці пульсації швидким регулятором напруги знищує коефіцієнт потужності. Точну стабілізацію забезпечує наступний каскад — ізольований перетворювач (Лекція 8).
'''))

# ------------------------------------------------------------------ 5
nb.md(r'''
---

# Активні випрямлячі <a class="anchor" id="active"></a>

У підвищувальному ККП струм завжди проходить через два діоди вхідного моста, а енергія тече лише від мережі. **Активний випрямляч** (active front end) — це інвертор, увімкнений «навпаки»: мережа, дросель $L$ і транзисторний міст, що формує на своїх зажимах напругу $u_{ab}$ за допомогою ШІМ.

$$L\frac{di}{dt} = u - u_{ab}. \qquad (11)$$

Для першої гармоніки це рівняння комплексних амплітуд $\underline U = \underline U_{ab} + j\omega L\,\underline I$. Щоб струм збігався за фазою з мережею, $\underline U_{ab}$ має **відставати** на кут $\delta$ та бути трохи більшою:

$$\mathrm{tg}\,\delta = \frac{\omega LI}{U}, \qquad U_{ab} = \sqrt{U^2 + (\omega LI)^2}, \qquad P = \frac{U\,U_{ab}}{\omega L}\sin\delta. \qquad (12)$$

Якщо змінити знак $\delta$, струм опиниться у протифазі з напругою, і енергія піде **в мережу** (рекуперація). Змінюючи модуль $U_{ab}$, отримують реактивний струм будь-якого знака. Умова роботи — вихідна напруга, більша за амплітуду: активний випрямляч завжди підвищувальний.
''')
nb.code(r'''
fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
for ax, (ttl, I) in zip(axes, [('Випрямлення, cosφ = 1', 1.0), ('Рекуперація, cosφ = −1', -1.0), ('Лише реактивний струм', -0.9j)]):
    U = 2.4; X = 0.9; Ux = 1j*X*I; Uab = U - Ux
    for z0, z, col, lab, off in [(-0.14j if I.imag else 0, U - (0.14j if I.imag else 0), BLUE, '$U$', (-0.5, 0.12 if I == 1 else -0.32)), (0, Uab, RED, '$U_{ab}$', (-0.75, -0.42 if Uab.imag < 0 else 0.25)), (Uab, U, ORANGE, '$jωLI$', (0.12, 0.0) if abs(I.imag) == 0 else (-0.5, 0.3)), (0, 1.1*I, GREEN, '$I$', (0.05, 0.12) if I.imag == 0 else (0.1, 0.0))]:
        ax.annotate('', xy=(np.real(z), np.imag(z)), xytext=(np.real(z0), np.imag(z0)), arrowprops=dict(arrowstyle='-|>', color=col, lw=2.2, mutation_scale=16))
        end = z if lab != '$jωLI$' else (z + z0)/2; ax.text(np.real(end) + off[0], np.imag(end) + off[1], lab, color=col, fontsize=14)
    ax.set_xlim(-1.5, 3.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect('equal'); ax.set_title(ttl); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.show()
''')
nb.md(r'''
## Напівмостовий активний випрямляч <a class="anchor" id="half-bridge"></a>

Один вивід мережі через дросель під'єднано до середини транзисторної стійки, другий — до середньої точки двох конденсаторів. Транзистори працюють по черзі:

- **VT1 відкрито**: точка $a$ з'єднана з плюсом, $u_{ab} = +U_{вих}/2$, $L\,di/dt = u - U_{вих}/2 < 0$ — струм спадає, енергія дроселя й мережі заряджає $C_1$;
- **VT2 відкрито**: точка $a$ з'єднана з мінусом, $u_{ab} = -U_{вих}/2$, $L\,di/dt = u + U_{вих}/2 > 0$ — струм зростає (для $u > 0$ дросель накопичує енергію, $C_2$ розряджається).

З рівності середніх значень $u = (2d_1 - 1)U_{вих}/2$ отримуємо $d_1 = \dfrac12 + \dfrac{u}{U_{вих}}$, $d_2 = 1 - d_1$.

**Принцип дії однаковий для обох півперіодів**: окремого діодного моста немає, на шляху струму завжди **один** напівпровідниковий ключ. Ціна: кожен конденсатор має бути заряджений вище за амплітуду мережі ($U_{вих} > 2U_m \approx 650$ В), ключі розраховують на повну напругу 700–800 В, а крізь конденсатори тече весь струм мережі частотою 50 Гц. Різниця напруг $C_1$ і $C_2$ потребує балансування — невеликої постійної складової в завданні струму.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        el(d, elm.SourceSin, (0, 2.6), (0, 4.8), '$u$'); el(d, elm.Inductor, (0, 4.8), (4.2, 4.8), '$L$'); wire(d, (4.2, 2.6), (4.2, 5))
        fet(d, 4.2, 5, 7.6, 'VT1'); fet(d, 4.2, 0, 2.6, 'VT2'); wire(d, (4.2, 7.6), (10, 7.6)); wire(d, (4.2, 0), (10, 0)); text(d, 4.5, 4.35, '$a$')
        el(d, elm.Capacitor, (7.6, 7.6), (7.6, 3.6), '$C_1$', 'bottom'); el(d, elm.Capacitor, (7.6, 3.6), (7.6, 0), '$C_2$', 'bottom'); el(d, elm.Resistor, (10, 7.6), (10, 0), '$R_н$', 'bottom')
        wire(d, (0, 2.6), (1.4, 2.6), (1.4, 3.6), (7.6, 3.6)); text(d, 7.9, 3.7, '$b$'); dots(d, (4.2, 4.8), (7.6, 7.6), (7.6, 3.6), (7.6, 0)); text(d, 5, -0.9, '(а) напівмостовий активний випрямляч')
        for y0, up, ttl in [(5.4, True, '(б) VT1 відкрито: $u_{ab} = +U_{вих}/2$, $C_1$ заряджається'), (0.0, False, '(в) VT2 відкрито: $u_{ab} = -U_{вих}/2$, струм зростає')]:
            x0 = 14
            el(d, elm.SourceSin, (x0, y0), (x0, y0 + 2.6), '$u$'); el(d, elm.Inductor, (x0, y0 + 2.6), (x0 + 4, y0 + 2.6), '$L$')
            el(d, elm.Capacitor, (x0 + 4, y0 + 2.6), (x0 + 4, y0), '$C_1$' if up else '$C_2$', 'bottom'); wire(d, (x0 + 4, y0), (x0, y0)); text(d, x0 + 3.6, y0 + (1.55 if up else 0.75), '+', fontsize=14)
            arrow(d, (x0 + 0.5, y0 + 3.3), (x0 + 1.5, y0 + 3.3)); text(d, x0 + 1, y0 + 3.5, '$i$'); text(d, x0 + 2.3, y0 - 0.8, ttl)
''')
nb.md(r'''
У схемі (в) струм мережі входить у конденсатор $C_2$ з боку його **від'ємного** вивода, тому напруга $C_2$ допомагає мережі розганяти струм, а сам конденсатор розряджається.

## Мостовий активний випрямляч <a class="anchor" id="full-bridge"></a>

Дві транзисторні стійки дають три рівні напруги $u_{ab}$:

| Відкриті ключі | $u_{ab}$ | Що відбувається при $u > 0$, $i > 0$ |
|---|---|---|
| VT1, VT4 | $+U_{вих}$ | струм спадає, енергія йде на вихід |
| VT2, VT3 | $-U_{вих}$ | струм різко зростає (лише при двополярній ШІМ) |
| VT1, VT2 або VT3, VT4 | 0 | дросель під повною напругою мережі, струм зростає |

(VT1, VT3 — перша стійка, верхній і нижній; VT2, VT4 — друга.) За **однополярної ШІМ** використовують $+U_{вих}$ і 0 у додатний півперіод, $-U_{вих}$ і 0 у від'ємний. Стрибок напруги дроселя вдвічі менший, а частота пульсацій струму $2f_к$. Тому найбільші пульсації

$$\Delta I_{міст} = \frac{U_{вих}}{8Lf_к}, \qquad \Delta I_{напівміст} = \frac{U_{вих}}{4Lf_к}, \qquad (13)$$

причому напівміст потребує ще й удвічі більшої $U_{вих}$. За тих самих $L$ і $f_к$ пульсації відрізняються в чотири рази. Достатньо $U_{вих} > U_m$, тобто 380–400 В, а на шляху струму — два ключі.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        el(d, elm.SourceSin, (0, 2.6), (0, 5), '$u$'); el(d, elm.Inductor, (0, 5), (4.2, 5), '$L$'); wire(d, (4.2, 5), (4.2, 3.5))
        fet(d, 4.2, 5, 7.6, 'VT1'); fet(d, 4.2, 0, 2.6, 'VT3'); wire(d, (4.2, 2.6), (4.2, 3.5)); fet(d, 8, 5, 7.6, 'VT2'); fet(d, 8, 0, 2.6, 'VT4'); wire(d, (8, 2.6), (8, 5)); wire(d, (0, 2.6), (0, 3.2)); wire(d, (0, 2.6), (1.4, 2.6), (1.4, 3.6), (8, 3.6))
        wire(d, (4.2, 7.6), (13, 7.6)); wire(d, (4.2, 0), (13, 0)); el(d, elm.Capacitor, (10.8, 7.6), (10.8, 0), '$C$', 'bottom'); el(d, elm.Resistor, (13, 7.6), (13, 0), '$R_н$', 'bottom')
        dots(d, (4.2, 5), (8, 3.6), (8, 7.6), (8, 0), (10.8, 7.6), (10.8, 0)); text(d, 4.5, 4.55, '$a$'); text(d, 8.35, 3.75, '$b$'); text(d, 6.8, -0.9, 'Мостовий активний випрямляч (дросель у фазному проводі)')
''')
nb.md(r'''
### ⚙️ PySpice: порівняння напівмоста і моста <a class="anchor" id="spice-active"></a>

Однакові умови: 230 В, 2 кВт, $L$ = 5 мГн, $f_к$ = 10 кГц. Напівміст має $U_{вих}$ = 800 В, міст — 400 В. Керування — синусоїдна ШІМ з кутом і амплітудою, обчисленими за (12). Знак потужності можна змінити і побачити рекуперацію.
''')
nb.code(r'''
def active_rectifier(kind='full', P=2000.0, U=230, L=5e-3, fk=10e3):
    E = 400.0 if kind == 'full' else 800.0; Um = np.sqrt(2)*U; Im = 2*P/Um; T = 1/fk; wL = 100*np.pi*L
    Uabm, dl = np.hypot(Um, wL*Im), np.degrees(np.arctan2(wL*Im, Um)); M = Uabm/(E if kind == 'full' else E/2)
    c = Circuit('active'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 's1', 0); c.L(1, 's1', 'a', L, initial_condition=0)
    def leg(k, node, sg):
        """Стійка: верхній ключ відкрито, поки sg·M·sin(ωt − δ) більше за трикутну несучу; моменти перемикань обчислено наперед."""
        n = np.arange(int(round(0.04*fk))); up = n % 2 == 0; x = np.full(len(n), 0.5); ref = lambda t: sg*M*np.sin(100*np.pi*t - np.radians(dl))
        for _ in range(8): r_ = ref((n + x)*T/2); x = np.where(up, (r_ + 1)/2, (1 - r_)/2)
        ts = (n + np.clip(x, 0.002, 0.998))*T/2; e = T/2000; pts = [(0, 1)]
        for u_, tk in zip(up, ts): pts += [(tk - e, 1.0 if u_ else 0.0), (tk + e, 0.0 if u_ else 1.0)]
        pw = lambda f: '\n+ '.join(f'{a_:.9g} {f(v):g}' for a_, v in pts)
        c.raw_spice += f'Vg{k} g{k} 0 PWL({pw(lambda v: v)})\nVh{k} h{k} 0 PWL({pw(lambda v: 1 - v)})\n'
        c.S(f't{k}', 'dc', node, f'g{k}', c.gnd, model='SW_10M'); c.S(f'b{k}', node, 'n', f'h{k}', c.gnd, model='SW_10M')
    leg(1, 'a', 1)
    if kind == 'full': c.V('dc', 'dc', 'n', E); leg(2, 'b', -1); c.R('g', 'n', '0', 1e6)
    else: c.V('dc1', 'dc', 'b', E/2); c.V('dc2', 'b', 'n', E/2); c.R('g', 'b', '0', 1.0)
    an = tran_checked(c, 0.02, T/60); t = np.array(an.time); g = lambda n: np.array(an[n]); return t, g('s') - g('b'), np.array(an.branches['vi']), g('a') - g('b'), Im, E

def demo_active(P_kW=2.0):
    fig, ax = plt.subplots(2, 2, figsize=(14, 6.4), sharex=True); rows = []; lam = []
    for k, (kind, nm) in enumerate([('half', 'Напівміст, 800 В'), ('full', 'Міст, 400 В')]):
        t, u, i, uab, Im, E = active_rectifier(kind, P_kW*1e3); ax[0, k].plot(t*1e3, uab, color=GRAY, lw=0.4, label='$u_{ab}$'); ax[0, k].plot(t*1e3, u, color=BLUE, label='$u$'); ax[0, k].set_title(nm); ax[1, k].plot(t*1e3, i, color=RED, lw=1); ax[1, k].set_xlabel('t, мс'); ax[0, k].legend(loc='upper right', fontsize=9)
        A = harmonics(t, i, 50, 1000); r = i - Im*np.sin(100*np.pi*t); dImax = max(np.ptp(r[(t >= x) & (t < x + 1e-4)]) for x in np.arange(0, 0.02, 1e-4)); rows += [(f'{nm}: 1-ша гармоніка', abs(Im), A[1], 'А'), (f'{nm}: ΔI_max за (13)', E/((4 if kind == "half" else 8)*5e-3*10e3), dImax, 'А')]; lam.append(f'{nm}: λ = {power_factor(t, u, i):.3f}, THD = {thd(A)*100:.1f} %')
    ax[0, 0].set_ylabel('u, В'); ax[1, 0].set_ylabel('i мережі, А'); plt.tight_layout(); plt.show(); compare(rows); print(*lam, sep='\n')

interact(demo_active, P_kW=widgets.SelectionSlider(options=[-2.0, -1.0, 1.0, 2.0], value=2.0, description='P, кВт', continuous_update=False));
''')
nb.md(r'''
## Безмостовий ККП (totem-pole) <a class="anchor" id="totem"></a>

Якщо в мостовому випрямлячі лише одна стійка працює на високій частоті, а друга перемикається з частотою мережі, маємо **totem-pole ККП**. Повільна стійка (VT3, VT4 — звичайні кремнієві МДН-транзистори з малим опором) під'єднує нижній або верхній полюс виходу до нуля мережі. Швидка стійка (VT1, VT2) працює як підвищувальний перетворювач: у додатний півперіод VT2 — основний ключ, VT1 — синхронний випрямляч; у від'ємний ролі міняються.

На шляху струму два канали замість двох діодів моста й діода або ключа ККП. Для 230 В, 3 кВт це підвищує ККД з 97 до понад 98,5 %.

Довгий час схему стримував внутрішній діод Si-транзисторів: у режимі неперервних струмів його зворотне відновлення викликало величезні втрати. Тому швидку стійку будують на **GaN або SiC** ключах, а з кремнієвими обмежуються граничним режимом струму.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        for x0, hl, ttl in [(0, 2, '(а) $u > 0$, VT2 відкрито — накопичення'), (14.5, 1, '(б) $u > 0$, VT1 відкрито — передача на вихід')]:
            el(d, elm.SourceSin, (x0, 2.6), (x0, 5), '$u$'); el(d, elm.Inductor, (x0, 5), (x0 + 4.2, 5), '$L$'); wire(d, (x0 + 4.2, 2.6), (x0 + 4.2, 5))
            for k, xx, yb in [(1, 4.2, 5), (2, 4.2, 0), (3, 8, 5), (4, 8, 0)]: fet(d, x0 + xx, yb, yb + 2.6, f'VT{k}')
            wire(d, (x0 + 8, 2.6), (x0 + 8, 5)); wire(d, (x0, 2.6), (x0 + 1.4, 2.6), (x0 + 1.4, 3.6), (x0 + 8, 3.6)); wire(d, (x0 + 4.2, 7.6), (x0 + 12, 7.6)); wire(d, (x0 + 4.2, 0), (x0 + 12, 0))
            el(d, elm.Capacitor, (x0 + 10, 7.6), (x0 + 10, 0), '$C$', 'bottom'); el(d, elm.Resistor, (x0 + 12, 7.6), (x0 + 12, 0), '$R_н$', 'bottom'); dots(d, (x0 + 4.2, 5), (x0 + 8, 3.6), (x0 + 8, 7.6), (x0 + 8, 0), (x0 + 10, 7.6), (x0 + 10, 0))
            path = [(0.3, 4.65), (4.45, 4.65)] + ([(4.45, 0.3), (7.75, 0.3), (7.75, 3.3), (1.7, 3.3)] if hl == 2 else [(4.45, 7.3), (9.75, 7.3), (9.75, 0.3), (8.25, 0.3), (8.25, 3.3), (1.7, 3.3)])
            for p, q in zip(path, path[1:]): d.add(elm.Line().endpoints((x0 + p[0], p[1]), (x0 + q[0], q[1])).color(RED).linewidth(1.6).linestyle('--'))
            text(d, x0 + 6, -0.9, ttl); text(d, x0 + 3.6, 8.0, 'швидка стійка', fontsize=10); text(d, x0 + 7.6, 8.0, 'повільна стійка', fontsize=10)
''')

# ------------------------------------------------------------------ 6
nb.md(r'''
---

# Трифазний активний випрямляч <a class="anchor" id="three-phase-active"></a>

Шість транзисторів і три дроселі. Сумарна потужність трьох фаз стала, тому пульсацій 100 Гц на виході **немає**, а конденсатор визначають лише пульсації комутації та стрибки навантаження. Мінімальна вихідна напруга — амплітуда лінійної: $U_{вих} > \sqrt2U_л = 566$ В; типово беруть 650–800 В.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        xs = [6.8, 10.4, 14.0]; ys = [4.9, 3.8, 2.7]
        for k, (x_, y_, ph) in enumerate(zip(xs, ys, 'ABC')):
            el(d, SourceSinH, (0, y_), (1.6, y_)); text(d, 1.65, y_ + 0.2, f'$u_{ph}$'); el(d, elm.Inductor, (1.9, y_), (4.4, y_), '$L$'); wire(d, (1.6, y_), (1.9, y_)); wire(d, (4.4, y_), (x_, y_))
            fet(d, x_, 5.4, 8, f'VT{2*k + 1}', Igbt); fet(d, x_, -0.4, 2.2, f'VT{[4, 6, 2][k]}', Igbt); wire(d, (x_, 2.2), (x_, 5.4)); dots(d, (x_, y_))
            for yb in (5.4, -0.4): el(d, elm.Diode, (x_ + 0.85, yb + 0.3), (x_ + 0.85, yb + 2.3)); wire(d, (x_ + 0.85, yb + 0.3), (x_, yb + 0.3)); wire(d, (x_ + 0.85, yb + 2.3), (x_, yb + 2.3)); dots(d, (x_, yb + 0.3), (x_, yb + 2.3))
        wire(d, (0, 2.7), (0, 4.9)); wire(d, (xs[0], 8), (18.6, 8)); wire(d, (xs[0], -0.4), (18.6, -0.4)); el(d, elm.Capacitor, (16.5, 8), (16.5, -0.4), '$C$', 'bottom'); el(d, elm.Resistor, (18.6, 8), (18.6, -0.4), '$R_н$', 'bottom')
        dots(d, (0, 3.8), (xs[1], 8), (xs[2], 8), (xs[1], -0.4), (xs[2], -0.4), (16.5, 8), (16.5, -0.4))
''')
nb.md(r'''
**Перетворення в осі dq.** Три змінні струми незручні для ПІ-регулятора: він не усуває похибку синусоїдного завдання. Тому переходять до системи координат, що обертається разом із вектором напруги мережі (кут $\hat\theta$ дає ФАПЧ):

$$\begin{bmatrix}x_d\\x_q\end{bmatrix} = \frac23\begin{bmatrix}\cos\theta & \cos(\theta - \frac{2\pi}3) & \cos(\theta + \frac{2\pi}3)\\ -\sin\theta & -\sin(\theta - \frac{2\pi}3) & -\sin(\theta + \frac{2\pi}3)\end{bmatrix}\begin{bmatrix}x_a\\x_b\\x_c\end{bmatrix}. \qquad (14)$$

В усталеному режимі $x_d$, $x_q$ — **сталі**. Якщо вісь $d$ суміщено з вектором напруги ($u_q = 0$, $u_d = U_m$), то $P = \frac32U_mi_d$, $Q = -\frac32U_mi_q$: активною потужністю керує $i_d$, реактивною — $i_q$.

Після підстановки (14) у рівняння дроселів з'являються перехресні зв'язки $\omega L$:

$$L\frac{di_d}{dt} = u_d - Ri_d + \omega Li_q - v_d, \qquad L\frac{di_q}{dt} = u_q - Ri_q - \omega Li_d - v_q. \qquad (15)$$

Регулятор компенсує їх попереднім заданням: $v_d = u_d + \omega Li_q - \mathrm{ПІ}(i_d^* - i_d)$, $v_q = u_q - \omega Li_d - \mathrm{ПІ}(i_q^* - i_q)$. Тоді кожна вісь — простий об'єкт $1/(sL + R)$, а за вибору $K_p = \omega_cL$, $K_i = \omega_cR$ замкнений контур є ланкою першого порядку зі сталою часу $1/\omega_c$. Завдання $i_d^*$ формує повільніший регулятор вихідної напруги, $i_q^*$ зазвичай дорівнює нулю.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.0) as d:
        text(d, -0.6, 4.35, '$U^*_{вих}$'); arrow(d, (0, 4.5), (0.9, 4.5)); block(d, 0.9, 3.9, 2.2, 1.2, 'ПІ напруги', fontsize=11); arrow(d, (3.1, 4.5), (4.9, 4.5)); text(d, 4, 4.7, '$i_d^*$')
        arrow(d, (3.4, 2.4), (4.9, 2.4)); text(d, 2.6, 2.25, '$i_q^* = 0$'); block(d, 4.9, 3.9, 2.4, 1.2, 'ПІ струму $d$', fontsize=11); block(d, 4.9, 1.8, 2.4, 1.2, 'ПІ струму $q$', fontsize=11)
        arrow(d, (7.3, 4.5), (8.6, 4.5)); arrow(d, (7.3, 2.4), (8.6, 2.4)); block(d, 8.6, 1.8, 2.6, 3.3, 'розв\'язка\n$±ωL$\n+ $u_d, u_q$', fontsize=11); arrow(d, (11.2, 3.5), (12.6, 3.5)); text(d, 11.9, 3.7, '$v_{dq}$')
        block(d, 12.6, 2.7, 1.8, 1.6, 'dq→abc'); arrow(d, (14.4, 3.5), (15.4, 3.5)); block(d, 15.4, 2.7, 1.7, 1.6, 'ШІМ'); arrow(d, (17.1, 3.5), (18.1, 3.5)); block(d, 18.1, 2.4, 2.2, 2.2, 'міст\n6 ключів', fontsize=11)
        wire(d, (19.2, 2.4), (19.2, 0.2)); arrow(d, (19.2, 0.2), (14.4, 0.2)); block(d, 12.6, -0.5, 1.8, 1.4, 'abc→dq'); text(d, 17, 0.35, '$i_a, i_b, i_c$'); wire(d, (12.6, 0.2), (6.1, 0.2)); arrow(d, (6.1, 0.2), (6.1, 1.8)); text(d, 9, 0.35, '$i_d, i_q$')
        block(d, 15.4, -2.8, 1.7, 1.3, 'ФАПЧ'); arrow(d, (19.2, -2.15), (17.1, -2.15)); text(d, 18.4, -1.95, '$u_a, u_b, u_c$'); wire(d, (15.4, -2.15), (13.5, -2.15)); arrow(d, (13.5, -2.15), (13.5, -0.5)); text(d, 14.3, -1.95, '$\\hatθ$')
''')
nb.code(r'''
# Модель керування в осях dq: стрибок навантаження 5 → 15 кВт, потім рекуперація −10 кВт (Python, усереднена модель)
def dq_rectifier(fc=500.0, fv=30.0):
    L, R, C, w, Um, Uo = 3e-3, 0.1, 1e-3, 100*np.pi, 400*np.sqrt(2/3), 700.0; h = 2e-5; N = int(0.2/h)
    wc, wv = 2*np.pi*fc, 2*np.pi*fv; Kp, Ki = wc*L, wc*R; Kpv = wv*C*Uo/(1.5*Um); Kiv = Kpv*wv/4
    id_, iq, u, xd, xq, xv = 5000/(1.5*Um), 0.0, Uo, -0.1*5000/(1.5*Um)*0, 0.0, 5000/(1.5*Um); out = np.zeros((N, 6))
    for k in range(N):
        t = k*h; PL = 5e3 if t < 0.04 else (15e3 if t < 0.12 else -10e3); ev = Uo - u; idr = np.clip(xv + Kpv*ev, -60, 60); xv += Kiv*ev*h
        ed, eq = idr - id_, -iq; xd += Ki*ed*h; xq += Ki*eq*h
        vd = Um + w*L*iq - (Kp*ed + xd); vq = -w*L*id_ - (Kp*eq + xq)
        pdc = 1.5*(vd*id_ + vq*iq)
        id_ += h/L*(Um - R*id_ + w*L*iq - vd); iq += h/L*(-R*iq - w*L*id_ - vq); u += h/C*(pdc - PL)/u
        th = w*t; out[k] = t, idr, id_, iq, u, id_*np.cos(th) - iq*np.sin(th)
    return out.T, Um

(tq, idr, idq, iqq, uq, iaq), Umq = dq_rectifier()
fig, ax = plt.subplots(3, 1, figsize=(11, 7.6), sharex=True); ax[0].plot(tq*1e3, idr, color=GRAY, ls='--', label='$i_d^*$'); ax[0].plot(tq*1e3, idq, color=RED, label='$i_d$'); ax[0].plot(tq*1e3, iqq, color=GREEN, label='$i_q$'); ax[0].set_ylabel('А'); ax[0].legend(loc='upper right', ncol=3)
ax[1].plot(tq*1e3, uq, color=BLUE); ax[1].set_ylabel('$u_{вих}$, В'); ax[2].plot(tq*1e3, iaq, color=RED, label='$i_a$, А'); ax[2].plot(tq*1e3, Umq*np.cos(100*np.pi*tq)/10, color=GRAY, ls='--', lw=1.2, label='$u_a$/10, В'); ax[2].legend(loc='upper right', ncol=2); ax[2].set_ylim(-45, 58); ax[2].set_xlabel('t, мс'); plt.tight_layout(); plt.show()
k1 = np.argmin(abs(tq - 0.118)); print(f'15 кВт: i_d за формулою P/(1,5U_m) = {15e3/(1.5*Umq):.1f} А, у моделі {idq[k1]:.1f} А (різниця — втрати на R)')
''')
nb.md(r'''
Після 120 мс навантаження віддає енергію (гальмування двигуна): $i_d$ змінює знак, і струм фази $i_a$ опиняється в протифазі з напругою. Діодний випрямляч у такій ситуації не може повернути енергію, і напруга ланки зростала б до небезпечного рівня.
''')

# ------------------------------------------------------------------ 7
nb.md(r'''
---

# Синхронізація з мережею: ФАПЧ <a class="anchor" id="pll"></a>

Активний випрямляч має знати фазу мережі. Детектор переходу через нуль чутливий до завад і оновлюється лише двічі за період. **Фазове автопідстроювання частоти** (ФАПЧ, phase-locked loop) стежить за фазою безперервно. Воно складається з трьох ланок:

1. **Фазовий детектор** (ФД) — виробляє сигнал, пропорційний різниці фаз $\theta - \hat\theta$;
2. **Петльовий фільтр** (ПФ) — ПІ-ланка, визначає швидкодію й придушення завад;
3. **Керований генератор** (VCO) — інтегратор: $\hat\theta = \int\hat\omega\,dt$.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.0) as d:
        text(d, -0.4, 1.85, '$u(t)$'); arrow(d, (0, 2), (1.4, 2)); block(d, 1.4, 1.2, 2.8, 1.6, 'фазовий\nдетектор'); arrow(d, (4.2, 2), (5.8, 2)); text(d, 5, 2.2, '$ε$')
        block(d, 5.8, 1.2, 2.8, 1.6, 'фільтр\n$K_p + K_i/s$'); arrow(d, (8.6, 2), (10.6, 2)); text(d, 9.5, 2.2, '$Δω$'); d.add(elm.Dot(radius=0.36, open=True).at((11, 2)).zorder(1)); d.add(elm.Label().at((11, 1.86)).theta(0).label('Σ').zorder(9)); arrow(d, (11, 3.6), (11, 2.36)); text(d, 11, 3.75, '$ω_0$ = 314 рад/с')
        arrow(d, (11.36, 2), (13, 2)); text(d, 12.2, 2.2, '$\\hatω$'); block(d, 13, 1.2, 2.8, 1.6, 'генератор\n$1/s$'); arrow(d, (15.8, 2), (18, 2)); text(d, 17.5, 2.2, '$\\hatθ$'); dots(d, (16.6, 2)); wire(d, (16.6, 2), (16.6, 0), (2.8, 0)); arrow(d, (2.8, 0), (2.8, 1.2))
''')
nb.md(r'''
**Однофазний ФД-помножувач.** Нехай $u = U_m\sin\theta$. Помножимо її на $\cos\hat\theta$:

$$\varepsilon = U_m\sin\theta\cos\hat\theta = \frac{U_m}2\left[\sin(\theta - \hat\theta) + \sin(\theta + \hat\theta)\right].$$

Перший доданок — корисний, другий — завада частотою 100 Гц, рівна йому за амплітудою. Її доводиться придушувати, тому така ФАПЧ повільна.

**ФАПЧ в осях dq** (synchronous reference frame, SRF-PLL). Для трифазної мережі ортогональні складові є завжди, і перетворення (14) дає $u_q = U_m\sin(\theta - \hat\theta) \approx U_m(\theta - \hat\theta)$ без завади 100 Гц. Регулятор зводить $u_q$ до нуля. В однофазній мережі другу складову, зсунуту на 90°, створюють штучно — наприклад, узагальненим інтегратором другого порядку (SOGI):

$$\dot x_1 = \hat\omega\,[k(u - x_1) - x_2], \qquad \dot x_2 = \hat\omega\,x_1.$$

В усталеному режимі $x_1 = u$, а $x_2$ відстає від неї на 90°.

**Налаштування.** Лінеаризований контур $U_m\left(K_p + \dfrac{K_i}s\right)\dfrac1s$ має другий порядок:

$$\omega_n = \sqrt{U_mK_i}, \quad \zeta = \frac{U_mK_p}{2\omega_n} \quad\Rightarrow\quad K_p = \frac{2\zeta\omega_n}{U_m}, \quad K_i = \frac{\omega_n^2}{U_m}. \qquad (16)$$

Після стрибка фази $\varphi_0$ похибка змінюється за законом

$$\varphi(t) = \varphi_0e^{-\zeta\omega_nt}\left(\cos\omega_dt - \frac{\zeta}{\sqrt{1-\zeta^2}}\sin\omega_dt\right), \qquad \omega_d = \omega_n\sqrt{1-\zeta^2}. \qquad (17)$$

Час установлення (до 2 %) — близько $4/(\zeta\omega_n)$. Широка смуга — швидка реакція, але гірше придушення гармонік і несиметрії мережі.
''')
nb.md(r'''
### 🔬 ФАПЧ в осях dq <a class="anchor" id="demo-pll"></a>

У момент 100 мс фаза мережі стрибком змінюється, а в момент 250 мс частота зростає до 51 Гц. Порівняйте трифазну ФАПЧ, однофазну із SOGI та теорію (17). Додайте 5-ту гармоніку і подивіться, як вона проходить у частоту $\hat\omega$ за різної смуги. Для помножувача показано лише фазу: оцінка частоти в ньому коливається на десятки герц через заваду 100 Гц.
''')
nb.code(r'''
import math

def pll_sim(fn=20.0, zeta=0.707, jump=30.0, h5=0.0, tend=0.42, mode='3ph'):
    h = 1e-4; N = int(tend/h); Um = 325.0; wn = 2*math.pi*fn; Kp, Ki = 2*zeta*wn/Um, wn**2/Um; th = 0.0; thh = 0.0; xi = 0.0; x1, x2 = 0.0, -Um; out = np.zeros((N, 3))
    for k in range(N):
        t = k*h; f = 50.0 if t < 0.25 else 51.0; th += 2*math.pi*f*h + (math.radians(jump) if abs(t - 0.1) < h/2 else 0)
        if mode == '3ph': al = Um*(math.sin(th) + h5*math.sin(-5*th)); be = -Um*(math.cos(th) + h5*math.cos(-5*th))       # 5-та — зворотної послідовності
        elif mode == 'mult': al, be = Um*(math.sin(th) + h5*math.sin(5*th)), 0.0
        else:
            wh = 100*math.pi + xi; hs = h/8                                                    # SOGI — дрібніший крок інтегрування
            for j in range(8):
                tj = th - 2*math.pi*f*hs*(7 - j); u = Um*(math.sin(tj) + h5*math.sin(5*tj)); x1 += hs*wh*(1.414*(u - x1) - x2); x2 += hs*wh*x1
            al, be = x1, x2
        uq = (al*math.cos(thh) + be*math.sin(thh))*(2 if mode == 'mult' else 1)
        xi += Ki*uq*h; w = 100*math.pi + Kp*uq + xi; thh += w*h; out[k] = t, math.degrees(math.remainder(th + 2*math.pi*f*h - thh, 2*math.pi)), w/(2*math.pi)
    return out.T

def demo_pll(fn=20, h5=0.0, jump=30):
    a = pll_sim(float(fn), jump=float(jump), h5=h5); b = pll_sim(float(fn), jump=float(jump), h5=h5, mode='sogi'); m = pll_sim(float(fn), jump=float(jump), h5=h5, mode='mult'); wn = 2*np.pi*fn; z = 0.707; wd = wn*np.sqrt(1 - z*z)
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.4)); s = a[0]*1e3
    for q, col, lab in [(m, '#cbd5e1', 'однофазна, помножувач'), (b, ORANGE, 'однофазна, SOGI'), (a, BLUE, 'трифазна (SRF)')]: ax[0].plot(s, q[1], color=col, lw=1.6, label=lab); _ = ax[1].plot(s, q[2], color=col, lw=1.6, label=lab) if q is not m else None
    tt = np.linspace(0, 0.14, 300); ax[0].plot(100 + tt*1e3, jump*np.exp(-z*wn*tt)*(np.cos(wd*tt) - z/np.sqrt(1 - z*z)*np.sin(wd*tt)), 'k--', lw=1.3, label='формула (17)')
    ax[0].set_xlim(60, 420); ax[1].set_xlim(60, 420); ax[0].set_ylim(-jump*0.9 - 5, jump*1.3 + 5); ax[1].set_ylim(47, 60); ax[0].set_ylabel('фазова похибка, град'); ax[1].set_ylabel('оцінка частоти, Гц'); [(a_.set_xlabel('t, мс'), a_.legend(fontsize=9, loc='upper right')) for a_ in ax]; plt.tight_layout(); plt.show()
    dv = a[0] >= 0.1; e = a[1][dv]; late = np.where(abs(e[:1400]) > 0.02*jump)[0]; ts2 = (late[-1] + 1)*1e-4*1e3 if len(late) else 0
    print(f'Мінімум похибки після стрибка: теорія {-jump*np.exp(-1.0*z/np.sqrt(1-z*z)*2*np.arctan2(np.sqrt(1-z*z), z))*1.0:.1f}°, трифазна модель {e[:1400].min():.1f}°;  оцінка часу 4/(ζω_n) = {4/(z*wn)*1e3:.0f} мс'.replace('.', ',') + (f', у моделі {ts2:.0f} мс' if h5 == 0 else ''))

interact(demo_pll, fn=widgets.SelectionSlider(options=[5, 10, 20, 40], value=20, description='$f_n$, Гц', continuous_update=False),
         h5=widgets.SelectionSlider(options=[0.0, 0.03, 0.08], value=0.0, description='5-та гарм.', continuous_update=False), jump=widgets.SelectionSlider(options=[10, 30, 60], value=30, description='стрибок, °', continuous_update=False));
''')
nb.questions('ККП, активні випрямлячі, ФАПЧ', [
    ('Чому для ККП обирають саме підвищувальний перетворювач?', 'Дросель на вході дає неперервний струм мережі, а вихідна напруга, більша за амплітуду мережі, дозволяє керувати струмом протягом усього півперіоду.'),
    ('Чому контур напруги ККП має смугу лише 5–20 Гц?', 'Ширша смуга пропускає пульсації 100 Гц у завдання струму, і з\'являється третя гармоніка: $I_3/I_1 \\approx f_{к.u}/(4f)$.'),
    ('Поясніть роботу напівмостового активного випрямляча.', 'Два транзистори стійки по черзі під\'єднують дросель до плюса або мінуса виходу. Нуль мережі сидить на середній точці конденсаторів, тому на вході моста $\\pm U_{вих}/2$. Змінюючи тривалість станів, керують струмом дроселя. Потрібна $U_{вих} > 2U_m$.'),
    ('Які переваги мостового активного випрямляча перед напівмостовим?', 'Удвічі менша потрібна вихідна напруга, три рівні $u_{ab}$ і подвоєна частота пульсацій, а отже, менший дросель. Струм 50 Гц не тече через середню точку конденсаторів.'),
    ('Чому на виході трифазного активного випрямляча немає пульсацій 100 Гц?', 'Сума миттєвих потужностей трьох симетричних фаз стала.'),
    ('Як змінити напрямок потужності в активному випрямлячі?', 'Змінити знак кута $\\delta$ між $\\underline U$ і $\\underline U_{ab}$ (в осях dq — знак $i_d^*$). Вектор $\\underline U_{ab}$, що випереджає мережу, віддає енергію.')])

# ------------------------------------------------------------------ 8
nb.md(r'''
---

# Приклад проєктування ККП 500 Вт <a class="anchor" id="design"></a>

**Завдання.** Підвищувальний ККП у режимі неперервних струмів: вхід 90–264 В, 50 Гц, вихід 400 В, 500 Вт, $f_к$ = 100 кГц, ККД ≥ 95 %, час утримання 20 мс до 300 В. Обрати дросель, конденсатор і ключі, налаштувати контур напруги.
''')
nb.code(r'''
P, eta, Uo, fk, f = 500.0, 0.95, 400.0, 100e3, 50.0; Ulo, Uhi = 90.0, 264.0
# Крок 1. Найбільший струм мережі — за мінімальної напруги
Im = np.sqrt(2)*P/(eta*Ulo); print(f'Крок 1. I_m = {Im:.2f} А (діючий {Im/np.sqrt(2):.2f} А)')
# Крок 2. Дросель: пульсації 30 % на вершині синусоїди
Um = np.sqrt(2)*Ulo; D = 1 - Um/Uo; dI = 0.3*Im; L = Um*D/(dI*fk)
print(f'Крок 2. D = {D:.3f}, ΔI = {dI:.2f} А, L = {L*1e6:.0f} мкГн, I_L.max = {Im + dI/2:.1f} А')
# Крок 3. Конденсатор: час утримання (7), пульсації (6)
C_h = 2*P*20e-3/(Uo**2 - 300**2); C_ = 330e-6
print(f'Крок 3. C ≥ {C_h*1e6:.0f} мкФ → {C_*1e6:.0f} мкФ, 450 В; пульсації 100 Гц: {P/(2*np.pi*f*C_*Uo):.1f} В (розмах)')
# Крок 4. Ключі: напруга U_вих + ΔU/2 із запасом; діючий струм транзистора за півперіод
x = np.linspace(0, np.pi, 2001); d_ = 1 - Um*np.sin(x)/Uo; Ivt = np.sqrt(np.trapezoid(d_*(Im*np.sin(x))**2, x)/np.pi)
print(f'Крок 4. Ключі 650 В; I_VT.діюч = {Ivt:.2f} А; при R_DS(on) = 100 мОм втрати провідності {0.1*Ivt**2:.1f} Вт; середній струм діода {P/Uo:.2f} А')
# Крок 5. Смуга контуру напруги за третьою гармонікою 4 %
fcv = 0.04*4*f; print(f'Крок 5. f_к.u = {fcv:.0f} Гц')
''', hidden=False)
nb.code(r'''
# Перевірка усередненою моделлю ngspice (без втрат): номінальна мережа 230 В і мінімальна 90 В
rows = []; fig, ax = plt.subplots(1, 2, figsize=(14, 4))
for U_, col in [(230, BLUE), (90, RED)]:
    t, us, i, uo, gg = pfc_average(8.0, P=500.0, C=330e-6, U=U_, L=350e-6, nT=18); w = tail(t, 0.02, 1); s = (t[w] - t[w][0])*1e3; A = harmonics(t[w], i[w], 50, 40)
    ax[0].plot(s, i[w], color=col, label=f'U = {U_} В'); ax[1].plot(s, uo[w], color=col, label=f'U = {U_} В')
    rows += [(f'{U_} В: амплітуда струму', np.sqrt(2)*500/U_, A[1], 'А'), (f'{U_} В: пульсації виходу', 500/(100*np.pi*330e-6*400), np.ptp(uo[w]), 'В'), (f'{U_} В: третя гармоніка', 4.0, A[3]/A[1]*100, '%')]; print(f'U = {U_} В: λ = {power_factor(t[w], us[w], i[w]):.4f}, THD = {thd(A)*100:.1f} %'.replace('.', ','))
ax[0].set_ylabel('i, А'); ax[1].set_ylabel('$u_{вих}$, В'); [(a_.set_xlabel('t, мс'), a_.legend(loc=l_)) for a_, l_ in zip(ax, ['lower left', 'upper left'])]; plt.tight_layout(); plt.show(); compare(rows)
''')
nb.md(nb.box('note', 'допуск конденсатора', r'''
Номінал 330 мкФ перевищує потрібні 286 мкФ, але електролітичні конденсатори зазвичай мають допуск ±20 %. У найгіршому випадку залишиться 264 мкФ, і час утримання становитиме лише $264\cdot10^{-6}(400^2-300^2)/(2\cdot500) = 18{,}5$ мс. Щоб гарантувати 20 мс, беруть наступний номінал — 390 мкФ (312 мкФ за допуску −20 %).
'''))
nb.problems('керовані та активні випрямлячі', [
    (r'Трифазний керований міст живиться від мережі 400 В і має підтримувати $U_d$ = 300 В за неперервного струму 100 А. Знайти кут керування, активну потужність та коефіцієнт потужності.',
     r'$\cos\alpha = 300/(1{,}35\cdot400) = 300/540{,}2 = 0{,}555$, $\alpha = 56{,}3^\circ$. $P = 300\cdot100 = 30$ кВт. Діючий струм фази $\sqrt{2/3}\cdot100 = 81{,}65$ А, $S = \sqrt3\cdot400\cdot81{,}65 = 56{,}6$ кВА, $\lambda = 30/56{,}6 = 0{,}53$ (те саме дає $0{,}955\cos\alpha$).'),
    (r'ККП 300 Вт живиться від 230 В, $U_{вих}$ = 390 В, $f_к$ = 65 кГц. Знайти індуктивність, за якої найбільші пульсації струму не перевищують 40 % амплітуди струму мережі (втрати не враховувати).',
     r'$I_m = \sqrt2\cdot300/230 = 1{,}845$ А, $\Delta I = 0{,}738$ А. Амплітуда мережі 325 В більша за $U_{вих}/2$ = 195 В, тому діє (5): $L = \dfrac{390}{4\cdot0{,}738\cdot65\cdot10^3} = 2{,}03$ мГн.'),
    (r'Для мостового активного випрямляча $U$ = 230 В, $P$ = 3 кВт, $L$ = 4 мГн знайти кут $\delta$, діючу напругу першої гармоніки $U_{ab}$ і перевірити, чи вистачить $U_{вих}$ = 380 В.',
     r'$I = 3000/230 = 13{,}04$ А, $\omega LI = 314{,}2\cdot0{,}004\cdot13{,}04 = 16{,}4$ В. $\delta = \mathrm{arctg}(16{,}4/230) = 4{,}08^\circ$, $U_{ab} = \sqrt{230^2 + 16{,}4^2} = 230{,}6$ В. Амплітуда 326 В < 380 В, коефіцієнт модуляції 0,858 — вистачає.'),
    (r'ФАПЧ для трифазної мережі ($U_m$ = 325 В) повинна мати $\omega_n = 2\pi\cdot25$ рад/с, $\zeta$ = 0,707. Знайти $K_p$, $K_i$ та час установлення.',
     r'$\omega_n = 157{,}1$ рад/с. $K_p = 2\cdot0{,}707\cdot157{,}1/325 = 0{,}684$ рад/(с·В), $K_i = 157{,}1^2/325 = 75{,}9$ рад/(с²·В). $t_{уст} \approx 4/(0{,}707\cdot157{,}1) = 36$ мс — менше двох періодів мережі.')])
nb.md(r'''
**Порівняння способів випрямлення**

| Схема | $\lambda$ | THD | Рекуперація | Складність | Типова потужність |
|---|---|---|---|---|---|
| Діодний міст + $C$ | 0,5–0,65 | > 100 % | ні | найменша | до 75 Вт |
| Міст + мережевий дросель | 0,7–0,9 | 30–80 % | ні | мала | до сотень ват |
| Тиристорний міст | $0{,}9\cos\alpha$ | 30–48 % | так ($\alpha > 90^\circ$) | мала | від кіловат до мегават |
| ККП граничного режиму | > 0,98 | 5–10 % | ні | середня | 75–300 Вт |
| ККП неперервного режиму | > 0,99 | 3–5 % | ні | середня | 0,3–3 кВт |
| Totem-pole, мостовий активний | > 0,99 | 3–5 % | так | висока | 1–10 кВт |
| Трифазний активний | > 0,99 | 2–5 % | так | висока | від 5 кВт |
''')
nb.finish('керовані, активні випрямлячі та ККП', r'''
- **Тиристорний міст:** $U_d = 0{,}9U\cos\alpha$ (однофазний), $1{,}35U_л\cos\alpha$ (трифазний); $\cos\varphi_1 = \cos\alpha$.
- **Синхронне випрямлення:** вигідне, поки $IR_{DS(on)} < U_{VD}$; критичний момент закривання.
- **Підвищувальний ККП:** $d = 1 - |u|/U_{вих}$, $\Delta I_{max} = U_{вих}/(4Lf_к)$.
- **Вихідний конденсатор:** $\Delta U = P/(\omega CU_{вих})$, $C \ge 2Pt_{утр}/(U_{вих}^2 - U_{min}^2)$.
- **Контур напруги** повільний: $I_3/I_1 \approx f_{к.u}/(4f)$.
- **Граничний режим:** $t_{on} = 2LP/(\eta U^2)$ сталий, частота змінна.
- **Активний випрямляч:** $\underline U = \underline U_{ab} + j\omega L\underline I$. Напівміст: $U_{вих} > 2U_m$, один ключ на шляху струму; міст: $U_{вих} > U_m$, три рівні напруги.
- **Трифазний активний випрямляч:** в осях dq струми сталі; $P = \frac32U_mi_d$, $Q = -\frac32U_mi_q$.
- **ФАПЧ:** $K_p = 2\zeta\omega_n/U_m$, $K_i = \omega_n^2/U_m$.
''')
nb.save()
