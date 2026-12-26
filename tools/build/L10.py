from nbgen import NB

nb = NB('10')
nb.header(['Показники якості випрямленої напруги', 'Однофазні випрямлячі з активним та активно-індуктивним навантаженням',
           'Ємнісний фільтр: кут провідності, пульсації, вибір конденсатора, пусковий струм',
           'Індуктивний та LC-фільтри, струм мережі й коефіцієнт потужності', 'Трифазні випрямлячі, 6- і 12-пульсні схеми',
           'Комутація вентилів та зовнішня характеристика', 'Помножувачі напруги. Приклад проєктування'])
nb.toc([
    (0, 'Призначення випрямляча і показники якості', 'intro'),
    (0, 'Однофазні випрямлячі без фільтра', 'single-phase'),
    (1, 'Однопівперіодна схема: активне навантаження', 'half-wave'),
    (1, 'Активно-індуктивне навантаження і зворотний діод', 'half-rl'),
    (1, '⚙️ PySpice: однопівперіодний випрямляч', 'spice-half'),
    (1, 'Двопівперіодні схеми: середня точка і міст', 'full-wave'),
    (0, 'Ємнісний фільтр', 'c-filter'),
    (1, '⚙️ PySpice: міст із ємнісним фільтром', 'spice-c'),
    (1, '🔬 Вплив ємності та опору мережі', 'demo-c'),
    (1, 'Вибір конденсатора', 'c-choice'),
    (1, 'Пусковий струм і термістор', 'inrush'),
    (0, 'Індуктивний і LC-фільтри', 'lc-filter'),
    (1, '🔬 LC-фільтр: неперервний і переривчастий струм', 'demo-lc'),
    (1, 'Струм мережі та коефіцієнт потужності', 'power-factor'),
    (0, 'Трифазні випрямлячі', 'three-phase'),
    (1, '⚙️ PySpice: трифазний міст', 'spice-3ph'),
    (1, '12-пульсна схема', 'twelve-pulse'),
    (0, 'Комутація вентилів', 'overlap'),
    (0, 'Подвоювач напруги', 'doubler'),
    (0, 'Порівняння схем', 'comparison'),
    (0, 'Приклад проєктування вхідного випрямляча', 'design'),
    (0, '📌 Підсумок лекції', 'summary'),
    (0, '📚 Рекомендована література', 'references'),
])
nb.setup(r'''
# ---------- доповнення для цієї лекції ----------
BLUE, RED, GREEN, ORANGE, VIOLET, GRAY = '#2563eb', '#dc2626', '#16a34a', '#f59e0b', '#7c3aed', '#64748b'

def sin_v(c, name, a, b, Um, f=50, ph=0):
    """Синусоїдна ЕРС Um·sin(2πft + ph°) між вузлами a (+) і b."""
    c.raw_spice += f'V{name} {a} {b} SIN(0 {Um} {f} 0 0 {ph})\n'

def compare(rows, w=36):
    """Таблиця «формула / ngspice / похибка»; рядок: (назва, теорія, модель, одиниця)."""
    print(f'{"Величина":<{w}s}{"формула":>11s}{"ngspice":>11s}{"похибка":>10s}')
    for name, th, sp, unit in rows:
        print(f'{name:<{w}s}' + f'{th:11.4g}{sp:11.4g}{(sp - th)/th*100:9.1f}%  {unit}'.replace('.', ','))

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

def diode_bridge(c, a='a', b='b', p='p', n='n', model='D_IDEAL'):
    """Однофазний міст: VD1 a→p, VD2 b→p, VD3 n→a, VD4 n→b (відкриті парами 1–4 і 2–3)."""
    for i, (x, y) in enumerate([(a, p), (b, p), (n, a), (n, b)], 1): c.D(i, x, y, model=model)
''')

# ------------------------------------------------------------------ 1
nb.md(r'''
---

# Призначення випрямляча і показники якості <a class="anchor" id="intro"></a>

''' + nb.goals([
    'Пояснювати роботу одно- та трифазних діодних випрямлячів за часовими діаграмами',
    'Виводити середні та діючі значення напруг і струмів, визначати навантаження на діоди',
    'Розраховувати ємнісний, індуктивний та LC-фільтри, оцінювати пусковий струм',
    'Обчислювати гармоніки струму мережі, коефіцієнт гармонік і коефіцієнт потужності',
    'Враховувати комутацію вентилів та обирати схему випрямляча під задані вимоги']) + '\n' + nb.concepts([
    ('Випрямляч (rectifier)', 'Перетворювач змінної напруги на постійну; некерований будують на діодах'),
    ('Пульсність $m$', 'Кількість однакових пульсацій випрямленої напруги за період мережі'),
    ('Коефіцієнт пульсацій $K_п$', 'Відношення амплітуди першої гармоніки пульсацій до середнього значення напруги'),
    ('Кут провідності', 'Частина періоду (у градусах), протягом якої вентиль проводить струм'),
    ('Кут комутації $\\mu$', 'Інтервал, на якому струм переходить з одного вентиля на інший і відкриті обидва'),
    ('Коефіцієнт потужності $\\lambda$', 'Відношення активної потужності до повної: $\\lambda = P/S$')]))
nb.md(r'''
Більшість споживачів живиться від мережі змінної напруги 50 Гц, а перетворювачам потрібна постійна напруга. Тому перший каскад зарядного пристрою, блока живлення світлодіодів чи частотно-регульованого привода — випрямляч. Діод сам «вирішує», коли відкритися: він проводить, коли його анод стає додатнішим за катод, і закривається, коли струм через нього спадає до нуля. Керувати такою схемою неможливо, зате вона проста, дешева й надійна.

**Позначення.** Напруга вторинної обмотки (або мережі) $u_2 = U_m\sin\theta$, де $\theta = \omega t$, $U_m = \sqrt2\,U_2$. Випрямлену напругу позначаємо $u_d$, її середнє значення — $U_d$ (це вихідна напруга випрямляча), струм навантаження — $I_d$.

**Середнє значення $m$-пульсної напруги.** Якщо випрямлена напруга складається з $m$ однакових «верхівок» синусоїди за період, кожна з них займає кут $2\pi/m$ симетрично навколо максимуму:

$$U_d = \frac{m}{2\pi}\int_{-\pi/m}^{\pi/m} U_m\cos\theta\,d\theta = U_m\,\frac{m}{\pi}\sin\frac{\pi}{m}. \qquad (1)$$

Розкладання тієї самої кривої в ряд Фур'є дає гармоніки лише з номерами $km$ ($k = 1, 2, \dots$) і відносними амплітудами

$$\frac{U_{km}}{U_d} = \frac{2}{(km)^2 - 1}, \qquad\text{звідки}\qquad K_п = \frac{2}{m^2 - 1}. \qquad (2)$$

**Як це отримано.** Коефіцієнт косинус-гармоніки $a_k = \dfrac{m}{\pi}\displaystyle\int_{-\pi/m}^{\pi/m}U_m\cos\theta\cos(km\theta)\,d\theta$. Добуток косинусів перетворюємо на суму, інтегруємо й беремо до уваги, що $\sin(k\pi \pm \pi/m) = \pm(-1)^k\sin(\pi/m)$. Дужка $\dfrac{1}{km+1} - \dfrac{1}{km-1} = -\dfrac{2}{(km)^2-1}$ і дає формулу (2).

| $m$ | Приклад схеми | $U_d/U_m$ | $K_п$ | Частота пульсацій (мережа 50 Гц) |
|---|---|---|---|---|
| 1 | однопівперіодна (окремий випадок, розглянуто нижче) | 0,318 | 1,57 | 50 Гц |
| 2 | міст, схема із середньою точкою | 0,637 | 0,667 | 100 Гц |
| 3 | трифазна однопівперіодна | 0,827 | 0,25 | 150 Гц |
| 6 | трифазний міст | 0,955 | 0,057 | 300 Гц |
| 12 | два трифазні мости зі зсувом 30° | 0,989 | 0,014 | 600 Гц |

Що більша пульсність, то ближча напруга до постійної і то вища частота пульсацій. Обидва чинники зменшують розміри фільтра.
''')
nb.code(r'''
# Випрямлена напруга для різної пульсності
def ud_ideal(theta, m):
    if m == 1: return np.maximum(np.sin(theta), 0)
    x = (theta + np.pi/m) % (2*np.pi/m) - np.pi/m
    return np.cos(x)

th = np.linspace(0, 2*np.pi, 2401)
fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw=dict(width_ratios=[1.3, 1]))
for m, col in [(1, GRAY), (2, BLUE), (3, GREEN), (6, RED)]:
    axes[0].plot(np.degrees(th), ud_ideal(th, m), color=col, label=f'm = {m}')
axes[0].set_xlabel('θ, град'); axes[0].set_ylabel('$u_d/U_m$'); axes[0].set_xticks(range(0, 361, 60))
axes[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=4); axes[0].set_title('Форма випрямленої напруги')
ms = [2, 3, 6, 12]; x = np.arange(len(ms))
num = []
for m in ms:
    u = ud_ideal(th[:-1], m); A = 2*np.abs(np.fft.rfft(u))/len(u); num.append(A[m]/(A[0]/2))
axes[1].bar(x - 0.2, [2/(m*m - 1) for m in ms], 0.4, color=BLUE, label='формула (2)')
axes[1].bar(x + 0.2, num, 0.4, color=ORANGE, label='чисельно (ШПФ)')
for xi, v in zip(x, num): axes[1].text(xi, v + 0.012, f'{v:.3f}'.replace('.', ','), ha='center')
axes[1].set_xticks(x, [f'm = {m}' for m in ms]); axes[1].set_ylabel('$K_п$'); axes[1].set_ylim(0, 0.75); axes[1].legend(); axes[1].set_title('Коефіцієнт пульсацій')
plt.tight_layout(); plt.show()
''')

