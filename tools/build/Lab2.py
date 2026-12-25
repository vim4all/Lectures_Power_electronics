from nbgen import Lab

# Спільні помічники (перша комірка зошита) та код розрахунку і моделі
XF = r'''
def transformer(c, name, Lmu, windings, I0=0, Cw=2e-12, Rm=200e3):
    """Трансформатор: ідеальний + індуктивність намагнічування Lmu, приведена до обмотки з N = 1.
    windings — список (початок, кінець, відносна кількість витків). Струм намагнічування — гілка 'v<name>mu'."""
    core = f'{name}_core'
    c.V(f'{name}mu', core, f'{name}_m', 0); c.L(f'{name}mu', f'{name}_m', c.gnd, Lmu, initial_condition=I0)
    c.R(f'{name}m', core, c.gnd, Rm); c.C(f'{name}w', core, c.gnd, Cw)      # втрати в осерді, ємність обмоток
    for k, (a, b, w) in enumerate(windings, 1):
        c.raw_spice += (f'E{name}{k} {name}_x{k} {b} {core} 0 {w}\n'         # напруга обмотки ~ витки
                        f'V{name}{k} {a} {name}_x{k} 0\n'                    # датчик струму обмотки
                        f'F{name}{k} 0 {core} V{name}{k} {w}\n')             # її МРС ~ витки·струм
'''
GET = r'''
def last(an, T, n=2):
    """Останні n періодів: час у мкс від нуля і функція g('вузол' або 'vдатчик')."""
    t = np.array(an.time); m = tail(t, T, n)
    return (t[m] - t[m][0])*1e6, (lambda s: np.array(an[s] if s in an.nodes else an.branches[s])[m])
def table(rows):
    """Рядки (величина, формула, ngspice, одиниця) → порівняння з похибкою."""
    print(f"{'величина':<34}{'формула':>10}{'ngspice':>10}{'похибка':>10}")
    for name, a, b, u in rows:
        err = f'{100*(b - a)/a:+.1f} %' if abs(a) > 1e-12 else '—'
        print(f'{name:<34}{a:>10.4g}{b:>10.4g}{err:>10}  {u}')
'''
DR = r'''
# ---------- допоміжні функції для креслення схем (координати задаються явно) ----------
def wire(d, *pts, color='black'):
    for a, b in zip(pts[:-1], pts[1:]): d.add(elm.Line().endpoints(a, b).color(color))
def dots(d, *pts, color='black'):
    for p in pts: d.add(elm.Dot().at(p).color(color))
def part(d, el, a, b, label=None, loc='top', color='black', **kw):
    e = el.endpoints(a, b).color(color)
    if label: e = e.label(label, loc=loc, **kw)
    d.add(e)
def txt(d, x, y, s, **kw):
    d.add(elm.Label().at((x, y)).theta(0).label(s, **kw))
def winding(d, x, y1, y2, side, label=None, start='top', color='black'):
    """Обмотка між (x, y1) і (x, y2); side: 'L'/'R' — ліворуч/праворуч від осердя; точка — початок обмотки."""
    a, b = ((x, y1), (x, y2)) if side == 'R' else ((x, y2), (x, y1)); s = -1 if side == 'L' else 1
    d.add(elm.Inductor().endpoints(a, b).color(color))
    d.add(elm.Dot(radius=0.09).at((x + s*0.25, y2 - 0.3 if start == 'top' else y1 + 0.3)).color(color))
    if label: txt(d, x + s*0.45, (y1 + y2)/2 - 0.1, label, halign='right' if side == 'L' else 'left', valign='center')
def core(d, x, y1, y2):
    for dx in (-0.08, 0.08): d.add(elm.Line().endpoints((x + dx, y1), (x + dx, y2)).linewidth(2.5))
def hop(d, x, y, horizontal=False, r=0.2):
    """Перехрещення проводів без з'єднання: дужка радіуса r замість відрізка вертикального (горизонтального) проводу."""
    ph = np.linspace(-np.pi/2, np.pi/2, 15); e = elm.Element(); p, q = r*np.sin(ph), r*np.cos(ph)
    e.segments.append(Segment(list(zip(p, q)) if horizontal else list(zip(q, p)))); d.add(e.at((x, y)).theta(0))
def fet(d, x, y, label=None, gate=None, color='black'):
    """МДН-ключ: витік у точці (x, y), стік у (x, y + 2.2), затвор ліворуч."""
    d.add(MosfetD().at((x, y)).anchor('source').theta(0).color(color))
    if label: txt(d, x + 0.8, y + 1.1, label, halign='left', valign='center')
    if gate: txt(d, x - 1.65, y + 1.1, gate, halign='right', valign='center')
'''
VAR = r'''
TYPES = ['flyback', 'forward', 'push-pull', 'півміст', 'міст']
#        Uвх, В  Uвих, В  Iвих, А  fк, кГц
DATA = [(310,    12,      3,       100), (150,  5,   10,   100), (24,   12,  10,   100), (310,  24,  10,   100), (400,  60,   20,   100),
        (150,    5,       4,       100), (310,  24,  5,    100), (12,   150, 0.5,  50),  (310,  12,  15,   80),  (310,  30,   30,   50),
        (60,     15,      2,       150), (60,   12,  8,    150), (36,   24,  8,    100), (400,  60,  5,    100), (400,  28,   40,   100),
        (310,    24,      2,       70),  (100,  5,   15,   120), (24,   200, 1,    50),  (150,  15,  10,   120), (600,  200,  5,    50)]
def variant(k):
    """Вихідні дані варіанта k = 1…20; тип перетворювача чергується через кожні 5 варіантів."""
    U, Uo, Io, f = DATA[k - 1]
    return dict(k=k, type=TYPES[(k - 1) % 5], Uin=U, Uo=Uo, Io=Io, f=f*1e3)
'''
CALC = r'''
def design(p):
    """Розрахунок перетворювача: n, D, індуктивності, ємність, напруги і струми ключів."""
    U, Uo, Io, f, kind = p['Uin'], p['Uo'], p['Io'], p['f'], p['type']; q = dict(R=Uo/Io)
    if kind == 'flyback':
        q['D'] = D = 0.35                                          # обраний коефіцієнт заповнення
        q['n'] = n = Uo*(1 - D)/(U*D)                              # n = N2/N1
        Im = n*Io/(1 - D); dI = 0.4*Im                             # середній струм Lм і його розмах 40 %
        q['Lmu'] = U*D/(dI*f); q['C'] = Io*D/(0.01*Uo*f)           # ΔUвих = 1 %
        q.update(Im=Im, dI=dI, Iqm=Im + dI/2, Iq=np.sqrt(D*(Im**2 + dI**2/12)), Uq=U + Uo/n, Uvd=Uo + n*U, Ur=Uo/n)
        return q
    q['D'] = D = 0.4
    U1 = U/2 if kind == 'півміст' else U                           # амплітуда напруги первинної обмотки
    De, fr = (D, f) if kind == 'forward' else (2*D, 2*f)           # заповнення і частота імпульсів на вході фільтра
    q['n'] = n = Uo/(U1*De); dI = 0.2*Io                           # розмах струму дроселя 20 %
    q['L'] = Uo*(1 - De)/(dI*fr); q['C'] = dI/(8*fr*0.01*Uo)       # ΔUвих = 1 %
    q['Lmu'] = U1*D/(0.05*n*Io*f)                                  # розмах iм — 5 % приведеного струму
    dm = 0.05*n*Io; Imu = dm if kind == 'forward' else dm/2
    q.update(dI=dI, Iqm=n*(Io + dI/2) + Imu, Iq=np.sqrt(D*((n*Io + (Imu if kind == 'forward' else 0)/2)**2 + (n*dI + dm)**2/12)), Uq=(1 if kind in ('півміст', 'міст') else 2)*U,
             Uvd=(1 if kind == 'forward' else 2)*n*U1, Ur=U, U1=U1, De=De, fr=fr)
    if kind == 'півміст': q['Cd'] = n*Io*D/(0.05*U*f)              # розмах напруги дільника 5 % від Uвх/2
    return q
'''
SIM = r'''
def steady(p, q, D, R):
    """Усталений режим за формулами: вихідна напруга, режим, найменший струм і розмах струму дроселя (або Lм)."""
    if p['type'] == 'flyback':
        ccm = 2*q['Lmu']*q['n']**2*p['f']/R >= (1 - D)**2; dI = p['Uin']*D/(q['Lmu']*p['f'])
        Uo = q['n']*p['Uin']*D/(1 - D) if ccm else p['Uin']*D*np.sqrt(R/(2*q['Lmu']*p['f']))
        return dict(Uo=Uo, ccm=ccm, dI=dI, Imin=q['n']*Uo/R/(1 - D) - dI/2 if ccm else 0.0)
    De = D*q['De']/q['D']; K = 2*q['L']*q['fr']/R; Ue = q['n']*q['U1']; ccm = K >= 1 - De
    Uo = Ue*De if ccm else 2*Ue/(1 + np.sqrt(1 + 4*K/De**2)); dI = (Ue - Uo)*De/(q['L']*q['fr'])
    return dict(Uo=Uo, ccm=ccm, dI=dI, Imin=Uo/R - dI/2 if ccm else 0.0)

def simulate(p, q, D=None, R=None, leak=0.0, clamp=None, N=100, M=200, last_n=2, cw=6e-10):
    """Модель перетворювача варіанта p з параметрами q. leak = Lσ/Lм; clamp = (Rсн, Cсн, Uсн) — RCD-снабер."""
    D, R = D or q['D'], R or q['R']; kind, U, n, f = p['type'], p['Uin'], q['n'], p['f']; T = 1/f; s = steady(p, q, D, R)
    c = Circuit(kind); c.include(lib('power')); Y = q['Iqm']/U       # провідність для масштабування паразитних елементів
    c.V('in', 'in', c.gnd, U); pwm(c, 'g1', 'g1', D, f); pwm(c, 'g2', 'g2', D, f, phase=0.5)
    def switch(k, a, b, gate, diode=True):
        c.S(k, a, f'q{k}', gate, c.gnd, model='SW_10M'); c.V(f'q{k}', f'q{k}', b, 0)
        if diode: c.D(f'q{k}', b, a, model='D_IDEAL')
    def leakage(a, b, name):                                         # індуктивність розсіювання між a і b (або з'єднання)
        if leak: c.L(name, a, b, leak*q['Lmu'], initial_condition=0)
        else: c.V(name, a, b, 0)
    Uo0 = s['Uo']; mu0 = 0.0; drains = ['a']
    if kind == 'flyback':
        leakage('in', 'p', 'sk'); W = [('p', 'a', 1), (c.gnd, 's1', n)]; switch(1, 'a', c.gnd, 'g1', False); mu0 = s['Imin']
    elif kind == 'forward':
        leakage('in', 'p', 'sk'); W = [('p', 'a', 1), (c.gnd, 'r', 1), ('s1', c.gnd, n)]; switch(1, 'a', c.gnd, 'g1', False); c.D('r', 'r', 'in', model='D_IDEAL')
    elif kind == 'push-pull':
        leakage('a', 'p', 'sk'); leakage('b', 'pb', 'sm'); W = [('in', 'p', 1), ('pb', 'in', 1), ('s1', c.gnd, n), (c.gnd, 's2', n)]; switch(1, 'a', c.gnd, 'g1'); switch(2, 'b', c.gnd, 'g2'); drains = ['a', 'b']
    else:
        leakage('a', 'p', 'sk'); W = [('p', 'b', 1), ('s1', c.gnd, n), (c.gnd, 's2', n)]; switch(1, 'in', 'a', 'g1'); switch(2, 'a', c.gnd, 'g2')
        if kind == 'міст': switch(3, 'in', 'b', 'g2'); switch(4, 'b', c.gnd, 'g1'); drains = ['a', 'b']
        else:
            du = n*Uo0/R*D*T/(2*q['Cd']); c.C(1, 'in', 'b', q['Cd'], initial_condition=U/2 + du/2); c.C(2, 'b', c.gnd, q['Cd'], initial_condition=U/2 - du/2)
    if kind not in ('flyback', 'forward'): mu0 = -q['U1']*D/(2*q['Lmu']*f)
    if leak:                                                          # ємність ключа і демпфувальне RC-коло
        Coss = 30e-12 if U >= 100 else 300e-12; Zs = np.sqrt(leak*q['Lmu']/Coss)
        for x in drains: c.C('o' + x, x, c.gnd, Coss); c.C('z' + x, x, 'z' + x, Coss/2); c.R('z' + x, 'z' + x, c.gnd, Zs)
    if clamp:
        Rc, Cc, Uc = clamp; c.C('cl', 'cl', 'in', Cc, initial_condition=Uc); c.R('cl', 'cl', 'in', Rc)
        for x in drains: c.D('c' + x, x, 'cl', model='D_IDEAL')
    if kind == 'flyback':
        transformer(c, 'T', q['Lmu'], W, I0=mu0, Cw=cw*Y, Rm=600/Y); c.D(1, 's1', 'x', model='D_IDEAL'); c.V('l', 'x', 'o', 0); Uo0 += Uo0/R*D*T/(2*q['C'])
    else:
        transformer(c, 'T', q['Lmu'], W, I0=mu0, Cw=cw*Y, Rm=600/Y); c.D(1, 's1', 'x', model='D_IDEAL'); c.D(2, c.gnd if kind == 'forward' else 's2', 'x', model='D_IDEAL')
        c.V('l', 'x', 'y', 0); c.L(1, 'y', 'o', q['L'], initial_condition=s['Imin'])
    c.C(9, 'o', c.gnd, q['C'], initial_condition=Uo0); c.R(9, 'o', c.gnd, R)
    for m in (1, 1.37, 1.9, 2.7):                                      # зрідка ngspice не збігається — повторюємо з дрібнішим кроком
        try: an = tran_checked(c, N*T, T/(m*M), start_time=(N - last_n - 1)*T); break
        except (IndexError, RuntimeError):
            if m > 2 and cw > 1e-9: raise
    else: return simulate(p, q, D, R, leak, clamp, N, M, last_n, cw=6e-9)     # ще раз — з більшою ємністю обмоток
    t, g = last(an, T, last_n)
    return t, g, s
'''
SNUB = r'''
def snubber(p, q, leak):
    """RCD-снабер: розрахункові Uсн, Pсн, Rсн, Cсн і напруга U2, уточнена з урахуванням ємності ключа Coss."""
    Ls = leak*q['Lmu']; U, Ur, f = p['Uin'], q['Ur'], p['f']; m = 2 if p['type'] == 'push-pull' else 1
    k = (lambda u: u/(u - Ur)) if p['type'] == 'flyback' else (lambda u: 1.0)     # у flyback енергію додає ще й Lм
    P = lambda u: 0.5*Ls*q['Iqm']**2*f*k(u)*m
    Uc = 1.5*Ur; R = Uc**2/P(Uc); Coss = 1.5*(30e-12 if U >= 100 else 300e-12)
    u = np.linspace(1.02*Ur, 1.6*Ur, 2000)
    bal = np.array([x**2/R - P(x) + 0.5*Coss*(U + x)**2*f*m for x in u])           # баланс: розсіяне − надійшло + забрала ємність
    return dict(Ls=Ls, Uc=Uc, P=P(Uc), R=R, C=P(Uc)/(0.05*Uc**2*f), U2=u[np.argmin(abs(bal))])
'''

nb = Lab('2')
nb.header(['Ознайомитися з принципом дії перетворювачів з гальванічною розв\'язкою: зворотноходового, прямоходового, push-pull, півмостового та мостового',
           'Розрахувати перетворювач за даними варіанта: коефіцієнт трансформації, індуктивності, ємність, напруги й струми ключів',
           'Побудувати модель перетворювача в PySpice/ngspice, зняти осцилограми і порівняти їх із розрахунком',
           'Дослідити вплив індуктивності розсіювання і снабера, навантажувальну та регулювальну характеристики'])
nb.toc([(0, 'Короткі теоретичні відомості', 'theory'), (1, 'Розрахункові співвідношення', 'formulas'), (1, 'Режим переривчастих струмів', 'dcm'), (1, 'Індуктивність розсіювання', 'leak'),
        (0, 'Вихідні дані варіанта', 'variants'), (0, 'Порядок виконання роботи', 'work'),
        (1, '1. Розрахунок перетворювача', 'calc'), (1, '2. Схема перетворювача', 'scheme'), (1, '3. Модель і осцилограми усталеного режиму', 'model'),
        (1, '4. Порівняння розрахунку з моделюванням', 'compare'), (1, '5. Вплив індуктивності розсіювання і снабера', 'snubber'),
        (1, '6. Навантажувальна характеристика', 'load'), (1, '7. Регулювальна характеристика', 'reg'), (1, '8. Інтерактивне дослідження', 'demo'),
        (0, 'Вимоги до звіту', 'report'), (0, 'Контрольні запитання', 'questions'), (0, 'Висновки', 'conclusions'), (0, 'Рекомендована література', 'references')])