# ------------------------------------------------------------------ 2
nb.md(r'''
---

# Однофазні випрямлячі без фільтра <a class="anchor" id="single-phase"></a>

## Однопівперіодна схема: активне навантаження <a class="anchor" id="half-wave"></a>

Один діод увімкнено послідовно з навантаженням. Він відкритий протягом додатного півперіоду, тому струм $i_d = u_2/R_н$ при $0 < \theta < \pi$ і дорівнює нулю решту часу. Середні та діючі значення:

$$U_d = \frac{1}{2\pi}\int_0^{\pi}U_m\sin\theta\,d\theta = \frac{U_m}{\pi} = 0{,}45\,U_2, \qquad
U_{d.діюч} = \sqrt{\frac{1}{2\pi}\int_0^{\pi}U_m^2\sin^2\theta\,d\theta} = \frac{U_m}{2}.$$

Діод проводить увесь струм навантаження: $I_{VD.сер} = I_d$, а у від'ємний півперіод на ньому повна амплітуда мережі: $U_{зв.max} = U_m = \pi U_d \approx 3{,}14\,U_d$.

Головна вада схеми — **постійна складова струму вторинної обмотки**: струм тече лише в один бік, осердя трансформатора підмагнічується, тому його доводиться брати значно більшим. Однопівперіодну схему застосовують для потужностей до кількох ват.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        # (а) активне навантаження
        el(d, elm.SourceSin, (0, 0), (0, 3), '$u_2$'); el(d, elm.Diode, (0, 3), (3.5, 3), 'VD1')
        el(d, elm.Resistor, (3.5, 3), (3.5, 0), '$R_н$', 'bottom'); wire(d, (0, 0), (3.5, 0))
        d.add(elm.Arrow().endpoints((2.7, 2.5), (2.7, 1.0)).color(BLUE)); text(d, 2.3, 1.75, '$i_d$', color=BLUE)
        text(d, 1.8, -0.9, '(а) активне навантаження')
        # (б) RL-навантаження
        el(d, elm.SourceSin, (7, 0), (7, 4), '$u_2$'); el(d, elm.Diode, (7, 4), (10.5, 4), 'VD1')
        el(d, elm.Inductor, (10.5, 4), (10.5, 2), '$L_н$', 'bottom'); el(d, elm.Resistor, (10.5, 2), (10.5, 0), '$R_н$', 'bottom')
        wire(d, (7, 0), (10.5, 0)); text(d, 9, -0.9, '(б) RL-навантаження')
        # (в) зворотний діод
        el(d, elm.SourceSin, (14, 0), (14, 4), '$u_2$'); el(d, elm.Diode, (14, 4), (17, 4), 'VD1')
        el(d, elm.Diode, (17, 0), (17, 4), 'VD0'); wire(d, (17, 4), (19.5, 4))
        el(d, elm.Inductor, (19.5, 4), (19.5, 2), '$L_н$', 'bottom'); el(d, elm.Resistor, (19.5, 2), (19.5, 0), '$R_н$', 'bottom')
        wire(d, (14, 0), (19.5, 0)); dots(d, (17, 0), (17, 4)); text(d, 17, -0.9, '(в) зі зворотним діодом VD0')
''')
nb.md(r'''
## Активно-індуктивне навантаження і зворотний діод <a class="anchor" id="half-rl"></a>

Обмотка двигуна, реле чи електромагніта — це послідовне з'єднання $R_н$ і $L_н$. Поки діод відкритий,

$$L_н\frac{di}{dt} + R_н i = U_m\sin\omega t, \qquad i(0) = 0.$$

Розв'язок складається з вимушеної синусоїди та вільної експоненти. З позначеннями $Z = \sqrt{R_н^2 + (\omega L_н)^2}$, $\varphi = \mathrm{arctg}(\omega L_н/R_н)$:

$$i(\theta) = \frac{U_m}{Z}\left[\sin(\theta - \varphi) + \sin\varphi\,e^{-\theta/\mathrm{tg}\varphi}\right]. \qquad (3)$$

Коли напруга мережі змінює знак ($\theta = \pi$), струм ще не нульовий: дросель віддає запасену енергію, і діод лишається відкритим до кута $\beta > \pi$, де $i(\beta) = 0$. На інтервалі $\pi\dots\beta$ до навантаження прикладено **від'ємну** напругу, і середня напруга зменшується:

$$U_d = \frac{1}{2\pi}\int_0^{\beta}U_m\sin\theta\,d\theta = \frac{U_m}{2\pi}(1 - \cos\beta).$$

Середня напруга на дроселі за період нульова, тому завжди $I_d = U_d/R_н$. Рівняння $i(\beta) = 0$ трансцендентне, його розв'язують чисельно.

**Зворотний діод** VD0 (схема «в») усуває цей недолік. Щойно $u_2$ стає від'ємною, відкривається VD0, до VD1 прикладається зворотна напруга, а струм дроселя замикається через VD0 і навантаження. Напруга на навантаженні при цьому близька до нуля, а не від'ємна, тож $U_d = U_m/\pi$ — як при активному навантаженні. Якщо стала часу $L_н/R_н$ велика порівняно з періодом, струм навантаження неперервний і майже сталий.
''')
nb.md(r'''
### ⚙️ PySpice: однопівперіодний випрямляч <a class="anchor" id="spice-half"></a>

Моделюємо три схеми з однаковим джерелом $U_2$ = 24 В, 50 Гц і навантаженням $R_н$ = 10 Ом, $L_н$ = 50 мГн. Моделі діодів майже ідеальні (спад близько 10 мВ), тому результат можна порівнювати безпосередньо з формулами.
''')
nb.code(r'''
from scipy.optimize import brentq

def half_wave(L=0, freewheel=False, U2=24, R=10.0):
    c = Circuit('half-wave'); c.include(lib('power')); sin_v(c, 's', 'a', '0', np.sqrt(2)*U2)
    c.D(1, 'a', 'k', model='D_IDEAL')
    if freewheel: c.D(0, c.gnd, 'k', model='D_IDEAL')
    if L: c.L(1, 'k', 'm', L); c.V('i', 'm', 'r', 0)
    else: c.V('i', 'k', 'r', 0)
    c.R('L', 'r', c.gnd, R); c.R('sn', 'k', c.gnd, 2e3)
    an = tran_checked(c, 0.2, 5e-5); t = np.array(an.time); w = tail(t, 0.02, 2)
    return (t[w] - t[w][0])*1e3, np.array(an['k'])[w], np.array(an.branches['vi'])[w], np.array(an['a'])[w]

def beta_angle(R, wL):
    phi = np.arctan2(wL, R)
    return brentq(lambda b: np.sin(b - phi) + np.sin(phi)*np.exp(-b/np.tan(phi)), np.pi + 1e-6, 2*np.pi - 1e-6)

Um_h = np.sqrt(2)*24
cases_h = [('(а) R', half_wave()), ('(б) RL', half_wave(50e-3)), ('(в) RL + VD0', half_wave(50e-3, True))]
fig, axes = plt.subplots(2, 3, figsize=(15, 5.6), sharex=True, sharey='row')
for k, (ttl, (t, u, i, us)) in enumerate(cases_h):
    axes[0, k].plot(t, us, color=GRAY, ls='--', lw=1.3, label='$u_2$'); axes[0, k].plot(t, u, color=BLUE, label='$u_d$')
    axes[0, k].axhline(avg(t, u), color=GREEN, ls=':', label='$U_d$'); axes[0, k].set_title(ttl); axes[1, k].plot(t, i, color=RED, label='$i_d$')
    axes[1, k].set_xlabel('t, мс'); axes[0, k].legend(loc='lower left', ncol=3, fontsize=9); axes[1, k].legend(loc='upper right', fontsize=9)
axes[0, 0].set_ylabel('u, В'); axes[1, 0].set_ylabel('i, А'); axes[0, 0].set_ylim(-52, 38)
plt.tight_layout(); plt.show()
beta_h = beta_angle(10, 100*np.pi*50e-3)
print(f'Кут закриття діода у схемі (б): β = {np.degrees(beta_h):.1f}°')
U_ = [avg(t, u) for _, (t, u, i, us) in cases_h]
compare([('(а) U_d = U_m/π', Um_h/np.pi, U_[0], 'В'), ('(а) діюче U_m/2', Um_h/2, rms(cases_h[0][1][0], cases_h[0][1][1]), 'В'),
         ('(б) U_d = U_m(1−cosβ)/2π', Um_h*(1 - np.cos(beta_h))/(2*np.pi), U_[1], 'В'), ('(в) U_d = U_m/π', Um_h/np.pi, U_[2], 'В'),
         ('(в) I_d = U_d/R_н', Um_h/np.pi/10, avg(cases_h[2][1][0], cases_h[2][1][2]), 'А')])
''')
nb.md(nb.box('mistake', 'діод «закривається при нулі напруги»', r'''
Діод закривається не тоді, коли змінює знак напруга джерела, а коли до нуля спадає **його струм**. При активному навантаженні ці моменти збігаються, при індуктивному — ні. Те саме стосується тиристора: на цьому помиляються, коли оцінюють робочий діапазон кута керування (Лекція 11).
'''))
nb.md(r'''
## Двопівперіодні схеми: середня точка і міст <a class="anchor" id="full-wave"></a>

Обидві схеми використовують обидва півперіоди мережі, тому $m = 2$:

$$U_d = \frac{2U_m}{\pi} = 0{,}9\,U_2, \qquad U_{d.діюч} = U_2, \qquad K_п = \frac{2}{3}.$$

**Схема із середньою точкою.** Дві однакові півобмотки дають напруги, зсунуті на 180°. У кожному півперіоді працює одна півобмотка й один діод. Закритий діод бачить різницю потенціалів **обох** півобмоток: $U_{зв.max} = 2U_m$.

**Мостова схема (схема Греца).** Струм у кожному півперіоді тече через два послідовні діоди, навантажені лише на $U_m$. Обмотка одна й використовується повністю, а середній струм кожного діода — $I_d/2$.

Втрати провідності $P_{VD} = N\,(U_0 I_d + \dots)$ пропорційні кількості діодів $N$ на шляху струму: $N = 1$ для середньої точки та $N = 2$ для мосту. Тому за малої вихідної напруги (5–12 В) вигідна середня точка, а за мережевої — міст.
''')
nb.code(r'''
def draw_bridge(d, x=0, active=None, src='$u_2$', load=True, names=True):
    """Міст «двома стійками». active: 'p' або 'n' — виділити шлях струму в додатний / від'ємний півперіод."""
    on = {'p': (1, 4), 'n': (2, 3)}.get(active, (1, 2, 3, 4))
    col = lambda k: RED if (active and k in on) else ('#cbd5e1' if active else 'black')
    a, b = x + 2.6, x + 4.6
    el(d, elm.SourceSin, (x, 2.0), (x, 4.0), src)
    wire(d, (x, 4.0), (a, 4.0)); wire(d, (x, 2.0), (b, 2.0))
    wire(d, (a, 1.8), (a, 4.0)); wire(d, (b, 2.0), (b, 4.0))
    for k, p, q in [(1, (a, 4.0), (a, 6)), (2, (b, 4.0), (b, 6)), (3, (a, 0), (a, 1.8)), (4, (b, 0), (b, 2.0))]:
        e = elm.Diode().endpoints(p, q).color(col(k))
        d.add(e.label(f'VD{k}', loc='top' if k in (1, 3) else 'bottom', fontsize=11) if names else e)
    dots(d, (a, 4.0), (b, 2.0), (b, 6), (b, 0))
    xr = x + 7.4 if load else b
    wire(d, (a, 6), (xr, 6)); wire(d, (a, 0), (xr, 0))
    if load: el(d, elm.Resistor, (xr, 6), (xr, 0), '$R_н$', 'bottom')
    return a, b, xr

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        # середня точка
        tr = d.add(elm.Transformer(t1=5, t2=8).at((0, 5)).anchor('p1'))
        (sx, sy1), (_, sy2) = tr.s1, tr.s2; (px, py1), (_, py2) = tr.p1, tr.p2; ym = (sy1 + sy2)/2
        wire(d, (px, py1), (px - 1.6, py1)); wire(d, (px, py2), (px - 1.6, py2))
        el(d, elm.SourceSin, (px - 1.6, py2), (px - 1.6, py1), '$u_1$')
        wire(d, (sx, sy1), (sx, sy1 + 0.6), (sx + 0.8, sy1 + 0.6)); wire(d, (sx, sy2), (sx, sy2 - 0.6), (sx + 0.8, sy2 - 0.6))
        el(d, elm.Diode, (sx + 0.8, sy1 + 0.6), (sx + 3.6, sy1 + 0.6), 'VD1'); el(d, elm.Diode, (sx + 0.8, sy2 - 0.6), (sx + 3.6, sy2 - 0.6), 'VD2', 'bottom')
        wire(d, (sx + 3.6, sy2 - 0.6), (sx + 3.6, sy1 + 0.6)); wire(d, (sx + 3.6, sy1 + 0.6), (sx + 5, sy1 + 0.6))
        wire(d, (sx, ym), (sx + 3.4, ym)); wire(d, (sx + 3.4, ym), (sx + 5, ym))      # перетин проводів без крапки — з'єднання немає
        el(d, elm.Resistor, (sx + 5, sy1 + 0.6), (sx + 5, ym), '$R_н$', 'bottom'); dots(d, (sx + 3.6, sy1 + 0.6), (sx, ym))
        text(d, sx + 1.2, sy1 - 0.55, "$u_2$"); text(d, sx + 1.2, sy2 + 0.55, "$u_2$")
        dots(d, (sx + 0.32, sy1 - 0.15), (sx + 0.32, ym - 0.35), (px - 0.32, py1 - 0.15))
        text(d, sx + 1.2, sy2 - 2.0, '(а) середня точка')
        draw_bridge(d, 10, load=True); text(d, 14, -0.9, '(б) міст')
''')
nb.code(r'''
# Шлях струму в мосту: додатний і від'ємний півперіоди (червоні — відкриті діоди, сірі — закриті)
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        for x, act, ttl, sg in [(0, 'p', '$0 < θ < π$: струм через VD1, $R_н$, VD4', ('+', '–')), (12, 'n', '$π < θ < 2π$: струм через VD2, $R_н$, VD3', ('–', '+'))]:
            a, b, xr = draw_bridge(d, x, act)
            d.add(elm.Arrow().endpoints((xr - 0.7, 4.3), (xr - 0.7, 1.7)).color(RED)); text(d, xr - 1.15, 3, '$i_d$', color=RED)
            text(d, x + 0.45, 4.35, sg[0], fontsize=14); text(d, x + 0.45, 1.65, sg[1], fontsize=14); text(d, x + 3.8, -0.9, ttl)
''')
nb.md(r'''
**Приклад 1.** Міст живить нагрівач $R_н$ = 12 Ом від обмотки $U_2$ = 48 В. Знайти режим навантаження і вимоги до діодів.

- **Крок 1.** $U_d = 0{,}9\cdot48 = 43{,}2$ В, $I_d = 43{,}2/12 = 3{,}6$ А.
- **Крок 2.** Середній струм діода $I_d/2 = 1{,}8$ А, діючий — $I_{d.діюч}/\sqrt2 = (48/12)/\sqrt2 = 2{,}83$ А.
- **Крок 3.** Зворотна напруга $U_m = \sqrt2\cdot48 = 67{,}9$ В. З урахуванням перенапруг мережі та запасу ≥ 2 обираємо діоди класу 200 В, 3 А і вище.
- **Крок 4.** Потужність навантаження рахуємо за **діючим** значенням: $P = 48^2/12 = 192$ Вт, а не $U_dI_d = 155{,}5$ Вт. Різницю 36,5 Вт створюють пульсації.
''')
nb.questions('однофазні випрямлячі', [
    ('Чому в однопівперіодній схемі з RL-навантаженням середня напруга менша, ніж з активним?', 'Дросель підтримує струм після переходу напруги мережі через нуль. Діод залишається відкритим, і до навантаження прикладається частина від\'ємного півперіоду.'),
    ('Порівняйте зворотну напругу діодів у схемі із середньою точкою і в мості за однакової $U_d$.', 'У схемі із середньою точкою — $2U_m = \\pi U_d$, у мості — $U_m = \\pi U_d/2$, тобто вдвічі менша.'),
    ('Яку схему обрати для виходу 5 В, 20 А і чому?', 'Середню точку: на шляху струму один діод замість двох. За спаду 0,5 В на діоді міст втрачав би 20 Вт, а середня точка — 10 Вт.'),
    ('Чому частота пульсацій мосту 100 Гц, а не 50 Гц?', 'Обидва півперіоди дають однакові додатні «верхівки», тому крива $u_d$ повторюється двічі за період мережі.')])