nb.setup(XF + GET + DR)

nb.md(r'''
---

# Короткі теоретичні відомості <a class="anchor" id="theory"></a>

Трансформатор у перетворювачі напруги забезпечує безпеку, узгоджує рівні напруг і дає змогу працювати зі зручним коефіцієнтом заповнення $D$. Докладно ці схеми розглянуто в **Лекції 8**; тут зібрано лише те, що потрібне для роботи.

- **Однотактні** схеми мають один ключ, а струм намагнічування $i_м$ не змінює знака. У *зворотноходовому* (flyback) перетворювачі осердя накопичує енергію, поки ключ відкритий, і віддає її на вихід, коли ключ закритий. У *прямоходовому* (forward) енергія передається одразу, а осердя розмагнічує додаткова обмотка $N_3 = N_1$.
- **Двотактні** схеми (push-pull, півмостова, мостова) прикладають до трансформатора імпульси змінної полярності; розмагнічування відбувається автоматично, а частота пульсацій на вихідному фільтрі дорівнює $2f_к$.

Скрізь $n = N_2/N_1$, як у Лекції 8 (**увага:** у Лекції 3 використано обернене означення $N_1/N_2$; для схем із середньою точкою $N_2$ — *половина* вторинної обмотки), $D$ — коефіцієнт заповнення **одного** ключа.

## Розрахункові співвідношення <a class="anchor" id="formulas"></a>

| Величина | Flyback | Forward | Push-pull | Півміст | Міст |
|---|---|---|---|---|---|
| Напруга первинної обмотки $U_1$ | $U_{вх}$ | $U_{вх}$ | $U_{вх}$ | $U_{вх}/2$ | $U_{вх}$ |
| Вихідна напруга (РНС) | $nU_{вх}\dfrac{D}{1-D}$ | $nDU_{вх}$ | $2nDU_{вх}$ | $nDU_{вх}$ | $2nDU_{вх}$ |
| Граничне $D$ | — | 0,5 | 0,5 | 0,5 | 0,5 |
| Напруга закритого ключа | $U_{вх} + \dfrac{U_{вих}}{n}$ | $2U_{вх}$ | $2U_{вх}$ | $U_{вх}$ | $U_{вх}$ |
| Струм ключа (без пульсацій) | $\dfrac{nI_{вих}}{1-D}$ | $nI_{вих}$ | $nI_{вих}$ | $nI_{вих}$ | $nI_{вих}$ |
| Зворотна напруга діода | $U_{вих} + nU_{вх}$ | $nU_{вх}$ | $2nU_1$ | $2nU_1$ | $2nU_1$ |

**Індуктивність.** Для flyback задають розмах струму намагнічування $\Delta I_м$, для решти схем — розмах струму вихідного дроселя $\Delta I_L$:

$$L_м = \frac{U_{вх}D}{\Delta I_м f_к} \;\text{(flyback)}, \qquad L = \frac{U_{вих}(1-D)}{\Delta I_Lf_к} \;\text{(forward)}, \qquad L = \frac{U_{вих}(1-2D)}{2\Delta I_Lf_к} \;\text{(двотактні)}.$$

**Вихідна ємність:**

$$C = \frac{I_{вих}D}{\Delta U_{вих}f_к} \;\text{(flyback)}, \qquad C = \frac{\Delta I_L}{8f_{п}\Delta U_{вих}}, \quad f_п = f_к \text{ або } 2f_к \;\text{(решта)}.$$

## Режим переривчастих струмів <a class="anchor" id="dcm"></a>

За малого навантаження струм дроселя (або $L_м$ у flyback) спадає до нуля, і вихідна напруга починає залежати від $R_н$:

$$U_{вих} = U_{вх}D\sqrt{\frac{R_н}{2L_м f_к}} \;\text{(flyback)}, \qquad U_{вих} = \frac{2nU_1}{1 + \sqrt{1 + 4K/D_е^2}}, \quad K = \frac{2Lf_п}{R_н} \;\text{(решта)},$$

де $D_е = D$ для прямоходової схеми та $2D$ для двотактних. Режим переривчастих струмів (РПС) настає, якщо $K < 1 - D_е$; для flyback — якщо $2L_м n^2f_к/R_н < (1-D)^2$.

## Індуктивність розсіювання <a class="anchor" id="leak"></a>

Частина потоку зчеплена лише з однією обмоткою. Їй відповідає індуктивність $L_\sigma$, увімкнена послідовно з первинною обмоткою. Вона має два наслідки.

1. **Викид напруги** на ключі під час вимикання (flyback, forward, push-pull). Його обмежує RCD-снабер із напругою $U_{сн}$:

$$P_{сн} = \frac{L_\sigma I_{VT.max}^2f_к}{2}k, \qquad R_{сн} = \frac{U_{сн}^2}{P_{сн}}, \qquad C_{сн} = \frac{1}{0{,}05R_{сн}f_к},$$

де $k = \dfrac{U_{сн}}{U_{сн} - U_{вих}/n}$ для flyback, $k = 1$ для forward і $k = 2$ для push-pull (два вимикання за період). У півмостовій та мостовій схемах енергію $L_\sigma$ повертають у джерело зворотні діоди ключів, і снабер не потрібен.

2. **Втрата заповнення**: після вмикання ключа струм первинної обмотки наростає до $nI_{вих}$ за скінченний час, тому (крім flyback) ефективне заповнення зменшується на $\Delta D = L_\sigma nI_{вих}f_к/U_1$.
''')