# ------------------------------------------------------------------ 3
nb.md(r'''
---

# Ємнісний фільтр <a class="anchor" id="c-filter"></a>

Конденсатор великої ємності, увімкнений паралельно навантаженню, заряджається майже до амплітуди мережі й живить навантаження між верхівками напруги. Період роботи (для мосту — пів періоду мережі) поділяється на два інтервали:

1. **Заряд** ($\theta_{вкл} < \theta < \theta_{викл}$): миттєва напруга мережі стала вищою за напругу конденсатора, діоди відкриті, $u_d = U_m\sin\theta$. Струм моста дорівнює $i = \omega C\,U_m\cos\theta + \dfrac{U_m}{R_н}\sin\theta$.
2. **Розряд**: діоди закриті, $u_d$ спадає за експонентою зі сталою часу $R_нC$.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        a, b, xr = draw_bridge(d, 0, load=False)
        wire(d, (xr, 6), (10, 6)); wire(d, (xr, 0), (10, 0))
        el(d, elm.Capacitor, (7.6, 6), (7.6, 0), '$C$', 'bottom'); el(d, elm.Resistor, (10, 6), (10, 0), '$R_н$', 'bottom'); dots(d, (7.6, 6), (7.6, 0))
        d.add(elm.Arrow().endpoints((5.4, 6.35), (6.6, 6.35)).color(RED)); text(d, 6, 6.7, '$i$', color=RED); text(d, 5, -0.9, '(а) міст із ємнісним фільтром')
        # еквівалентні схеми
        for x0, ttl, on in [(13.5, '(б) заряд: $u_d = |u_2|$', True), (20.5, '(в) розряд: $u_d$ — експонента', False)]:
            wire(d, (x0, 0), (x0 + 4.6, 0)); wire(d, (x0 + 2.2, 5), (x0 + 4.6, 5))
            if on: el(d, elm.SourceSin, (x0, 0), (x0, 5), '$|u_2|$'); wire(d, (x0, 5), (x0 + 2.2, 5))
            else:
                el(d, elm.SourceSin, (x0, 0), (x0, 5), '$|u_2|$'); el(d, elm.Switch, (x0, 5), (x0 + 2.2, 5))
            el(d, elm.Capacitor, (x0 + 2.2, 5), (x0 + 2.2, 0), '$C$', 'bottom'); el(d, elm.Resistor, (x0 + 4.6, 5), (x0 + 4.6, 0), '$R_н$', 'bottom')
            dots(d, (x0 + 2.2, 5), (x0 + 2.2, 0)); text(d, x0 + 2.3, -0.9, ttl)
''')
nb.md(r'''
**Точний розрахунок** (ідеальні діоди, нульовий опір мережі). Діоди закриваються, коли їхній струм спадає до нуля: $\omega C\cos\theta + \sin\theta/R_н = 0$, звідки

$$\theta_{викл} = \pi - \mathrm{arctg}(\omega R_нC). \qquad (4)$$

Далі напруга спадає і зустрічається з наступною півхвилею в точці $\pi + \theta_{вкл}$:

$$\sin\theta_{викл}\;e^{-(\pi + \theta_{вкл} - \theta_{викл})/(\omega R_нC)} = \sin\theta_{вкл}. \qquad (5)$$

Рівняння (5) розв'язують чисельно. Розмах пульсацій $\Delta U = U_m(1 - \sin\theta_{вкл})$, середня напруга — інтеграл обох ділянок.

**Наближений розрахунок.** Коли $\omega R_нC \gg 1$, розряд майже лінійний і триває трохи менше ніж пів періоду, тому

$$\Delta U \approx \frac{I_d}{2fC}, \qquad U_d \approx U_m - \frac{\Delta U}{2}, \qquad (6)$$

а кут, за якого відкриваються діоди (рахуючи від максимуму), знаходимо з $U_m\cos\theta_з = U_m - \Delta U$. Оскільки $\cos\theta_з \approx 1 - \theta_з^2/2$,

$$\theta_з \approx \sqrt{\frac{2\Delta U}{U_m}}. \qquad (7)$$

**Імпульс струму.** За короткий час $\theta_з/\omega$ діоди мають передати весь заряд, який навантаження забирає за пів періоду. На початку імпульсу струм стрибком досягає

$$i_{max} \approx \omega C\,U_m\sin\theta_з + I_d \approx I_d\left(1 + \pi\sqrt{\frac{2U_m}{\Delta U}}\right). \qquad (8)$$

Друга форма випливає з (6) і (7): $\omega C U_m\theta_з = 2\pi f\cdot\dfrac{I_d}{2f\Delta U}\,U_m\sqrt{\dfrac{2\Delta U}{U_m}} = \pi I_d\sqrt{\dfrac{2U_m}{\Delta U}}$. **Що менші пульсації, то коротший і вищий імпульс струму.** Для $\Delta U/U_m = 5\,\%$ пік сягає приблизно $20I_d$. У реальній мережі його обмежують індуктивність проводів та опір обмоток, але струм залишається імпульсним.
''')
nb.md(r'''
### ⚙️ PySpice: міст із ємнісним фільтром <a class="anchor" id="spice-c"></a>

$U_2$ = 24 В, $R_н$ = 15 Ом, $C$ = 2200 мкФ. Порівнюємо три способи: точний розрахунок за (4)–(5), наближені формули (6)–(8) та ngspice з опором кола заряду 5 мОм.
''')
nb.code(r'''
def c_filter_exact(Um, R, C, f=50):
    """Точний усталений режим мосту з ємнісним фільтром: (θвкл, θвикл, U_d, ΔU, i_max)."""
    k = 2*np.pi*f*R*C; off = np.pi - np.arctan(k)
    on = brentq(lambda x: np.sin(off)*np.exp(-(np.pi + x - off)/k) - np.sin(x), 0, np.pi/2)
    Ud = Um/np.pi*(np.cos(on) - np.cos(off) + k*(np.sin(off) - np.sin(on)))
    return on, off, Ud, Um*(1 - np.sin(on)), Um*(2*np.pi*f*C*np.cos(on) + np.sin(on)/R)

def bridge_c(U2=24, R=15.0, C=2200e-6, rs=5e-3, Ls=0, nT=8, model='D_IDEAL'):
    Um = np.sqrt(2)*U2
    c = Circuit('bridge C'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 's1', 0)
    if Ls: c.L('s', 's1', 's2', Ls); c.R('p', 's1', 's2', 200*2*np.pi*50*Ls + 5); c.R('s', 's2', 'a', rs)
    else: c.R('s', 's1', 'a', rs)
    diode_bridge(c, n='0', model=model); c.R('b', 'b', '0', 1e6)
    c.C(1, 'p', '0', C, initial_condition=0.93*Um); c.R('L', 'p', '0', R)
    an = tran_checked(c, nT*0.02, 2e-5); t = np.array(an.time); w = tail(t, 0.02, 1)
    g = lambda n: np.array(an[n])[w]
    return dict(t=(t[w] - t[w][0]), ud=g('p'), us=g('s') - g('b'), i=np.array(an.branches['vi'])[w])

Um_c = np.sqrt(2)*24
on_c, off_c, Ud_c, dU_c, ipk_c = c_filter_exact(Um_c, 15, 2200e-6)
w1 = bridge_c()
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(w1['t']*1e3, np.abs(w1['us']), color=GRAY, ls='--', lw=1.3, label='$|u_2|$'); axes[0].plot(w1['t']*1e3, w1['ud'], color=BLUE, label='$u_d$')
axes[0].set_ylabel('u, В'); axes[0].legend(loc='lower right'); axes[0].set_title('Міст із ємнісним фільтром (ngspice)')
axes[1].plot(w1['t']*1e3, w1['i'], color=RED, label='$i$ (струм мережі)'); axes[1].axhline(Ud_c/15, color=GREEN, ls='--', label='$I_d$')
axes[1].set_ylabel('i, А'); axes[1].set_xlabel('t, мс'); axes[1].legend(loc='upper right'); plt.tight_layout(); plt.show()
Id_a = Um_c/15; dUa = Id_a/(100*2200e-6); Uda = Um_c - dUa/2
ud_sp, dU_sp, ip_sp = avg(w1['t'], w1['ud']), np.ptp(w1['ud']), np.max(np.abs(w1['i']))
print('Точний розрахунок (4)–(5) і модель:')
compare([('середня напруга U_d', Ud_c, ud_sp, 'В'), ('розмах пульсацій ΔU', dU_c, dU_sp, 'В'), ('пік струму i_max', ipk_c, ip_sp, 'А')])
print(f'\nНаближено за (6)–(8): U_d ≈ {Uda:.1f} В, ΔU ≈ {dUa:.1f} В (завищено, бо не враховано тривалість заряду), '
      f'i_max ≈ {Id_a*(1 + np.pi*np.sqrt(2*Um_c/dUa)):.0f} А')
print(f'Кут провідності діодів: {np.degrees(off_c - on_c):.0f}° з 180°')
''')
nb.md(r'''
### 🔬 Вплив ємності та опору мережі <a class="anchor" id="demo-c"></a>

Збільшуйте $C$: пульсації зменшуються, але імпульси струму коротшають, коефіцієнт потужності погіршується. Опір кола заряду $r_s$ (мережа, обмотки, діоди), навпаки, розтягує імпульс і знижує вихідну напругу.
''')
nb.code(r'''
def demo_c(C_uF=2200, rs=0.1, R=15.0):
    q = bridge_c(R=R, C=C_uF*1e-6, rs=rs, nT=12 if rs < 1 else 20)
    t, i = q['t'], q['i']; A = harmonics(t, i, 50, 40); Irms = rms(t, i)
    P = avg(t, q['us']*i); lam = P/(rms(t, q['us'])*Irms)
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.2), gridspec_kw=dict(width_ratios=[1, 1, 0.9]))
    ax[0].plot(t*1e3, np.abs(q['us']), color=GRAY, ls='--', lw=1.2, label='$|u_2|$'); ax[0].plot(t*1e3, q['ud'], color=BLUE, label='$u_d$')
    ax[0].set_ylim(0, 40); ax[0].set_ylabel('u, В'); ax[0].set_xlabel('t, мс'); ax[0].legend(loc='lower right')
    ax[1].plot(t*1e3, i, color=RED); ax[1].set_ylabel('$i$, А'); ax[1].set_xlabel('t, мс'); ax[1].set_title('Струм мережі')
    n = np.arange(1, 26, 2); ax[2].bar(n, A[n]/A[1]*100, 1.2, color=VIOLET); ax[2].set_xlabel('номер гармоніки'); ax[2].set_ylabel('% першої'); ax[2].set_xticks(n)
    plt.tight_layout(); plt.show()
    print(f"U_d = {avg(t, q['ud']):.1f} В, ΔU = {np.ptp(q['ud']):.2f} В, пік струму {np.max(np.abs(i)):.1f} А, діючий {Irms:.2f} А, THD = {thd(A)*100:.0f} %, λ = {lam:.2f}")

interact(demo_c, C_uF=widgets.SelectionSlider(options=[220, 470, 1000, 2200, 4700, 10000], value=2200, description='C, мкФ', continuous_update=False),
         rs=widgets.SelectionSlider(options=[0.02, 0.05, 0.1, 0.3, 1.0], value=0.1, description='$r_s$, Ом', continuous_update=False),
         R=widgets.FloatSlider(min=5, max=60, step=5, value=15, description='$R_н$, Ом', continuous_update=False));
''')
nb.md(r'''
## Вибір конденсатора <a class="anchor" id="c-choice"></a>

1. **Ємність** визначають за допустимим розмахом пульсацій або за мінімальною напругою, яку терпить наступний перетворювач. Імпульсний перетворювач споживає **сталу потужність** $P$, тож зручніше записати баланс енергії. За час розряду $T/2 - t_з$ напруга падає від $U_m$ до $U_{min}$:

$$C \ge \frac{2P\left(\dfrac{1}{2f} - t_з\right)}{U_m^2 - U_{min}^2}, \qquad t_з = \frac{1}{2\pi f}\arccos\frac{U_{min}}{U_m}. \qquad (9)$$

2. **Напруга** — максимум мережі (+10 %) із запасом: для 230 В це $\sqrt2\cdot253 = 358$ В, тому беруть 400 або 450 В.
3. **Струм пульсацій.** Через конденсатор тече змінна складова струму моста: $I_{C.діюч} = \sqrt{I_{моста.діюч}^2 - I_d^2}$, типово (1,5–2,5)$I_d$. На еквівалентному послідовному опорі виділяється $P_C = I_{C.діюч}^2R_{ESR}$, і конденсатор гріється.
4. **Ресурс.** Для електролітичних конденсаторів діє емпіричне правило: зниження температури на 10 °C подвоює ресурс, $L = L_0\cdot2^{(T_0 - T)/10}$. Конденсатор 2000 год / 105 °C при 65 °C служитиме близько $2000\cdot2^4 = 32\,000$ год (3,7 року безперервної роботи).
''')
nb.md(r'''
## Пусковий струм і термістор <a class="anchor" id="inrush"></a>

У момент увімкнення конденсатор розряджений, тобто для мережі це майже коротке замикання. Найгірший випадок — увімкнення на максимумі напруги:

$$I_{пуск} = \frac{U_m}{R_\Sigma}, \qquad R_\Sigma = r_{мережі} + 2r_{VD} + R_{ESR}. \qquad (10)$$

За $R_\Sigma$ = 1 Ом у мережі 230 В це 325 А. Такий імпульс вибиває автомати, зварює контакти реле, руйнує діоди. Для діодів критичний інтеграл $\int i^2dt$: його порівнюють із паспортним $I^2t$. Якщо заряд відбувається швидко порівняно з чвертю періоду (малий $R_\Sigma C$), струм експоненційний, і

$$\int i^2dt \approx \frac{CU_m^2}{2R_\Sigma}. \qquad (11)$$

**Термістор з від'ємним ТКО** (NTC) холодним має опір 5–20 Ом, а від робочого струму нагрівається, і його опір падає до десятих часток ома:

$$R_{NTC}(T) = R_{25}\,\exp\!\left[B\left(\frac1T - \frac1{298}\right)\right].$$

Ціна рішення — нагрів 1–3 Вт і відсутність захисту при швидкому повторному ввімкненні, коли термістор ще гарячий. Понад 200–300 Вт застосовують звичайний резистор, який після заряду шунтує реле або тиристор.
''')
nb.code(r'''
def inrush(Rlim, Rs=0.5, C=220e-6, U=230, ph=90):
    Um = np.sqrt(2)*U
    c = Circuit('inrush'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um, ph=ph); c.V('i', 's', 's1', 0); c.R('s', 's1', 'a', Rs + Rlim)
    diode_bridge(c, n='0'); c.R('b', 'b', '0', 1e6); c.C(1, 'p', '0', C, initial_condition=0); c.R('L', 'p', '0', 700)
    an = tran_checked(c, 0.03, 1e-5); t = np.array(an.time)
    return t, np.array(an.branches['vi']), np.array(an['p'])

fig, axes = plt.subplots(1, 3, figsize=(16, 4.4)); rows = []
for Rl, col, lab in [(0, RED, 'без обмеження'), (5, ORANGE, 'NTC 5 Ом (холодний)'), (15, GREEN, 'NTC 15 Ом (холодний)')]:
    t, i, u = inrush(Rl); axes[0].plot(t*1e3, i, color=col, label=lab); axes[1].plot(t*1e3, u, color=col, label=lab)
    rows.append((f'пік, R = {0.5 + Rl:g} Ом', 325.3/(0.5 + Rl), i[1:].max(), 'А'))
    if Rl == 0: i2t = np.trapezoid(np.where(t < 5e-3, i**2, 0), t)
axes[0].set_yscale('symlog', linthresh=10); axes[0].set_ylim(-60, 1500); axes[0].set_ylabel('i, А (стиснута шкала)'); axes[0].set_xlabel('t, мс'); axes[0].legend(loc='upper right', fontsize=9); axes[0].set_title('Струм увімкнення')
axes[1].set_ylabel('$u_C$, В'); axes[1].set_xlabel('t, мс'); axes[1].set_title('Заряд конденсатора 220 мкФ')
T_ = np.linspace(0, 200, 200); axes[2].semilogy(T_, 10*np.exp(3000*(1/(T_ + 273) - 1/298)), color=VIOLET)
axes[2].set_xlabel('T, °C'); axes[2].set_ylabel('$R_{NTC}$, Ом'); axes[2].set_title('NTC: $R_{25}$ = 10 Ом, B = 3000 К'); axes[2].grid(True, which='both', alpha=0.3)
plt.tight_layout(); plt.show()
rows.append(('∫i²dt, R = 0,5 Ом', 220e-6*325.3**2/(2*0.5), i2t, 'А²с')); compare(rows)
''')
nb.md(nb.box('practice', 'послідовність увімкнення', r'''
У перетворювачах потужністю кілька кіловат контролер спочатку заряджає конденсатор ланки постійного струму через резистор 20–100 Ом, вимірює напругу і лише за 90–95 % усталеного значення замикає шунтувальне реле. Перетворювач-навантаження запускають **після** реле. Якщо він почне споживати енергію раніше, конденсатор ніколи не зарядиться повністю, а резистор згорить.
'''))
nb.questions('ємнісний фільтр', [
    ('Чому зменшення пульсацій збільшує піковий струм діодів?', 'Діоди відкриті лише поки мережа вища за напругу конденсатора. Що менша $\\Delta U$, то коротший цей інтервал, а заряд за півперіод той самий, тому амплітуда імпульсу більша.'),
    ('Яка напруга на виході мосту з ємнісним фільтром без навантаження?', 'Амплітудна $U_m = \\sqrt2U_2$: конденсатору нікуди розряджатися.'),
    ('Яка зворотна напруга діодів мосту з ємнісним фільтром?', 'Близько $U_m$: на закритому діоді діє вихідна напруга (плюс спад на відкритому).'),
    ('Коли термістор не захистить від пускового струму?', 'Коли живлення зникло на секунди й повернулося: конденсатор уже розряджений, а термістор ще гарячий і має малий опір.')])

# ------------------------------------------------------------------ 4
nb.md(r'''
---

# Індуктивний і LC-фільтри <a class="anchor" id="lc-filter"></a>

**Індуктивний фільтр.** Дросель увімкнено послідовно з навантаженням. Постійна складова проходить без зміни, а для гармоніки пульсацій частотою $m\omega$ дросель і навантаження утворюють дільник:

$$q_L = \frac{U_{\sim вх}}{U_{\sim вих}} = \sqrt{1 + \left(\frac{m\omega L}{R_н}\right)^2}.$$

Фільтр краще працює за **великого** струму (малого $R_н$), тому його беруть для потужних споживачів. Ємнісний фільтр — навпаки, для малих струмів.

**LC-фільтр** поєднує обидва. Якщо $1/(m\omega C) \ll R_н$, коефіцієнт згладжування не залежить від навантаження:

$$q_{LC} = (m\omega)^2LC - 1. \qquad (12)$$

**Критична індуктивність.** Формула $U_d = 2U_m/\pi$ справедлива, лише поки струм дроселя неперервний. Конденсатор тримає вихід майже сталим, тож уся змінна складова мостової напруги діє на дросель. Врахуємо тільки другу гармоніку з амплітудою $\frac23U_d$. Умова $I_{2m} \le I_d$ дає

$$\frac{2U_d}{3\cdot2\omega L} \le \frac{U_d}{R_н} \quad\Rightarrow\quad L_{кр} \approx \frac{R_н}{3\omega}. \qquad (13)$$

За $L < L_{кр}$ (або $R_н$ більше критичного) струм стає переривчастим, а напруга зростає до $U_m$ — фільтр поступово перетворюється на ємнісний.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        a, b, xr = draw_bridge(d, 0, load=False)
        el(d, elm.Inductor, (xr, 6), (8.4, 6), '$L$'); wire(d, (8.4, 6), (10.8, 6)); wire(d, (xr, 0), (10.8, 0))
        el(d, elm.Capacitor, (8.4, 6), (8.4, 0), '$C$', 'bottom'); el(d, elm.Resistor, (10.8, 6), (10.8, 0), '$R_н$', 'bottom'); dots(d, (8.4, 6), (8.4, 0))
        text(d, 5.4, -0.9, '(а) міст з LC-фільтром')
        x0 = 15
        el(d, elm.SourceV, (x0, 0), (x0, 2.8), '$U_d$'); el(d, elm.SourceSin, (x0, 2.8), (x0, 6), '$u_{\\sim}$ ($m\\omega$)')
        el(d, elm.Inductor, (x0, 6), (x0 + 3.4, 6), '$L$'); el(d, elm.Capacitor, (x0 + 3.4, 6), (x0 + 3.4, 0), '$C$', 'bottom')
        wire(d, (x0 + 3.4, 6), (x0 + 5.8, 6)); el(d, elm.Resistor, (x0 + 5.8, 6), (x0 + 5.8, 0), '$R_н$', 'bottom'); wire(d, (x0, 0), (x0 + 5.8, 0))
        dots(d, (x0 + 3.4, 6), (x0 + 3.4, 0)); text(d, x0 + 3, -0.9, '(б) еквівалентна схема (струм неперервний)')
''')
nb.md(r'''
### 🔬 LC-фільтр: неперервний і переривчастий струм <a class="anchor" id="demo-lc"></a>

Для $U_2$ = 24 В, $C$ = 2200 мкФ, $R_н$ = 10 Ом критична індуктивність за (13) дорівнює $10/(3\cdot314) = 10{,}6$ мГн. Перевірте на моделі, що нижче цієї межі середня напруга зростає понад $0{,}9U_2$ = 21,6 В.
''')
nb.code(r'''
def bridge_lc(L=30e-3, R=10.0, C=2200e-6, U2=24):
    Um = np.sqrt(2)*U2
    c = Circuit('bridge LC'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 'a', 0); diode_bridge(c, n='0')
    c.R('b', 'b', '0', 1e5); c.R('sn', 'p', '0', 2e4); c.L(1, 'p', 'm', L, initial_condition=0.9*U2/R); c.V('l', 'm', 'o', 0)
    c.C(1, 'o', '0', C, initial_condition=0.9*U2); c.R('L', 'o', '0', R)
    an = tran_checked(c, 0.5, 1e-4); t = np.array(an.time); w = tail(t, 0.02, 1); g = lambda n: np.array(an[n])[w]
    return dict(t=t[w] - t[w][0], up=g('p'), uo=g('o'), us=g('s') - g('b'), il=np.array(an.branches['vl'])[w], i=np.array(an.branches['vi'])[w])

def demo_lc(L_mH=30, R=10):
    q = bridge_lc(L_mH*1e-3, R); t = q['t']*1e3; Lkr = R/(3*100*np.pi)
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.2))
    ax[0].plot(t, q['up'], color=GRAY, ls='--', lw=1.2, label='напруга моста'); ax[0].plot(t, q['uo'], color=BLUE, label='$u_{вих}$'); ax[0].set_ylim(0, 38)
    ax[0].set_ylabel('u, В'); ax[0].legend(loc='lower right'); ax[1].plot(t, q['il'], color=RED, label='$i_L$'); ax[1].plot(t, q['i'], color=GREEN, ls='--', lw=1.4, label='$i$ мережі')
    ax[1].set_ylabel('i, А'); ax[1].legend(loc='lower left'); [a_.set_xlabel('t, мс') for a_ in ax]; plt.tight_layout(); plt.show()
    U = avg(q['t'], q['uo']); A = harmonics(q['t'], q['uo'], 50, 8)[2]
    print(f'L_кр = {Lkr*1e3:.1f} мГн → режим {"неперервний" if q["il"].min() > 0.01 else "переривчастий"};  U_вих = {U:.2f} В (0,9U₂ = 21,6 В);  '
          f'2-га гармоніка на виході {A*1e3:.0f} мВ (формула (12): {2/3*21.6/((200*np.pi)**2*L_mH*1e-3*2200e-6 - 1)*1e3:.0f} мВ)')

interact(demo_lc, L_mH=widgets.SelectionSlider(options=[3, 5, 8, 12, 20, 30, 50, 100], value=30, description='L, мГн', continuous_update=False),
         R=widgets.SelectionSlider(options=[5, 10, 20, 40], value=10, description='$R_н$, Ом', continuous_update=False));
''')
nb.md(r'''
## Струм мережі та коефіцієнт потужності <a class="anchor" id="power-factor"></a>

Напруга мережі практично синусоїдна, тому активну потужність переносить тільки **перша гармоніка** струму. Решта гармонік збільшує діюче значення струму, не виконуючи роботи:

$$\lambda = \frac{P}{S} = \frac{U I_1\cos\varphi_1}{U I} = \frac{I_1}{I}\cos\varphi_1 = \frac{\cos\varphi_1}{\sqrt{1 + THD^2}}, \qquad THD = \frac{\sqrt{\sum_{n\ge2}I_n^2}}{I_1}. \qquad (14)$$

Тут $\cos\varphi_1$ — коефіцієнт зсуву першої гармоніки, $I_1/I$ — коефіцієнт спотворення.

**Великий дросель.** Струм навантаження сталий, струм мережі — прямокутний ($\pm I_d$). Його перша гармоніка $I_{1m} = 4I_d/\pi$, непарні гармоніки спадають як $1/n$:

$$\frac{I_1}{I} = \frac{4}{\pi\sqrt2} = 0{,}900, \qquad THD = \sqrt{\frac{\pi^2}{8} - 1} = 48{,}3\,\%, \qquad \lambda = 0{,}9.$$

**Ємнісний фільтр.** Струм — вузькі імпульси поблизу максимуму напруги. Зсув малий, але THD перевищує 100 %, і $\lambda$ = 0,5–0,7. Порівняймо три фільтри за однакового навантаження.
''')
nb.code(r'''
sets = [('без фільтра', bridge_c(C=1e-9, R=10, nT=3), GRAY), ('LC-фільтр, L = 100 мГн', bridge_lc(100e-3, 10), GREEN), ('ємнісний, C = 4700 мкФ', bridge_c(C=4700e-6, R=10, rs=0.1), RED)]
fig, axes = plt.subplots(1, 2, figsize=(14, 4.4)); n = np.arange(1, 20, 2); tbl = []
for k, (lab, q, col) in enumerate(sets):
    axes[0].plot(q['t']*1e3, q['i'], color=col, label=lab); A = harmonics(q['t'], q['i'], 50, 50)
    axes[1].bar(n + (k - 1)*0.55, A[n]/A[1]*100, 0.55, color=col, label=lab)
    tbl.append((lab, thd(A)*100, avg(q['t'], q['us']*q['i'])/(rms(q['t'], q['us'])*rms(q['t'], q['i'])), np.abs(q['i']).max()))
axes[0].set_xlabel('t, мс'); axes[0].set_ylabel('i, А'); axes[0].legend(loc='lower left', fontsize=9); axes[0].set_title('Струм мережі ($U_2$ = 24 В, $R_н$ = 10 Ом)')
axes[1].set_xticks(n); axes[1].set_xlabel('номер гармоніки'); axes[1].set_ylabel('% першої гармоніки'); axes[1].legend(fontsize=9); axes[1].set_title('Спектр')
plt.tight_layout(); plt.show()
print(f'{"Фільтр":26s}{"THD, %":>8s}{"λ":>7s}{"пік, А":>9s}')
for r in tbl: print(f'{r[0]:26s}' + f'{r[1]:8.1f}{r[2]:7.3f}{r[3]:9.1f}'.replace('.', ','))
print('Теорія для сталого струму дроселя: THD = 48,3 %, λ = 0,900 (для скінченної L струм має пульсації, тому є невелика різниця)')
''')