ns = {}; exec(VAR, ns)
rows = '\n'.join('| {k} | {type} | {Uin} | {Uo} | {Io} | {f} |'.format(**{**ns['variant'](k), 'f': int(ns['variant'](k)['f']/1e3), 'Io': str(ns['variant'](k)['Io']).replace('.', ',')}) for k in range(1, 21))
nb.md('''
---

# Вихідні дані варіанта <a class="anchor" id="variants"></a>

Номер варіанта — порядковий номер у списку групи.

| Варіант | Тип перетворювача | $U_{вх}$, В | $U_{вих}$, В | $I_{вих}$, А | $f_к$, кГц |
|:--:|:--|:--:|:--:|:--:|:--:|
''' + rows + r'''

**Спільні дані:** допустимі пульсації вихідної напруги 1 %; розмах струму $L_м$ у flyback — 40 % від середнього, розмах струму вихідного дроселя в решті схем — 20 % від $I_{вих}$; розмах струму намагнічування — 5 % від $nI_{вих}$; індуктивність розсіювання — 1 % від $L_м$ для flyback (осердя із зазором) і 0,25 % для решти.

Запишіть номер свого варіанта в комірку нижче та виконайте всі комірки зошита (*Run → Run All Cells*).
''')
nb.code('VARIANT = 1      # <-- номер варіанта, 1…20', hidden=False)
nb.code(VAR + r'''
p = variant(VARIANT); LEAK = 0.01 if p['type'] == 'flyback' else 0.0025
print(f"Варіант {p['k']}: {p['type']};  Uвх = {p['Uin']} В, Uвих = {p['Uo']} В, Iвих = {p['Io']} А, fк = {p['f']/1e3:.0f} кГц, Pвих = {p['Uo']*p['Io']:.0f} Вт")
''')
nb.md(r'''
---

# Порядок виконання роботи <a class="anchor" id="work"></a>

## 1. Розрахунок перетворювача <a class="anchor" id="calc"></a>

Спочатку розрахуйте перетворювач **вручну** за формулами з теоретичної частини, прийнявши $D = 0{,}35$ для flyback і $D = 0{,}4$ для решти схем. Далі порівняйте свої результати з тими, що дає функція `design()`.
''')
nb.code(CALC + r'''
q = design(p)
def show_design(p, q):
    fb = p['type'] == 'flyback'; ind = lambda x: f'{x*1e6:.4g} мкГн' if x < 1e-3 else f'{x*1e3:.4g} мГн'
    print(f"Коефіцієнт заповнення           D = {q['D']}"); print(f"Коефіцієнт трансформації        n = N2/N1 = {q['n']:.4g}   (1/n = {1/q['n']:.4g})")
    print(f"Опір навантаження               Rн = {q['R']:.4g} Ом"); print(f"Індуктивність намагнічування    Lм = {ind(q['Lmu'])}")
    if fb: print(f"Середній струм Lм і розмах      Iм = {q['Im']:.3g} А, ΔIм = {q['dI']:.3g} А")
    else: print(f"Вихідний дросель                L = {ind(q['L'])}, ΔI = {q['dI']:.3g} А")
    print(f"Вихідна ємність                 C = {q['C']*1e6:.3g} мкФ")
    if 'Cd' in q: print(f"Конденсатори дільника           C1 = C2 = {q['Cd']*1e6:.3g} мкФ")
    print(f"Ключ: піковий / діючий струм    {q['Iqm']:.3g} А / {q['Iq']:.3g} А;  напруга {q['Uq']:.4g} В"); print(f"Діод: зворотна напруга          {q['Uvd']:.4g} В")
show_design(p, q)
''', hidden=False)
nb.md(r'''
**Завдання.** 1) Перевірте розрахунок $n$, $L$ (або $L_м$) та $C$ вручну. 2) Оберіть зі стандартного ряду найближчі більші значення індуктивності та ємності. 3) Запропонуйте допустиму напругу ключа й діода із запасом 20…30 %.

## 2. Схема перетворювача <a class="anchor" id="scheme"></a>

Комірка креслить схему для типу перетворювача вашого варіанта. Точками позначено початки обмоток.
''')
nb.code(r'''
def draw_output(d, x, y1, y2, xs):
    """LC-фільтр і навантаження: від (x, y2) праворуч; нижній провід на рівні y1 починається з xs."""
    part(d, elm.Inductor(), (x, y2), (x + 2.4, y2), '$L$'); wire(d, (x + 2.4, y2), (x + 4.6, y2)); wire(d, (xs, y1), (x + 4.6, y1)); draw_load(d, x + 2.4, y1, y2)
def draw_load(d, x, y1, y2):
    dots(d, (x, y1), (x, y2)); ym = (y1 + y2)/2
    part(d, elm.Capacitor(), (x, y2), (x, y1)); txt(d, x - 0.45, ym, '$C$', halign='right', valign='center'); part(d, elm.Resistor(), (x + 2.2, y2), (x + 2.2, y1)); txt(d, x + 2.6, ym, '$R_н$', halign='left', valign='center')
def draw_secondary(d, x):
    """Вторинна обмотка із середньою точкою та випрямляч праворуч від осердя x (висота 1…5)."""
    core(d, x, 1, 5); xw = x + 0.6; xo = xw + 2.6
    winding(d, xw, 3, 5, 'R', '$N_2$'); winding(d, xw, 1, 3, 'R', '$N_2$'); dots(d, (xw, 3)); wire(d, (xw, 5), (xw, 5.5)); wire(d, (xw, 1), (xw, 0.5))
    part(d, elm.Diode(), (xw, 5.5), (xo, 5.5), '$VD_1$'); part(d, elm.Diode(), (xw, 0.5), (xo, 0.5), '$VD_2$', 'bottom'); wire(d, (xo, 0.5), (xo, 2.8)); hop(d, xo, 3); wire(d, (xo, 3.2), (xo, 5.5)); dots(d, (xo, 5.5)); wire(d, (xw, 3), (xo - 0.2, 3)); draw_output(d, xo, 3, 5.5, xo - 0.2)

def draw_scheme(kind):
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        if kind in ('flyback', 'forward'):
            part(d, EMF(), (0, 0), (0, 5), '$U_{вх}$'); wire(d, (0, 5), (5.2, 5)); wire(d, (0, 0), (5.2, 0))
            winding(d, 5.2, 2.6, 5, 'L', '$N_1$'); wire(d, (5.2, 2.6), (5.2, 2.2)); fet(d, 5.2, 0, '$VT$', '$u_З$'); core(d, 5.8, 2.6, 5)
            winding(d, 6.4, 2.6, 5, 'R', '$N_2$', start='bottom' if kind == 'flyback' else 'top'); part(d, elm.Diode(), (6.4, 5), (8.6, 5), '$VD_1$')
            if kind == 'flyback': wire(d, (8.6, 5), (11.2, 5)); wire(d, (6.4, 2.6), (11.2, 2.6)); draw_load(d, 9, 2.6, 5)
            else:
                dots(d, (2.2, 5), (2.2, 0), (8.6, 5), (8.6, 2.6)); part(d, elm.Diode(), (2.2, 2.6), (2.2, 5)); txt(d, 1.7, 3.9, '$VD_3$', halign='right', valign='center')
                winding(d, 2.2, 0.6, 2.6, 'L', '$N_3$', start='bottom'); wire(d, (2.2, 0), (2.2, 0.6)); d.add(elm.Line().endpoints((2.68, 0.6), (2.68, 2.6)).linewidth(2.5))
                part(d, elm.Diode(), (8.6, 2.6), (8.6, 5)); txt(d, 8.15, 3.8, '$VD_2$', halign='right', valign='center'); draw_output(d, 8.6, 2.6, 5, 6.4)
        elif kind == 'push-pull':
            winding(d, 5, 3, 5, 'L', '$N_1$'); winding(d, 5, 1, 3, 'L', '$N_1$'); dots(d, (5, 3), (0.8, -2)); part(d, EMF(), (-2.2, -2), (-2.2, 3), '$U_{вх}$'); wire(d, (-2.2, 3), (5, 3)); wire(d, (-2.2, -2), (5, -2))
            wire(d, (5, 5), (5, 5.5), (0.8, 5.5), (0.8, 3.2)); hop(d, 0.8, 3); wire(d, (0.8, 2.8), (0.8, 0.2)); fet(d, 0.8, -2, '$VT_1$', '$u_{З1}$'); wire(d, (5, 1), (5, 0.2)); fet(d, 5, -2, '$VT_2$', '$u_{З2}$'); draw_secondary(d, 5.6)
        else:
            legs = [(-0.4, 1, 2), (4, 3, 4)] if kind == 'міст' else [(3.2, 1, 2)]; xl = legs[-1][0]; xs = -3.2 if kind == 'міст' else -2.4
            part(d, EMF(), (xs, 0), (xs, 6), '$U_{вх}$'); wire(d, (xs, 6), (xl, 6)); wire(d, (xs, 0), (xl, 0))
            for x, a, b in legs:
                wire(d, (x, 6), (x, 5.6)); fet(d, x, 3.4, f'$VT_{a}$', f'$u_{{З{a}}}$'); wire(d, (x, 3.4), (x, 2.6)); fet(d, x, 0.4, f'$VT_{b}$', f'$u_{{З{b}}}$'); wire(d, (x, 0.4), (x, 0)); dots(d, (x, 3))
            if kind == 'міст':
                dots(d, (-0.4, 6), (-0.4, 0)); wire(d, (-0.4, 3), (1.6, 3), (1.6, 5.8)); hop(d, 1.6, 6); wire(d, (1.6, 6.2), (1.6, 6.7), (6.8, 6.7), (6.8, 4)); wire(d, (4, 3), (5.6, 3), (5.6, 2), (6.8, 2)); winding(d, 6.8, 2, 4, 'L', '$N_1$'); draw_secondary(d, 7.4)
            else:
                x = -0.4; dots(d, (x, 6), (x, 0), (x, 3)); part(d, elm.Capacitor(), (x, 6), (x, 3)); part(d, elm.Capacitor(), (x, 3), (x, 0)); txt(d, x - 0.45, 4.5, '$C_1$', halign='right', valign='center'); txt(d, x - 0.45, 1.5, '$C_2$', halign='right', valign='center')
                wire(d, (3.2, 3), (4.6, 3), (4.6, 4), (6, 4)); winding(d, 6, 2, 4, 'L', '$N_1$'); wire(d, (6, 2), (6, -0.7), (0.9, -0.7), (0.9, -0.2)); hop(d, 0.9, 0); wire(d, (0.9, 0.2), (0.9, 3), (x, 3)); draw_secondary(d, 6.6)

if SCHEMDRAW_AVAILABLE: draw_scheme(p['type'])
''')
nb.md(r'''
## 3. Модель і осцилограми усталеного режиму <a class="anchor" id="model"></a>

Функція `simulate()` складає схему для ngspice: ключі — ідеалізовані (10 мОм) зі зворотними діодами, діоди майже ідеальні, трансформатор — ідеальний з $L_м$ (функція `transformer()` з першої комірки). Розрахунок починається з теоретичних початкових умов і триває 100 періодів, а на графіки виводяться два останні.
''')
nb.code(SIM)
nb.code(r'''
t_s, g_s, th_s = simulate(p, q); fb = p['type'] == 'flyback'
u1 = {'півміст': lambda g: g('a') - g('b'), 'міст': lambda g: g('a') - g('b')}.get(p['type'], lambda g: g('in') - g('a'))
fig, ax = plt.subplots(4, 1, figsize=(9.5, 9), sharex=True)
ax[0].plot(t_s, u1(g_s), color='#2563eb'); ax[0].axhline(0, color='k', lw=.8); ax[0].set_ylabel('$u_1$, В'); ax[0].set_title(f"Варіант {p['k']}: {p['type']}, {p['Uin']} В → {p['Uo']} В, {p['Io']} А")
ax[1].plot(t_s, g_s('vq1'), color='#dc2626', label='$i_{VT1}$')
if p['type'] not in ('flyback', 'forward'): ax[1].plot(t_s, g_s('vq2'), color='#f59e0b', label='$i_{VT2}$')
ax[1].plot(t_s, g_s('vtmu'), '--', color='gray', lw=1.3, label='$i_м$'); ax[1].set_ylabel('А'); ax[1].legend(loc='upper right'); ax[1].set_ylim(min(-0.1*q['Iqm'], 1.3*g_s('vtmu').min()), 1.3*q['Iqm'])
ax[2].plot(t_s, g_s('vl'), color='#16a34a', label='$i_{VD}$' if fb else '$i_L$'); ax[2].axhline(p['Io'], color='gray', ls=':', label='$I_{вих}$'); ax[2].set_ylabel('А'); ax[2].legend(loc='upper right')
if fb: ax[2].set_ylim(-0.1*q['Iqm']/q['n'], 1.3*q['Iqm']/q['n'])
ax[3].plot(t_s, g_s('o'), color='#7c3aed'); ax[3].set_ylabel('$u_{вих}$, В'); ax[3].set_xlabel('t, мкс'); ax[3].ticklabel_format(axis='y', useOffset=False)
plt.tight_layout(); plt.show()
''')
nb.md(r'''
**Завдання.** На осцилограмах позначте інтервали відкритого стану ключів, передачі енергії на вихід і розмагнічування осердя. Перевірте, що площі під додатною та від'ємною частинами $u_1$ однакові.

## 4. Порівняння розрахунку з моделюванням <a class="anchor" id="compare"></a>
''')
nb.code(r'''
m_s = 'vtmu' if fb else 'vl'
table([('Вихідна напруга', p['Uo'], avg(t_s, g_s('o')), 'В'), ('Пульсації вихідної напруги', 0.01*p['Uo'], np.ptp(g_s('o')), 'В'),
       ('Розмах струму Lм' if fb else 'Розмах струму дроселя L', q['dI'], np.ptp(g_s(m_s)), 'А'), ('Піковий струм ключа', q['Iqm'], np.percentile(g_s('vq1'), 99), 'А'),
       ('Діючий струм ключа', q['Iq'], rms(t_s, g_s('vq1')), 'А'), ('Напруга закритого ключа', q['Uq'], g_s('a').max(), 'В'),
       ('Середній вхідний струм', p['Uo']*p['Io']/p['Uin'], avg(t_s, -g_s('vin')), 'А')])
''')
nb.md(r'''
Для пікового струму взято 99-й процентиль, щоб виключити вузькі сплески перезаряду паразитних ємностей. Розбіжність не повинна перевищувати кількох відсотків: у моделі є опори ключів і спади на діодах, яких немає у формулах.

## 5. Вплив індуктивності розсіювання і снабера <a class="anchor" id="snubber"></a>

Додамо до трансформатора $L_\sigma$, а до ключів — вихідну ємність (30 пФ за $U_{вх} \ge 100$ В, інакше 300 пФ). Для flyback, forward і push-pull порівняємо напругу ключа без снабера і зі снабером, розрахованим на $U_{сн} = 1{,}5U_{вих}/n$ (flyback) або $1{,}5U_{вх}$. Для мостових схем переконаємося, що зворотні діоди обмежують напругу без снабера.
''')
nb.code(SNUB + r'''
sn = snubber(p, q, LEAK); bridge = p['type'] in ('півміст', 'міст'); opts = dict(leak=LEAK, M=800, last_n=1)
t0, g0, _ = simulate(p, q, N=60, **opts); fig, ax = plt.subplots(1, 2, figsize=(13, 4.2)); ax[0].plot(t0, g0('a'), color='#dc2626', lw=1.3, label='без снабера')
if not bridge:
    tk, gk, _ = simulate(p, q, clamp=(sn['R'], sn['C'], sn['Uc']), **opts); ax[0].plot(tk, gk('a'), color='#2563eb', label='зі снабером'); Uk = avg(tk, gk('cl') - gk('in'))
ax[0].axhline(q['Uq'], color='gray', ls=':', label='без розсіювання (формула)'); ax[0].set_xlabel('t, мкс'); ax[0].set_ylabel('$u_{VT2}$, В' if bridge else '$u_{VT1}$, В'); ax[0].legend(fontsize=9); ax[0].set_title('Напруга ключа ' + ('VT2 (нижній)' if bridge else 'VT1'))
ax[1].plot(t_s, g_s('vq1'), color='gray', ls='--', label='$L_\\sigma = 0$'); ax[1].plot(t0, g0('vq1'), color='#dc2626', label='$L_\\sigma > 0$'); ax[1].set_xlim(0, t0[-1]); ax[1].set_ylim(-0.3*q['Iqm'], 1.6*q['Iqm']); ax[1].set_xlabel('t, мкс'); ax[1].set_ylabel('$i_{VT1}$, А'); ax[1].legend(fontsize=9); ax[1].set_title('Струм ключа VT1'); plt.tight_layout(); plt.show()
print(f"Lσ = {sn['Ls']*1e6:.3g} мкГн; найбільша напруга ключа без снабера {g0('a').max():.0f} В (без розсіювання {q['Uq']:.0f} В)")
if not bridge:
    print(f"Снабер: Uсн = {sn['Uc']:.0f} В, Pсн = {sn['P']:.2f} Вт ({100*sn['P']/(p['Uo']*p['Io']):.1f} % вихідної потужності), Rсн = {sn['R']:.3g} Ом, Cсн = {sn['C']*1e9:.3g} нФ")
    table([('Uсн (розрахунок)', sn['Uc'], Uk, 'В'), ('Uсн з урахуванням ємності ключа', sn['U2'], Uk, 'В'), ('Найбільша напруга ключа', p['Uin'] + sn['Uc'], gk('a').max(), 'В')])
if not fb: dD = sn['Ls']*q['n']*p['Io']*p['f']/q['U1']; table([('Вихідна напруга з Lσ', p['Uo']*(1 - dD/q['D']), avg(t0, g0('o')), 'В')]); print(f'Втрата заповнення ΔD = {dD:.4f}')
''')
nb.md(r'''
Напруга снабера в моделі менша за розрахункову: частину енергії розсіювання забирає вихідна ємність ключа, тому формула дає запас. Найпомітніше це в прямоходовій схемі за високої вхідної напруги (до 15…18 %), бо струм там малий, а напруга велика. Другий рядок таблиці враховує цю енергію ($\frac12C_{вих}(U_{вх}+U_{сн})^2$ за кожне вимикання); залишок у 3…8 % спричиняють ємність обмоток і дещо менший піковий струм, адже $L_\sigma$ сповільнює його наростання. Без снабера розрахована напруга може в кілька разів перевищити $U_{вх}$ — справжній ключ при цьому перейде в режим лавинного пробою або вийде з ладу.

**Завдання** (flyback, forward, push-pull). Повторіть моделювання для вдвічі меншого та вдвічі більшого $R_{сн}$ і поясніть зміну напруги та втрат. **Завдання** (півміст, міст). Збільште `LEAK` у 4 рази і порівняйте зменшення вихідної напруги з формулою для $\Delta D$.

## 6. Навантажувальна характеристика <a class="anchor" id="load"></a>

Знімемо залежність $U_{вих}(I_{вих})$ за сталого $D$. Точки — моделювання, лінія — формули для РНС і РПС.
''')
nb.code(r'''
k_load = np.array([0.03, 0.06, 0.12, 0.25, 0.5, 0.75, 1.0, 1.25]); U_l = []
for k in k_load:
    t, g, s = simulate(p, q, R=q['R']/k, N=120); U_l.append((avg(t, g('o')), s['Uo'], s['ccm'], q['R']/k))
I_x = np.logspace(-2, 0.15, 200); Uth = np.array([steady(p, q, q['D'], q['R']/k)['Uo'] for k in I_x]); Ith = Uth/(q['R']/I_x)
fig, ax = plt.subplots(figsize=(8.5, 4.3)); ax.plot(Ith, Uth, color='#2563eb', label='формули'); ax.plot([a/r for a, b, m, r in U_l], [a for a, b, m, r in U_l], 'o', color='#dc2626', ms=8, label='ngspice')
ax.set_xlabel('$I_{вих}$, А'); ax.set_ylabel('$U_{вих}$, В'); ax.set_xlim(0, 1.3*p['Io']); ax.set_ylim(0, 1.1*max(max(a for a, *_ in U_l), p['Uo'])); ax.legend(); ax.set_title(f"Навантажувальна характеристика, D = {q['D']}"); plt.tight_layout(); plt.show()
print(f"{'Iвих, А':>9}{'режим':>8}{'формула, В':>12}{'ngspice, В':>12}{'похибка':>10}")
for a, b, m, r in U_l: print(f"{a/r:>9.3g}{'РНС' if m else 'РПС':>8}{b:>12.4g}{a:>12.4g}{100*(a/b - 1):>+9.1f} %")
''')
nb.md(r'''
Горизонтальна ділянка відповідає РНС. За малих струмів перетворювач переходить у РПС, і напруга зростає. У двотактних схемах виміряна напруга в РПС дещо вища за розрахункову: у паузах на вихід надходить ще й струм намагнічування, якого формула не враховує.

## 7. Регулювальна характеристика <a class="anchor" id="reg"></a>
''')
nb.code(r'''
D_pts = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6]) if fb else np.array([0.1, 0.2, 0.3, 0.4, 0.45]); U_d = []
for D in D_pts:
    t, g, s = simulate(p, q, D=D, N=120); U_d.append((avg(t, g('o')), s['Uo']))
D_x = np.linspace(0.05, 0.62 if fb else 0.48, 100); fig, ax = plt.subplots(figsize=(8.5, 4.3)); ax.plot(D_x, [steady(p, q, D, q['R'])['Uo'] for D in D_x], color='#2563eb', label='формули'); ax.plot(D_pts, [a for a, b in U_d], 'o', color='#dc2626', ms=8, label='ngspice')
ax.plot(q['D'], p['Uo'], 's', ms=11, mfc='none', color='k', label='робоча точка'); ax.set_xlabel('D'); ax.set_ylabel('$U_{вих}$, В'); ax.legend(); ax.set_title('Регулювальна характеристика, номінальний опір навантаження'); plt.tight_layout(); plt.show()
print(f"{'D':>6}{'формула, В':>12}{'ngspice, В':>12}{'похибка':>10}")
for D, (a, b) in zip(D_pts, U_d): print(f'{D:>6.2f}{b:>12.4g}{a:>12.4g}{100*(a/b - 1):>+9.1f} %')
''')
nb.md(r'''
**Завдання.** За графіком визначте $D$, потрібне для підтримання номінальної $U_{вих}$, якщо вхідна напруга зменшиться на 15 %. Чи вистачить запасу до граничного $D$?

## 8. Інтерактивне дослідження <a class="anchor" id="demo"></a>

🔬 Змінюйте $D$, навантаження та розсіювання й спостерігайте за струмами та напругою ключа.
''')
nb.code(r'''
def explore(D=q['D'], load=1.0, leak_pct=0.0):
    t, g, s = simulate(p, q, D=D, R=q['R']/load, leak=leak_pct/100, N=80, M=400 if leak_pct else 200); U = avg(t, g('o'))
    fig, ax = plt.subplots(1, 3, figsize=(15, 4)); ax[0].plot(t, g(m_s), color='#16a34a'); ax[0].set_ylabel('$i_м$, А' if fb else '$i_L$, А'); ax[1].plot(t, g('vq1'), color='#dc2626'); ax[1].set_ylabel('$i_{VT1}$, А'); ax[1].set_ylim(-0.3*q['Iqm'], 2*q['Iqm']); ax[2].plot(t, g('a'), color='#7c3aed'); ax[2].set_ylabel('$u_{VT}$, В')
    ax[0].set_title('РНС' if s['ccm'] else 'РПС'); ax[1].set_title(f"$U_{{вих}}$ = {U:.4g} В (формула {s['Uo']:.4g} В)")
    for a in ax: a.set_xlabel('t, мкс')
    plt.tight_layout(); plt.show()

interact(explore, D=widgets.FloatSlider(value=q['D'], min=0.1, max=0.6 if fb else 0.45, step=0.05, description='D', continuous_update=False),
         load=widgets.FloatSlider(value=1.0, min=0.05, max=1.5, step=0.05, description='Iвих/Iном', continuous_update=False),
         leak_pct=widgets.FloatSlider(value=0, min=0, max=100*LEAK*2, step=100*LEAK/2, description='Lσ/Lм, %', readout_format='.2f', continuous_update=False));
''')
nb.md(r'''
---

# Вимоги до звіту <a class="anchor" id="report"></a>

1. Титульний аркуш, мета роботи, вихідні дані варіанта.
2. Схема перетворювача та короткий опис її роботи (стани схеми за період).
3. Розрахунок $n$, $L_м$, $L$, $C$, струмів і напруг ключа та діода **з підстановкою чисел**.
4. Осцилограми усталеного режиму з позначеними інтервалами.
5. Таблиця порівняння розрахунку з моделюванням і пояснення розбіжностей.
6. Осцилограма напруги ключа з розсіюванням; розрахунок снабера або втрати заповнення.
7. Навантажувальна та регулювальна характеристики, границя РНС/РПС.
8. Висновки: переваги й недоліки дослідженої топології, межі її застосування.

---

# Контрольні запитання <a class="anchor" id="questions"></a>

1. Для чого в перетворювачах потрібна гальванічна розв'язка і чому трансформатор працює на високій частоті?
2. Що таке баланс вольт-секунд і до чого призводить його порушення в трансформаторі?
3. Чим відрізняється функція осердя у зворотноходовому та прямоходовому перетворювачах? Чому перше має зазор?
4. Виведіть формулу вихідної напруги для схеми свого варіанта.
5. Чому в прямоходовому перетворювачі з $N_3 = N_1$ коефіцієнт заповнення не може перевищувати 0,5?
6. Чому в push-pull напруга закритого ключа дорівнює $2U_{вх}$, а в мості — лише $U_{вх}$?
7. Що таке сповзання потоку і чому півмостова схема до нього нечутлива?
8. Звідки береться викид напруги на ключі під час вимикання? Як працює RCD-снабер і куди зникає енергія?
9. Чому в режимі переривчастих струмів вихідна напруга залежить від навантаження?
10. Яку топологію ви оберете для потужностей 30 Вт, 300 Вт і 3 кВт за вхідної напруги 310 В? Обґрунтуйте.
''')
nb.conclusions()
nb.md(r'''
---

# Рекомендована література <a class="anchor" id="references"></a>

1. Конспект лекцій, Лекція 8 «Перетворювачі з гальванічною розв'язкою».
2. Erickson R. W., Maksimović D. Fundamentals of Power Electronics. — 3rd ed. — Springer, 2020.
3. Mohan N., Undeland T. M., Robbins W. P. Power Electronics: Converters, Applications, and Design. — 3rd ed. — Wiley, 2003.
4. Kazimierczuk M. K. Pulse-Width Modulated DC-DC Power Converters. — 2nd ed. — Wiley, 2015.
''')
nb.footer()
nb.save()