# ------------------------------------------------------------------ 5
nb.md(r'''
---

# Трифазні випрямлячі <a class="anchor" id="three-phase"></a>

Понад 3–5 кВт застосовують трифазні схеми: вони рівномірно навантажують мережу, дають малі пульсації, а потужність передається безперервно.

**Однопівперіодна (з нульовим проводом), $m = 3$.** Аноди трьох діодів під'єднано до фаз, катоди об'єднано. Відкритий діод тієї фази, напруга якої найбільша. Кожен діод проводить 120°, перемикання відбувається в точках перетину фазних напруг (**точках природної комутації**). За (1):

$$U_d = \frac{3\sqrt3}{2\pi}U_{m.ф} = 1{,}17\,U_ф, \qquad U_{зв.max} = \sqrt3\,U_{m.ф}.$$

Обмотки фаз несуть постійну складову струму, а в нульовому проводі тече весь $I_d$, тому схему використовують рідко.

**Мостова схема (схема Ларіонова), $m = 6$.** Верхня (катодна) група під'єднує до плюса фазу з найбільшим потенціалом, нижня (анодна) — до мінуса фазу з найменшим. На виході завжди найбільша **лінійна** напруга:

$$U_d = \frac{3}{\pi}\sqrt2\,U_л = 1{,}35\,U_л = 2{,}34\,U_ф, \qquad U_{зв.max} = \sqrt2\,U_л = 1{,}05\,U_d, \qquad K_п = 5{,}7\,\%. \qquad (15)$$

У кожен момент відкрито два діоди різних груп, пари змінюються через 60° (шість перемикань за період), кожен діод проводить 120°: $I_{VD.сер} = I_d/3$, $I_{VD.діюч} = I_d/\sqrt3$.
''')
nb.code(r'''
def draw_3ph_bridge(d, x=0, y=0, ls=False, src=True, nm=True):
    xs = [x + 4, x + 5.8, x + 7.6]; ys = [y + 4.2, y + 3.0, y + 1.8]
    for k, (xx, yy, ph) in enumerate(zip(xs, ys, 'ABC')):
        x_s = x + 0.2
        el(d, SourceSinH, (x_s, yy), (x_s + 1.5, yy)); text(d, x_s + 1.55, yy + 0.2, f'$u_{ph}$', fontsize=11)
        if ls: el(d, elm.Inductor, (x_s + 1.5, yy), (xx, yy)) if k == 0 else (el(d, elm.Inductor, (x_s + 1.5, yy), (xs[0], yy)), wire(d, (xs[0], yy), (xx, yy)))
        else: wire(d, (x_s + 1.5, yy), (xx, yy))
        wire(d, (xx, y + 1.6), (xx, y + 4.4))
        el(d, elm.Diode, (xx, y + 4.4), (xx, y + 6.2), f'VD{2*k + 1}' if nm else None, 'bottom', fontsize=10)
        el(d, elm.Diode, (xx, y - 0.2), (xx, y + 1.6), f'VD{[4, 6, 2][k]}' if nm else None, 'bottom', fontsize=10); dots(d, (xx, yy))
    wire(d, (x + 0.2, y + 1.8), (x + 0.2, y + 4.2)); dots(d, (x + 0.2, y + 3.0))
    wire(d, (xs[0], y + 6.2), (xs[2] + 2, y + 6.2)); wire(d, (xs[0], y - 0.2), (xs[2] + 2, y - 0.2))
    dots(d, (xs[1], y + 6.2), (xs[2], y + 6.2), (xs[1], y - 0.2), (xs[2], y - 0.2))
    return xs[2] + 2

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        for k, (yy, ph) in enumerate(zip([5, 3.4, 1.8], 'ABC')):
            el(d, SourceSinH, (0, yy), (1.6, yy)); text(d, 1.65, yy + 0.25, f'$u_{ph}$'); el(d, elm.Diode, (1.6, yy), (4.2, yy), f'VD{k+1}')
        wire(d, (0, 1.8), (0, 5)); wire(d, (4.2, 1.8), (4.2, 5)); wire(d, (4.2, 5), (6, 5)); el(d, elm.Resistor, (6, 5), (6, 0), '$R_н$', 'bottom')
        wire(d, (0, 1.8), (0, 0), (6, 0)); dots(d, (0, 1.8), (0, 3.4), (4.2, 3.4), (4.2, 5)); text(d, 2.6, 0.35, 'нульовий провід', fontsize=10)
        text(d, 3, -1.1, '(а) трифазна однопівперіодна')
        xe = draw_3ph_bridge(d, 9.5); el(d, elm.Resistor, (xe, 6.2), (xe, -0.2), '$R_н$', 'bottom'); text(d, 15, -1.1, '(б) трифазний міст (схема Ларіонова)')
''')
nb.md(r'''
**Струм мережі трифазного моста.** За великої індуктивності навантаження фазний струм — прямокутні імпульси $\pm I_d$ тривалістю 120° з паузами 60°. Його діюче значення й гармоніки:

$$I_ф = \sqrt{\tfrac23}\,I_d = 0{,}816I_d, \qquad I_{ф1} = \frac{\sqrt6}{\pi}I_d = 0{,}780I_d, \qquad n = 6k \pm 1:\; \frac{I_n}{I_1} = \frac1n.$$

Гармонік, кратних трьом, немає: імпульс шириною 120° містить множник $\cos(n\pi/6)$, рівний нулю при $n = 3, 9, 15\dots$ Звідси

$$\frac{I_1}{I} = \frac{3}{\pi} = 0{,}955, \qquad THD = \sqrt{\frac{\pi^2}{9} - 1} = 31{,}1\,\%. \qquad (16)$$
''')
nb.md(r'''
### ⚙️ PySpice: трифазний міст <a class="anchor" id="spice-3ph"></a>

Мережа $U_л$ = 400 В, навантаження $R$ = 20 Ом, $L$ = 50 мГн. Очікуємо $U_d$ = 540 В, $I_d$ = 27 А.
''')
nb.code(r'''
def three_phase(UL=400, R=20.0, L=50e-3, Ls=0, nT=6, dt=2e-5):
    Um = UL*np.sqrt(2/3); Id0 = 1.35*UL/R
    c = Circuit('3ph bridge'); c.include(lib('power'))
    for k, ph in enumerate('abc'):
        sin_v(c, ph, 's' + ph, '0', Um, ph=-120*k); c.V('i' + ph, 's' + ph, 'x' + ph, 0)
        if Ls: c.L('s' + ph, 'x' + ph, ph, Ls); c.R('p' + ph, 'x' + ph, ph, 2000*Ls*314 + 50)
        else: c.R('s' + ph, 'x' + ph, ph, 1e-3)
        c.D('u' + ph, ph, 'p', model='D_IDEAL'); c.D('d' + ph, 'n', ph, model='D_IDEAL')
    c.L(1, 'p', 'm', L, initial_condition=Id0); c.R('L', 'm', 'nn', R); c.V('d', 'nn', 'n', 0); c.R('g', 'n', '0', 1e6)
    an = tran_checked(c, nT*0.02, dt); t = np.array(an.time); w = tail(t, 0.02, 1); g = lambda n: np.array(an[n])[w]
    return dict(t=t[w] - t[w][0], ud=g('p') - g('n'), up=g('p'), un=g('n'), ia=np.array(an.branches['via'])[w], idc=np.array(an.branches['vd'])[w], ua=g('sa'), ub=g('sb'), uc=g('sc'), xa=g('a'))

q3 = three_phase(); t3 = q3['t']*1e3
fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
for u, col, l in [('ua', BLUE, '$u_A$'), ('ub', GREEN, '$u_B$'), ('uc', ORANGE, '$u_C$')]: axes[0].plot(t3, q3[u], color=col, lw=1.4, label=l)
axes[0].plot(t3, q3['up'], 'k', lw=2.4, alpha=0.75, label='потенціали «+» і «–»'); axes[0].plot(t3, q3['un'], 'k', lw=2.4, alpha=0.75)
axes[0].set_ylabel('u, В'); axes[0].set_ylim(-370, 520); axes[0].legend(ncol=4, loc='upper center', fontsize=9)
axes[1].plot(t3, q3['ud'], color=BLUE, label='$u_d$'); axes[1].axhline(avg(q3['t'], q3['ud']), color=GREEN, ls='--', label='$U_d$'); axes[1].set_ylim(400, 600); axes[1].set_ylabel('$u_d$, В'); axes[1].legend(loc='lower right', ncol=2)
axes[2].plot(t3, q3['ia'], color=RED, label='$i_A$'); axes[2].plot(t3, q3['idc'], color=GRAY, ls='--', label='$i_d$'); axes[2].set_ylabel('i, А'); axes[2].set_xlabel('t, мс'); axes[2].legend(loc='lower left', ncol=2)
plt.tight_layout(); plt.show()
A3 = harmonics(q3['t'], q3['ia'], 50, 200); Ud3 = 3*np.sqrt(2)*400/np.pi; h_ud = harmonics(q3['t'], q3['ud'], 50, 6)
compare([('U_d = 1,35 U_л', Ud3, avg(q3['t'], q3['ud']), 'В'), ('K_п = 2/(m²−1)', 2/35*100, h_ud[6]/h_ud[0]*100, '%'), ('діючий фазний струм 0,816 I_d', np.sqrt(2/3)*Ud3/20, rms(q3['t'], q3['ia']), 'А'),
         ('5-та гармоніка, % першої', 20, A3[5]/A3[1]*100, '%'), ('7-ма гармоніка, % першої', 100/7, A3[7]/A3[1]*100, '%'), ('THD струму', 31.08, thd(A3)*100, '%')])
''')
nb.md(r'''
## 12-пульсна схема <a class="anchor" id="twelve-pulse"></a>

Два трифазні мости живлять від двох вторинних обмоток, одну з яких з'єднано зіркою, а другу — трикутником. Лінійні напруги обмоток рівні за величиною, але зсунуті на 30°. Мости з'єднують послідовно (для високої напруги) або паралельно через вирівнювальний реактор (для великого струму).

У первинній обмотці 5-та і 7-ма гармоніки двох мостів опиняються **в протифазі** й взаємно знищуються. Лишаються гармоніки $n = 12k \pm 1$ (11, 13, 23, 25…) з амплітудами $1/n$, тобто

$$\frac{I_1}{I} = \frac{12}{\pi}\sin\frac{\pi}{12} = 0{,}989, \qquad THD = 15{,}2\,\%.$$

**Чому 5-та і 7-ма зникають.** Зсув 30° для основної частоти повертає гармоніку номер $n$ на $30^\circ\cdot n$. Обмотка «трикутник» з боку первинної повертає її назад на $\pm30^\circ$ залежно від послідовності фаз (5-та — зворотна, 7-ма — пряма). Підсумковий зсув: $5\cdot30 + 30 = 180^\circ$, $7\cdot30 - 30 = 180^\circ$. Для 11-ї та 13-ї він дорівнює 360°, і вони додаються.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.0) as d:
        def block(x, y, w, h, s): d.add(elm.Rect(corner1=(0, 0), corner2=(w, h)).at((x, y))); text(d, x + w/2, y + h/2 - 0.12, s)
        block(3, 1.2, 1.7, 4.6, 'Y')
        for y0, s, name in [(4.2, 'Y', 'міст 1\n6 VD'), (0.6, 'Δ', 'міст 2\n6 VD')]:
            block(5.4, y0, 1.5, 2.2, s); block(9.3, y0, 2.6, 2.2, name)
            for k in range(3): wire(d, (6.9, y0 + 0.5 + 0.6*k), (9.3, y0 + 0.5 + 0.6*k))
        for k, ph in enumerate('CBA'):
            wire(d, (1, 2.5 + 1.0*k), (3, 2.5 + 1.0*k)); d.add(elm.Dot(open=True).at((1, 2.5 + 1.0*k)).label(ph, loc='left'))
        for xx in (4.95, 5.12): wire(d, (xx, 0.8), (xx, 6.2))
        text(d, 8.1, 6.0, '0°'); text(d, 8.1, 2.4, '30°'); text(d, 5, 6.7, 'трансформатор')
        wire(d, (11.9, 6.0), (14.5, 6.0)); el(d, elm.Inductor, (14.5, 6.0), (17, 6.0), '$L$'); el(d, elm.Resistor, (17, 6.0), (17, 1.0), '$R_н$', 'bottom'); wire(d, (17, 1.0), (11.9, 1.0))
        wire(d, (11.9, 4.6), (12.8, 4.6), (12.8, 2.4), (11.9, 2.4))
        text(d, 12.15, 6.25, '+'); text(d, 12.15, 4.85, '–'); text(d, 12.15, 1.95, '+'); text(d, 12.15, 1.25, '–')
''')
nb.code(r'''
def twelve_pulse(UL=200, R=20.0, L=30e-3):
    Um = UL*np.sqrt(2/3); c = Circuit('12-pulse'); c.include(lib('power'))
    for s, sh, p, n, ref in [('y', 0, 'p', 'mid', '0'), ('d', 30, 'mid', 'n', 'nd')]:      # друга зірка — еквівалент «трикутника» зі зсувом +30°
        for k, ph in enumerate('abc'):
            z = s + ph; sin_v(c, z, 's' + z, ref, Um, ph=sh - 120*k); c.V('i' + z, 's' + z, z, 0)
            c.D('u' + z, z, p, model='D_IDEAL'); c.D('d' + z, n, z, model='D_IDEAL')
    c.R('nd', 'nd', '0', 1e6); c.L(1, 'p', 'm', L, initial_condition=2*1.35*UL/R); c.R('L', 'm', 'n', R)
    an = tran_checked(c, 0.08, 2e-5); t = np.array(an.time); w = tail(t, 0.02, 1); b = lambda n: np.array(an.branches['vi' + n])[w]
    i1 = b('ya'); i2 = (b('da') - b('dc'))/np.sqrt(3)           # струм обмотки «Δ», зведений до первинної
    return t[w] - t[w][0], np.array(an['p'])[w] - np.array(an['n'])[w], np.array(an['p'])[w] - np.array(an['mid'])[w], i1, i1 + i2

t12, u12, u6, i6, i12 = twelve_pulse()
fig, axes = plt.subplots(1, 3, figsize=(16, 4.4), gridspec_kw=dict(width_ratios=[1, 1.1, 1]))
axes[0].plot(t12*1e3, u12/np.mean(u12), color=BLUE, label='12 пульсацій'); axes[0].plot(t12*1e3, u6/np.mean(u6), color=GRAY, lw=1.3, label='6 пульсацій'); axes[0].set_ylim(0.8, 1.1); axes[0].set_ylabel('$u_d/U_d$'); axes[0].legend(loc='lower right')
axes[1].plot(t12*1e3, i6, color=GRAY, lw=1.4, label='один міст'); axes[1].plot(t12*1e3, i12, color=RED, label='сумарний (первинна)'); axes[1].set_ylabel('i, А'); axes[1].legend(loc='lower left', fontsize=9)
n = np.array([1, 5, 7, 11, 13, 17, 19, 23, 25]); xx = np.arange(len(n)); A6, A12 = harmonics(t12, i6, 50, 200), harmonics(t12, i12, 50, 200)
axes[2].bar(xx - 0.2, A6[n]/A6[1]*100, 0.4, color=GRAY, label='6-пульсна'); axes[2].bar(xx + 0.2, A12[n]/A12[1]*100, 0.4, color=RED, label='12-пульсна'); axes[2].set_xticks(xx, n); axes[2].set_ylim(0, 30); axes[2].set_xlabel('номер гармоніки'); axes[2].set_ylabel('% першої (перша — 100 %)'); axes[2].legend()
for a_ in axes[:2]: a_.set_xlabel('t, мс')
plt.tight_layout(); plt.show()
h12 = harmonics(t12, u12, 50, 12)
compare([('U_d = 2·1,35·U_л', 2*3*np.sqrt(2)*200/np.pi, avg(t12, u12), 'В'), ('K_п = 2/143', 200/143, h12[12]/h12[0]*100, '%'), ('THD, 6 пульсацій', 31.08, thd(A6)*100, '%'), ('THD, 12 пульсацій', np.sqrt(1/(12/np.pi*np.sin(np.pi/12))**2 - 1)*100, thd(A12)*100, '%')])
''')

# ------------------------------------------------------------------ 6
nb.md(r'''
---

# Комутація вентилів <a class="anchor" id="overlap"></a>

Досі ми вважали, що струм переходить з діода на діод миттєво. Насправді індуктивність мережі та розсіювання трансформатора $L_s$ не дають струму змінитися стрибком. Протягом **кута комутації** $\mu$ відкриті обидва діоди однієї групи, фази з'єднано накоротко через $2L_s$, а потенціал виходу дорівнює півсумі двох фазних напруг.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        el(d, SourceSinH, (0, 3), (2, 3), '$u_A$'); el(d, elm.Inductor, (2, 3), (4.4, 3), '$L_s$'); el(d, elm.Diode, (4.4, 3), (8.4, 3), 'VD1')
        el(d, SourceSinH, (0, 1), (2, 1), '$u_B$'); el(d, elm.Inductor, (2, 1), (4.4, 1), '$L_s$'); el(d, elm.Diode, (4.4, 1), (8.4, 1), 'VD3')
        wire(d, (0, 1), (0, 3)); wire(d, (8.4, 1), (8.4, 3)); wire(d, (8.4, 3), (10.4, 3)); el(d, CurrentSource, (10.4, 3), (10.4, -0.8), '$I_d$', 'bottom'); wire(d, (0, 1), (0, -0.8), (10.4, -0.8)); dots(d, (0, 1), (8.4, 3))
        d.add(elm.Arrow().endpoints((4.5, 2.55), (8.1, 2.55)).color(GRAY)); text(d, 6.3, 2.1, '$i_1 = I_d - i_3$ спадає', color=GRAY, fontsize=11)
        d.add(elm.Arrow().endpoints((4.5, 0.55), (8.1, 0.55)).color(RED)); text(d, 6.3, 0.1, '$i_3$ зростає від 0 до $I_d$', color=RED, fontsize=11)
''')
nb.md(r'''
**Виведення.** У контурі комутації діє лінійна напруга $u_{BA} = \sqrt2U_л\sin\theta$ (відлік від точки природної комутації):

$$2L_s\frac{di_3}{dt} = \sqrt2U_л\sin\omega t \quad\Rightarrow\quad i_3 = \frac{\sqrt2U_л}{2\omega L_s}(1 - \cos\theta).$$

Комутація завершується, коли $i_3 = I_d$:

$$\cos\mu = 1 - \frac{2\omega L_sI_d}{\sqrt2\,U_л}. \qquad (17)$$

Поки триває комутація, вихід втрачає «вольт-секунди» $L_sI_d$. Таких втрат шість за період, тому середня напруга знижується на

$$\Delta U_\mu = 6f L_sI_d = \frac{3\omega L_s}{\pi}I_d. \qquad (18)$$

Зовнішня характеристика $U_d(I_d)$ отримує нахил, наче у випрямляча є внутрішній опір $R_\mu = 3\omega L_s/\pi$. Потужність на ньому **не виділяється**: це не втрати, а зсув фази та зміна форми струму. Комутація навіть корисна тим, що згладжує фронти струму мережі й зменшує вищі гармоніки.
''')
nb.code(r'''
def overlap_theory(UL, Ls, Id):
    return np.arccos(1 - 2*100*np.pi*Ls*Id/(np.sqrt(2)*UL)), 3*np.sqrt(2)*UL/np.pi - 3*100*np.pi*Ls/np.pi*Id

def demo_overlap(Ls_mH=1.0, R=10):
    q = three_phase(R=float(R), L=0.1, Ls=Ls_mH*1e-3, nT=8); t = q['t']; Id = avg(t, q['idc']); Ud = avg(t, q['ud'])
    mu, Udt = overlap_theory(400, Ls_mH*1e-3, Id); A = harmonics(t, q['ia'], 50, 50)
    ia = q['ia']; k0 = np.argmax((ia[:-1] < 0.01*Id) & (ia[1:] >= 0.01*Id)); r = np.roll(ia, -k0); tr = np.roll(t, -k0); tr = (tr - tr[0]) % 0.02
    m1, m2 = tr[np.argmax(r > 0.05*Id)], tr[np.argmax(r > 0.95*Id)]            # наростання 5…95 %
    a5 = np.arccos(1 - 0.05*(1 - np.cos(mu))); a95 = np.arccos(1 - 0.95*(1 - np.cos(mu)))
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.2))
    ax[0].plot(t*1e3, q['ud'], color=BLUE, label='$u_d$'); ax[0].axhline(3*np.sqrt(2)*400/np.pi, color=GRAY, ls=':', label='$U_d$ без комутації'); ax[0].axhline(Ud, color=GREEN, ls='--', label='$U_d$'); ax[0].set_ylim(300, 620); ax[0].legend(loc='lower center', ncol=3, fontsize=9); ax[0].set_ylabel('$u_d$, В')
    ax[1].plot(t*1e3, ia, color=RED); ax[1].set_ylabel('$i_A$, А'); [a_.set_xlabel('t, мс') for a_ in ax]; plt.tight_layout(); plt.show()
    compare([('U_d за (18)', Udt, Ud, 'В'), ('час наростання струму 5…95 %', (a95 - a5)/(100*np.pi)*1e6, (m2 - m1)*1e6, 'мкс')])
    print(f'I_d = {Id:.1f} А, кут комутації μ = {np.degrees(mu):.1f}°, 5-та гармоніка {A[5]/A[1]*100:.1f} %, THD = {thd(A)*100:.1f} %')

interact(demo_overlap, Ls_mH=widgets.SelectionSlider(options=[0.2, 0.5, 1.0, 2.0, 3.0], value=1.0, description='$L_s$, мГн', continuous_update=False),
         R=widgets.SelectionSlider(options=[7, 10, 15, 30], value=10, description='$R_н$, Ом', continuous_update=False));
''')

# ------------------------------------------------------------------ 7
nb.md(r'''
---

# Подвоювач напруги <a class="anchor" id="doubler"></a>

**Симетричний подвоювач (схема Делона).** У додатний півперіод через VD1 заряджається верхній конденсатор, у від'ємний через VD2 — нижній. Конденсатори з'єднано послідовно, тому на холостому ході $U_d = 2U_m$. Кожен конденсатор підзаряджається раз на період і розряджається майже весь період:

$$\Delta U_{C1} \approx \frac{I_d}{fC}, \qquad U_d \approx 2U_m - \frac{I_d}{fC}. \qquad (19)$$

Пульсації конденсаторів зсунуті на пів періоду, тому частота пульсацій виходу — $2f$, а їх розмах приблизно вдвічі менший від суми.

Перемикачем SA з мосту легко зробити подвоювач. Так будували блоки живлення з ручним вибором 115/230 В: при 115 В перемикач замкнено (подвоєння), при 230 В розімкнено (звичайний міст), а ланка постійного струму в обох випадках має близько 325 В.

**Помножувач Кокрофта — Волтона** — каскад однопівперіодних подвоювачів. Він дає десятки кіловольтів при мікроамперах, але його вихідна напруга сильно падає під навантаженням: спад зростає приблизно як куб кількості ступенів.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        el(d, elm.SourceSin, (0, 1.5), (0, 4.5), '$u_2$'); wire(d, (0, 4.5), (2.5, 4.5)); wire(d, (2.5, 3), (2.5, 4.5))
        el(d, elm.Diode, (2.5, 4.5), (2.5, 6), 'VD1'); el(d, elm.Diode, (2.5, 0), (2.5, 3), 'VD2')
        wire(d, (2.5, 6), (8, 6)); wire(d, (2.5, 0), (8, 0)); el(d, elm.Capacitor, (5.5, 6), (5.5, 3), '$C_1$', 'bottom'); el(d, elm.Capacitor, (5.5, 3), (5.5, 0), '$C_2$', 'bottom')
        el(d, elm.Resistor, (8, 6), (8, 0), '$R_н$', 'bottom')
        wire(d, (0, 1.5), (0, 0.7), (1.2, 0.7), (1.2, 3), (5.5, 3)); dots(d, (2.5, 4.5), (5.5, 6), (5.5, 3), (5.5, 0)); text(d, 4, -0.9, '(а) симетричний подвоювач')
        a, b, xr = draw_bridge(d, 12, load=False)
        wire(d, (xr, 6), (21.5, 6)); wire(d, (xr, 0), (21.5, 0)); el(d, elm.Capacitor, (19.3, 6), (19.3, 3), '$C_1$', 'bottom'); el(d, elm.Capacitor, (19.3, 3), (19.3, 0), '$C_2$', 'bottom'); el(d, elm.Resistor, (21.5, 6), (21.5, 0), '$R_н$', 'bottom')
        el(d, elm.Switch, (b, 3), (19.3, 3), 'SA (115 В)'); dots(d, (b, 3), (19.3, 6), (19.3, 3), (19.3, 0)); text(d, 17, -0.9, '(б) міст / подвоювач з перемикачем')
''')
nb.code(r'''
def doubler(U2=115, P=100, C=470e-6, nT=25):
    Um = np.sqrt(2)*U2; R = (2*Um)**2/P; c = Circuit('doubler'); c.include(lib('power')); sin_v(c, 's', 'a', 'm', Um)
    c.D(1, 'a', 'p', model='D_IDEAL'); c.D(2, '0', 'x', model='D_IDEAL'); c.R('s', 'x', 'a', 0.02)
    c.C(1, 'p', 'm', C, initial_condition=0.97*Um); c.C(2, 'm', '0', C, initial_condition=0.97*Um); c.R('L', 'p', '0', R)
    an = tran_checked(c, nT*0.02, 5e-5); t = np.array(an.time); w = tail(t, 0.02, 2); g = lambda n: np.array(an[n])[w]
    return t[w] - t[w][0], g('p'), g('p') - g('m'), g('m'), R

td, ud2, uc1, uc2, Rd = doubler(); Um_d = np.sqrt(2)*115; Id_d = avg(td, ud2)/Rd
fig, ax = plt.subplots(1, 2, figsize=(13, 4)); ax[0].plot(td*1e3, uc1, color=RED, label='$u_{C1}$'); ax[0].plot(td*1e3, uc2, color=GREEN, label='$u_{C2}$'); ax[1].plot(td*1e3, ud2, color=BLUE, label='$u_d = u_{C1} + u_{C2}$')
for a_ in ax: a_.set_xlabel('t, мс'); a_.set_ylabel('u, В'); a_.set_ylim(a_.get_ylim()[0], a_.get_ylim()[1] + 3); a_.legend(loc='upper right', ncol=2)
plt.tight_layout(); plt.show()
# час розряду конденсатора — майже весь період: T − t_з
dU1 = Id_d/(50*470e-6); tz = np.arccos(1 - dU1/Um_d)/(100*np.pi); dU1 = Id_d*(0.02 - tz)/470e-6
compare([('U_d за (19)', 2*Um_d - Id_d/(50*470e-6), avg(td, ud2), 'В'), ('ΔU одного конденсатора', dU1, np.ptp(uc1), 'В')])
''')

# ------------------------------------------------------------------ 8
nb.md(r'''
---

# Порівняння схем <a class="anchor" id="comparison"></a>

Значення наведено для ідеальних діодів і сталого струму навантаження (великий дросель), крім однопівперіодної схеми — для активного навантаження.

| Показник | Однопівперіодна | Середня точка | Однофазний міст | Трифазна, $m=3$ | Трифазний міст | 12-пульсна |
|---|---|---|---|---|---|---|
| $U_d$ | $0{,}45U_2$ | $0{,}9U_2$ | $0{,}9U_2$ | $1{,}17U_ф$ | $1{,}35U_л$ | $2{,}7U_л$ (послідовно) |
| Кількість діодів | 1 | 2 | 4 | 3 | 6 | 12 |
| Діодів на шляху струму | 1 | 1 | 2 | 1 | 2 | 4 |
| $U_{зв.max}/U_d$ | 3,14 | 3,14 | 1,57 | 2,09 | 1,05 | 0,52 |
| $I_{VD.сер}/I_d$ | 1 | 1/2 | 1/2 | 1/3 | 1/3 | 1/3 |
| $K_п$ | 1,57 | 0,667 | 0,667 | 0,25 | 0,057 | 0,014 |
| THD струму мережі | — | 48 % | 48 % | — | 31 % | 15 % |
| Застосування | до кількох ват | низька напруга, великий струм | до 3–5 кВт | рідко | приводи, зварювання, 5–500 кВт | потужні приводи, електроліз |
''')
nb.md(nb.box('fact', 'чому міст Ларіонова став стандартом', r'''
Трифазний міст має рідкісне поєднання: зворотна напруга діодів лише на 5 % перевищує вихідну, трансформатор не підмагнічується, пульсації 5,7 % без будь-якого фільтра. Саме такий міст стоїть у кожному автомобільному генераторі, у більшості промислових частотних приводів і тягових підстанцій.
'''))

# ------------------------------------------------------------------ 9
nb.md(r'''
---

# Приклад проєктування вхідного випрямляча <a class="anchor" id="design"></a>

**Завдання.** Вхідний випрямляч зарядного пристрою: мережа 230 В ± 15 %, 50 Гц; наступний імпульсний перетворювач споживає сталу потужність $P$ = 100 Вт і працює за напруги ланки не нижче $U_{min}$ = 220 В. Обрати конденсатор, діоди й термістор.
''')
nb.code(r'''
P, f = 100.0, 50.0; U_lo, U_hi = 230*0.85, 230*1.15; Umin = 220.0

# Крок 1. Ємність за формулою (9) — найгірший випадок: мінімальна мережа
Um_lo = np.sqrt(2)*U_lo
t_z = np.arccos(Umin/Um_lo)/(2*np.pi*f)
C_min = 2*P*(1/(2*f) - t_z)/(Um_lo**2 - Umin**2)
print(f'Крок 1. U_m.min = {Um_lo:.0f} В, час заряду {t_z*1e3:.2f} мс, C ≥ {C_min*1e6:.0f} мкФ')

# Крок 2. Стандартне значення з урахуванням допуску −20 % і старіння
C_nom = 82e-6
print(f'Крок 2. Обираємо C = {C_nom*1e6:.0f} мкФ (мінімум з допуском −20 %: {0.8*C_nom*1e6:.0f} мкФ)')

# Крок 3. Напруга елементів — максимальна мережа
Um_hi = np.sqrt(2)*U_hi
print(f'Крок 3. U_m.max = {Um_hi:.0f} В → конденсатор 400 В, діоди класу 800–1000 В')

# Крок 4. Струми: середній струм ланки та діода
Id_max = P/((Um_lo + Umin)/2)
print(f'Крок 4. I_d ≈ {Id_max:.2f} А, середній струм діода ≈ {Id_max/2:.2f} А → діоди 1 А і більше')

# Крок 5. Термістор: обмежити пусковий струм на рівні 40 А
print(f'Крок 5. R_NTC ≥ {Um_hi/40:.1f} Ом (холодний) → обираємо 10 Ом: I_пуск ≤ {Um_hi/10:.0f} А')
''', hidden=False)
nb.code(r'''
# Перевірка в ngspice: навантаження сталої потужності, мережа 195,5 В, C = 0,8·82 мкФ, мережеві діоди, опір гарячого NTC і мережі 1 Ом
def design_check(U2, C, P=100.0, rs=1.0):
    Um = np.sqrt(2)*U2; c = Circuit('design'); c.include(lib('power')); sin_v(c, 's', 's', 'b', Um); c.V('i', 's', 's1', 0); c.R('s', 's1', 'a', rs)
    diode_bridge(c, n='0', model='D_LINE'); c.R('b', 'b', '0', 1e6); c.V('c', 'p', 'pc', 0); c.C(1, 'pc', '0', C, initial_condition=0.95*Um)
    c.raw_spice += f'Bload p 0 I={P}/max(v(p),100)\n'
    an = tran_checked(c, 0.2, 2e-5); t = np.array(an.time); w = tail(t, 0.02, 1); g = lambda n: np.array(an[n])[w]
    return t[w] - t[w][0], g('p'), np.array(an.branches['vi'])[w], np.array(an.branches['vc'])[w], g('s') - g('b')

fig, axes = plt.subplots(1, 2, figsize=(14, 4.4)); res = {}
for U2, C, col, lab in [(U_lo, 0.8*C_nom, RED, '195,5 В, C = 66 мкФ'), (230, C_nom, BLUE, '230 В, C = 82 мкФ')]:
    t, u, i, ic, us = design_check(U2, C); res[U2] = (t, u, i, ic, us)
    axes[0].plot(t*1e3, u, color=col, label=lab); axes[1].plot(t*1e3, i, color=col, label=lab)
axes[0].axhline(Umin, color=GRAY, ls=':'); axes[0].text(0.2, Umin - 10, '$U_{min}$ = 220 В', color=GRAY); axes[0].set_ylim(205, 340); axes[0].set_ylabel('$u_d$, В'); axes[1].set_ylabel('i мережі, А'); axes[0].legend(loc='upper right', fontsize=9); axes[1].legend(loc='lower left', fontsize=9); [a_.set_xlabel('t, мс') for a_ in axes]
plt.tight_layout(); plt.show()
t, u, i, ic, us = res[U_lo]
def ripple_min(Um, C):                       # мінімум напруги з балансу енергії (9)
    return brentq(lambda x: 2*P*(0.01 - np.arccos(x/Um)/(100*np.pi)) - C*(Um**2 - x**2), 0.6*Um, 0.999*Um)
compare([('U_min при 195,5 В, 66 мкФ', ripple_min(Um_lo, 0.8*C_nom), u.min(), 'В'), ('U_min при 230 В, 82 мкФ', ripple_min(np.sqrt(2)*230, C_nom), res[230][1].min(), 'В')])
Irms_ = rms(t, i); print(f'Мережа 195,5 В: пік струму {np.abs(i).max():.1f} А, діючий {Irms_:.2f} А, струм пульсацій конденсатора {rms(t, ic):.2f} А, λ = {avg(t, us*i)/(rms(t, us)*Irms_):.2f}')
print(f'Втрати на 1 Ом (NTC + мережа): {Irms_**2:.1f} Вт')
''')
nb.md(r'''
**Висновки з прикладу.** Модель дає мінімум напруги трохи нижчий від розрахункового, бо опір мережі й спад на діодах (близько 2 В) у формулі (9) не враховано; запас до 220 В зберігається. Коефіцієнт потужності близько 0,5: для 100 Вт корисної потужності мережа навантажена майже вдвічі більшим струмом, ніж потрібно. Усунути цю ваду можна корекцією коефіцієнта потужності (Лекція 11).
''')
nb.problems('некеровані випрямлячі', [
    (r'Міст з LC-фільтром живиться від обмотки $U_2$ = 60 В, 50 Гц і навантажений на $R_н$ = 12 Ом. Знайти $U_d$, $I_d$, мінімальну індуктивність дроселя та ємність, за якої коефіцієнт пульсацій виходу не перевищує 1 % при $L$ = 30 мГн.',
     r'$U_d = 0{,}9\cdot60 = 54$ В, $I_d = 4{,}5$ А. $L_{кр} = 12/(3\cdot314{,}2) = 12{,}7$ мГн, отже 30 мГн достатньо. Потрібне згладжування $q = 0{,}667/0{,}01 = 66{,}7$. З (12): $C = (q + 1)/((2\omega)^2L) = 67{,}7/(628{,}3^2\cdot0{,}03) = 5{,}7$ мФ. Обираємо 6800 мкФ.'),
    (r'Трифазний міст живиться від мережі 400 В через лінійні дроселі $L_s$ = 0,8 мГн, струм навантаження 60 А. Знайти кут комутації та вихідну напругу.',
     r'$\cos\mu = 1 - \dfrac{2\cdot314{,}2\cdot0{,}8\cdot10^{-3}\cdot60}{565{,}7} = 1 - 0{,}0533 = 0{,}9467$, $\mu = 18{,}8^\circ$. $\Delta U_\mu = 6\cdot50\cdot0{,}8\cdot10^{-3}\cdot60 = 14{,}4$ В. $U_d = 540{,}2 - 14{,}4 = 525{,}8$ В.'),
    (r'Струм мережі блока живлення містить першу гармоніку 1,0 А (діюче), третю 0,8 А, п\'яту 0,5 А, сьому 0,25 А; $\cos\varphi_1 = 0{,}98$. Знайти THD, коефіцієнт потужності та активну потужність при 230 В.',
     r'$THD = \sqrt{0{,}8^2 + 0{,}5^2 + 0{,}25^2}/1 = \sqrt{0{,}9525} = 97{,}6\,\%$. $\lambda = 0{,}98/\sqrt{1 + 0{,}9525} = 0{,}701$. $P = 230\cdot1{,}0\cdot0{,}98 = 225$ Вт, діючий струм $1{,}40$ А.'),
    (r'Випрямляч 230 В має конденсатор 470 мкФ і сумарний опір кола заряду 0,8 Ом. Оцінити найбільший пусковий струм, інтеграл $\int i^2dt$ та опір термістора, що обмежить струм до 30 А.',
     r'$I_{пуск} = 325{,}3/0{,}8 = 407$ А. $\int i^2dt \approx CU_m^2/(2R) = 470\cdot10^{-6}\cdot325{,}3^2/1{,}6 = 31{,}1$ А²с (стала часу 0,38 мс мала порівняно з 5 мс, оцінка коректна). $R_{NTC} \ge 325{,}3/30 - 0{,}8 = 10{,}0$ Ом.')])
nb.questions('фільтри, трифазні схеми, комутація', [
    ('Чому індуктивний фільтр краще працює за великого струму навантаження?', 'Його коефіцієнт згладжування залежить від $m\\omega L/R_н$: що менший $R_н$, то більша частка пульсацій лишається на дроселі.'),
    ('Чому у струмі трифазного моста немає третьої гармоніки?', 'Фазний струм — імпульси $\\pm I_d$ тривалістю 120° з паузами 60°. Множник $\\cos(n\\pi/6)$ у їх ряді Фур\'є дорівнює нулю для непарних $n$, кратних трьом.'),
    ('Чому «внутрішній опір» $3\\omega L_s/\\pi$ не означає втрат потужності?', 'Індуктивність не розсіює енергії. Напруга зменшується через перекриття фаз, а мережа віддає меншу активну потужність за рахунок зсуву струму.'),
    ('Навіщо у 12-пульсному випрямлячі одну обмотку з\'єднують трикутником?', 'Щоб отримати зсув 30° між двома системами напруг. Тоді 5-та і 7-ма гармоніки двох мостів у первинному струмі компенсуються.')])
nb.finish('некеровані випрямлячі та фільтри', r'''
- **$m$-пульсна напруга:** $U_d = U_m\dfrac{m}{\pi}\sin\dfrac{\pi}{m}$, $K_п = \dfrac{2}{m^2 - 1}$.
- **Однофазні схеми:** однопівперіодна $U_d = 0{,}45U_2$; міст і середня точка $U_d = 0{,}9U_2$. Зворотна напруга: міст $U_m$, середня точка $2U_m$.
- **Ємнісний фільтр:** $\Delta U \approx \dfrac{I_d}{2fC}$, $U_d \approx U_m - \Delta U/2$. Менші пульсації означають коротші й вищі імпульси струму, THD > 100 %.
- **Навантаження сталої потужності:** $C \ge \dfrac{2P(1/2f - t_з)}{U_m^2 - U_{min}^2}$.
- **Пуск:** $I_{пуск} = U_m/R_\Sigma$; обмежують термістором NTC або резистором з реле.
- **LC-фільтр:** $q = (m\omega)^2LC - 1$, неперервний струм при $L > R_н/(3\omega)$ (міст).
- **Коефіцієнт потужності:** $\lambda = \cos\varphi_1/\sqrt{1 + THD^2}$; однофазний міст з великим дроселем 0,9, трифазний 0,955, 12-пульсний 0,989.
- **Трифазний міст:** $U_d = 1{,}35U_л$, пульсації 300 Гц, 5,7 %.
- **Комутація:** $\cos\mu = 1 - \dfrac{2\omega L_sI_d}{\sqrt2U_л}$, $\Delta U_\mu = 6fL_sI_d$.
''')
nb.save()
