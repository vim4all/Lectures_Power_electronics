from nbgen import Lab

nb = Lab('1')
nb.header(['Закріпити принцип дії понижувального (buck), підвищувального (boost), інвертувального (buck-boost) та SEPIC перетворювачів',
           'Розрахувати силову частину перетворювача за заданими напругами та струмом навантаження: коефіцієнт заповнення, дроселі, конденсатори, навантаження ключа й діода',
           'Побудувати модель перетворювача в PySpice/ngspice, дослідити осцилограми усталеного режиму і порівняти їх з розрахунком',
           'Зняти регулювальну та навантажувальну характеристики, знайти межу режиму переривчастих струмів, оцінити втрати та ККД'])
nb.toc([(0, 'Короткі теоретичні відомості', 'sec-1'), (0, 'Порядок виконання роботи', 'sec-2'), (0, 'Вихідні дані варіанту', 'sec-3'), (0, 'Розрахунок елементів', 'sec-4'),
        (1, '4.1. Коефіцієнт заповнення і струм дроселя', 'sec-4-1'), (1, '4.2. Дроселі та конденсатори', 'sec-4-2'), (1, '4.3. Навантаження ключа й діода', 'sec-4-3'),
        (0, 'Моделювання', 'sec-5'), (1, '5.1. Модель перетворювача', 'sec-5-1'), (1, '5.2. Осцилограми усталеного режиму', 'sec-5-2'), (1, '5.3. Порівняння з теорією', 'sec-5-3'),
        (1, '5.4. Зміна вхідної напруги на ±10 %', 'sec-5-4'), (1, '5.5. Регулювальна характеристика', 'sec-5-5'), (1, '5.6. Режими неперервних і переривчастих струмів', 'sec-5-6'), (1, '5.7. Втрати та ККД', 'sec-5-7'), (1, '5.8. Вплив індуктивності, частоти та навантаження', 'sec-5-8'),
        (0, 'Вимоги до звіту', 'sec-6'), (0, 'Контрольні запитання', 'sec-7'), (0, 'Висновки', 'conclusions'), (0, 'Література', 'sec-8')])
nb.setup(r'''
from scipy.optimize import brentq

# ---------- допоміжні функції лабораторної роботи ----------
BLUE, RED, GREEN, ORANGE, VIOLET = '#2563eb', '#dc2626', '#16a34a', '#f59e0b', '#7c3aed'

def wire(d, *pts):
    """Ламана з'єднувальна лінія через задані точки."""
    for p, q in zip(pts[:-1], pts[1:]): d.add(elm.Line().endpoints(p, q))

def dots(d, *pts):
    for p in pts: d.add(elm.Dot().at(p))

def compare(rows, h1='розрахунок', h2='ngspice'):
    """Порівняльна таблиця; rows: (назва, розрахунок, моделювання, одиниця)."""
    print(f"{'Величина':<42}{h1:>12}{h2:>12}   од.   різниця")
    for name, a, b, unit in rows: print(f'{name:<42}{a:>12.4g}{b:>12.4g}   {unit:<5}{(b/a - 1)*100:>+6.1f} %')

def round_up(x, series=(1.0, 1.5, 2.2, 3.3, 4.7, 6.8, 10.0)):
    """Найближче більше значення зі стандартного ряду E6."""
    p = 10.0**np.floor(np.log10(x)); return next(s*p for s in series if s*p >= x*(1 - 1e-9))
''')
nb.md(r'''
---

## Короткі теоретичні відомості <a class="anchor" id="sec-1"></a>

Докладно схеми розглянуто в Лекціях 5 (понижувальна) та 6 (підвищувальна, інвертувальна, SEPIC). Тут зібрано формули, потрібні для розрахунку. Позначення: $M=\lvert U_{вих}\rvert/U_{вх}$, $D$ — коефіцієнт заповнення, $f_к$ — частота комутації, $I_н$ — струм навантаження, $\Delta I_L$ — розмах пульсацій струму дроселя.

**Режим неперервних струмів (РНС):**

| Величина | Buck | Boost | Buck-boost | SEPIC |
|---|---|---|---|---|
| Характеристика $M(D)$ | $D$ | $\dfrac{1}{1-D}$ | $\dfrac{D}{1-D}$ | $\dfrac{D}{1-D}$ |
| Коефіцієнт заповнення | $M$ | $1-\dfrac1M$ | $\dfrac{M}{1+M}$ | $\dfrac{M}{1+M}$ |
| Полярність виходу | + | + | − | + |
| Середній струм дроселя | $I_н$ | $\dfrac{I_н}{1-D}$ | $\dfrac{I_н}{1-D}$ | $I_{L1}=\dfrac{DI_н}{1-D}$, $I_{L2}=I_н$ |
| Напруга дроселя на інтервалі 1 | $U_{вх}-U_{вих}$ | $U_{вх}$ | $U_{вх}$ | $U_{вх}$ (обидва) |
| Струм відкритого ключа $I_к$ | $I_н$ | $\dfrac{I_н}{1-D}$ | $\dfrac{I_н}{1-D}$ | $I_{L1}+I_{L2}=\dfrac{I_н}{1-D}$ |
| Макс. напруга ключа й діода | $U_{вх}$ | $U_{вих}$ | $U_{вх}+\lvert U_{вих}\rvert$ | $U_{вх}+U_{вих}$ |
| Ємнісні пульсації $\Delta U_C$ | $\dfrac{\Delta I_L}{8f_кC}$ | $\dfrac{I_нD}{f_кC}$ | $\dfrac{I_нD}{f_кC}$ | $\dfrac{I_нD}{f_кC}$ |

Пульсації струму дроселя в усіх схемах: $\Delta I_L=\dfrac{U_{L1}D}{Lf_к}$, де $U_{L1}$ — напруга дроселя на інтервалі 1 (рядок таблиці).

**Режим переривчастих струмів (РПС).** Вводять параметр $K=\dfrac{2L_ef_к}{R_н}$, де $L_e=L$, а для SEPIC $L_e=L_1\parallel L_2$. Режим переривчастий, якщо $K<K_{гр}$:

| | Buck | Boost | Buck-boost, SEPIC |
|---|---|---|---|
| $K_{гр}$ | $1-D$ | $D(1-D)^2$ | $(1-D)^2$ |
| $M$ у РПС | $\dfrac{2}{1+\sqrt{1+4K/D^2}}$ | $\dfrac{1+\sqrt{1+4D^2/K}}{2}$ | $\dfrac{D}{\sqrt K}$ |

**Втрати.** Опір ключа $r_{вв}$, опір дроселя $r_L$, пряма напруга діода $U_{пр}$ зменшують вихідну напругу, тому реальне $D$ трохи більше за ідеальне. Втрати провідності: $P_{VT}=r_{вв}D\left(I_к^2+\frac{\Delta I_к^2}{12}\right)$, $P_{VD}\approx U_{пр}I_н$ (для buck — $U_{пр}(1-D)I_н$), $P_L=r_LI_{L.д}^2$. Втрати перемикання: $P_{пер}\approx\frac12U_{к.max}I_к(t_{нар}+t_{сп})f_к$.

---

## Порядок виконання роботи <a class="anchor" id="sec-2"></a>

1. Оберіть варіант за порядковим номером у списку групи і впишіть його в комірку `VARIANT = …`.
2. Виконайте розрахунок «від руки» за формулами з таблиць (для звіту), а потім порівняйте його з розрахунком у зошиті.
3. Запустіть моделювання, збережіть осцилограми, заповніть порівняльні таблиці.
4. Зніміть регулювальну та навантажувальну характеристики, визначте межу РНС/РПС.
5. Дослідіть втрати та ККД, вплив параметрів елементів.
6. Поясніть усі розбіжності понад 5 %, зробіть висновки й підготуйте звіт.

---

## Вихідні дані варіанту <a class="anchor" id="sec-3"></a>

Вхідна напруга всіх варіантів має допуск ±10 %. Для схеми buck-boost у таблиці вказано **модуль** вихідної напруги: класична схема інвертує полярність, тому на навантаженні буде $-U_{вих}$ відносно спільного проводу.

| Варіант | Схема | $U_{вх}$, В | $\lvert U_{вих}\rvert$, В | $I_{н.max}$, А | | Варіант | Схема | $U_{вх}$, В | $\lvert U_{вих}\rvert$, В | $I_{н.max}$, А |
|:-:|---|:-:|:-:|:-:|---|:-:|---|:-:|:-:|:-:|
| 1 | Buck | 24 | 12 | 1 | | 11 | Buck-boost | 5 | 12 | 1 |
| 2 | Boost | 3,3 | 5 | 2 | | 12 | SEPIC | 24 | 12 | 1 |
| 3 | Buck-boost | 12 | 24 | 0,5 | | 13 | Buck | 12 | 5 | 2 |
| 4 | SEPIC | 5 | 12 | 1 | | 14 | Boost | 3,3 | 5 | 3 |
| 5 | Buck | 24 | 5 | 2 | | 15 | Buck-boost | 12 | 5 | 3 |
| 6 | Boost | 5 | 12 | 1 | | 16 | SEPIC | 5 | 24 | 0,5 |
| 7 | Buck-boost | 24 | 12 | 1 | | 17 | Buck | 5 | 3,3 | 3 |
| 8 | SEPIC | 12 | 24 | 0,5 | | 18 | Boost | 5 | 12 | 1,5 |
| 9 | Buck | 24 | 3,3 | 3 | | 19 | Buck-boost | 12 | 5 | 2 |
| 10 | Boost | 12 | 24 | 0,5 | | 20 | SEPIC | 24 | 5 | 3 |

Спільні вимоги: частота комутації 100 кГц; пульсації струму дроселя — 30 % від його середнього струму (для SEPIC — від півсуми струмів двох дроселів); ємнісна складова пульсацій вихідної напруги — 0,5 % від $U_{вих}$, складова ESR — не більше 0,5 %; пульсації напруги розділового конденсатора SEPIC — 5 % від $U_{вх}$.
''')
nb.code(r'''
VARIANT = 1   # <-- ваш варіант (1..20)

#      схема    Uвх, В  |Uвих|, В  Iн, А
VARIANTS = {
    1:  ('buck',  24.0, 12.0, 1.0),   2:  ('boost', 3.3,  5.0, 2.0),   3:  ('bb', 12.0, 24.0, 0.5),   4:  ('sepic', 5.0,  12.0, 1.0),
    5:  ('buck',  24.0, 5.0,  2.0),   6:  ('boost', 5.0, 12.0, 1.0),   7:  ('bb', 24.0, 12.0, 1.0),   8:  ('sepic', 12.0, 24.0, 0.5),
    9:  ('buck',  24.0, 3.3,  3.0),   10: ('boost', 12.0, 24.0, 0.5),  11: ('bb', 5.0,  12.0, 1.0),   12: ('sepic', 24.0, 12.0, 1.0),
    13: ('buck',  12.0, 5.0,  2.0),   14: ('boost', 3.3, 5.0, 3.0),    15: ('bb', 12.0, 5.0,  3.0),   16: ('sepic', 5.0,  24.0, 0.5),
    17: ('buck',  5.0,  3.3,  3.0),   18: ('boost', 5.0, 12.0, 1.5),   19: ('bb', 12.0, 5.0,  2.0),   20: ('sepic', 24.0, 5.0,  3.0)}
NAMES = {'buck': 'понижувальний (buck)', 'boost': 'підвищувальний (boost)', 'bb': 'інвертувальний (buck-boost)', 'sepic': 'SEPIC'}

KIND, UIN, UOUT, INMAX = VARIANTS[VARIANT]
FS, RIPPLE_I, RIPPLE_U = 100e3, 0.30, 0.005        # частота комутації, відносні пульсації струму й напруги
RN = UOUT/INMAX; UMIN, UMAX = 0.9*UIN, 1.1*UIN
print(f'Варіант {VARIANT}: {NAMES[KIND]} перетворювач')
print(f'U_вх = {UIN:g} В ± 10 % ({UMIN:.2f} … {UMAX:.2f} В), |U_вих| = {UOUT:g} В, I_н.max = {INMAX:g} А, R_н = {RN:.2f} Ом, P_вих = {UOUT*INMAX:g} Вт')
''', hidden=False)
nb.md(r'''
### Схема перетворювача

Комірка будує схему того типу, який задано варіантом. Перемалюйте її у звіт і позначте напрямки струмів та полярності напруг.
''')
nb.code(r'''
def draw_converter(kind):
    """Силова частина перетворювача обраного типу."""
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        y = 3.4
        def switch_down(x):                                                   # ключ на спільний провід
            q = d.add(MosfetD().theta(0).at((x, 2.8)).anchor('drain')); wire(d, q.drain, (x, y)); wire(d, q.source, (x, 0)); dots(d, (x, y), (x, 0))
            d.add(elm.Dot(open=True).at(q.gate).label('ШІМ', loc='bottom', fontsize=11)); d.add(elm.Label().theta(0).at((x + 1.15, q.gate[1] - 0.15)).label('VT1'))
        def switch_series(x):                                                 # ключ у розриві проводу; повертає координату витоку
            q = d.add(MosfetD().theta(90).at((x, y)).anchor('drain')); wire(d, q.gate, (q.gate[0], q.gate[1] - 0.3))
            d.add(elm.Dot(open=True).at((q.gate[0], q.gate[1] - 0.3)).label('ШІМ', loc='bottom', fontsize=11)); d.add(elm.Label().theta(0).at((q.gate[0], y + 1.1)).label('VT1')); return q.source[0]
        def ind(x1, x2, name): d.add(elm.Inductor().endpoints((x1, y), (x2, y)).label(name, loc='top', ofst=0.2)); d.add(elm.Arrow().endpoints((x1 + 0.6, y - 0.4), (x2 - 0.6, y - 0.4)).label('$i_{%s}$' % ('L1' if kind == 'sepic' else 'L'), loc='bottom'))
        d.add(EMF().endpoints((0, 0), (0, y)).label('$U_{вх}$', loc='top', ofst=0.15)); d.add(elm.Capacitor().endpoints((1.6, y), (1.6, 0)).label('$C_{вх}$', loc='bottom')); dots(d, (1.6, y), (1.6, 0)); wire(d, (0, y), (1.8, y))
        sign = ('+', '−')
        if kind == 'buck':
            wire(d, (1.8, y), (2.8, y)); xs = switch_series(2.8); wire(d, (xs, y), (6.6, y)); d.add(elm.Diode().endpoints((6.0, 0), (6.0, y)).label('VD1', loc='bottom', ofst=0.15)); dots(d, (6.0, y), (6.0, 0)); ind(6.6, 9.2, 'L1'); xc = 10.0; xe = 9.2; xg = 6.0
        elif kind == 'boost':
            ind(1.8, 4.6, 'L1'); wire(d, (4.6, y), (6.2, y)); switch_down(5.6); d.add(elm.Diode().endpoints((6.2, y), (8.4, y)).label('VD1', loc='top', ofst=0.15)); xc = 9.2; xe = 8.4; xg = 5.6
        elif kind == 'bb':
            wire(d, (1.8, y), (2.8, y)); xs = switch_series(2.8); wire(d, (xs, y), (6.6, y)); d.add(elm.Inductor().endpoints((6.0, y), (6.0, 0)).label('L1', loc='bottom', ofst=0.2)); dots(d, (6.0, y), (6.0, 0))
            d.add(elm.Arrow().endpoints((5.6, 2.3), (5.6, 1.1)).label('$i_L$', loc='top')); d.add(elm.Diode().endpoints((8.8, y), (6.6, y)).label('VD1', loc='bottom', ofst=0.15)); xc = 9.6; xe = 8.8; sign = ('−', '+'); xg = 6.0
        else:
            ind(1.8, 4.6, 'L1'); wire(d, (4.6, y), (6.0, y)); switch_down(5.6); d.add(elm.Capacitor().endpoints((6.0, y), (8.2, y)).label('C1', loc='top', ofst=0.15)); wire(d, (8.2, y), (9.0, y))
            d.add(elm.Inductor().endpoints((8.6, y), (8.6, 0)).label('L2', loc='bottom', ofst=0.2)); dots(d, (8.6, y), (8.6, 0)); d.add(elm.Arrow().endpoints((8.2, 1.1), (8.2, 2.3)).label('$i_{L2}$', loc='top'))
            d.add(elm.Diode().endpoints((9.0, y), (11.2, y)).label('VD1', loc='top', ofst=0.15)); xc = 12.0; xe = 11.2; xg = 5.6
        xr = xc + 2.2; wire(d, (xe, y), (xr, y)); d.add(elm.Capacitor().endpoints((xc, y), (xc, 0)).label('$C_{вих}$', loc='bottom')); dots(d, (xc, y), (xc, 0))
        d.add(elm.Resistor().endpoints((xr, y), (xr, 0)).label('$R_н$', loc='bottom')); wire(d, (0, 0), (xr, 0)); d.add(elm.Ground().at((xg, 0)))
        d.add(elm.Label().theta(0).at((xr - 0.45, y - 0.6)).label(sign[0], fontsize=14)); d.add(elm.Label().theta(0).at((xr - 0.45, 0.3)).label(sign[1], fontsize=14))

if SCHEMDRAW_AVAILABLE:
    draw_converter(KIND)
''')
nb.md(r'''
---

## Розрахунок елементів <a class="anchor" id="sec-4"></a>

### 4.1. Коефіцієнт заповнення і струм дроселя <a class="anchor" id="sec-4-1"></a>

Розрахунок ведуть для трьох значень вхідної напруги — мінімальної, номінальної та максимальної. Найбільші струми виникають при **мінімальній** $U_{вх}$ (крім понижувальної схеми, де $I_L=I_н$ завжди).
''')
nb.code(r'''
def duty(kind, Ui, Uo=UOUT):
    """Коефіцієнт заповнення ідеального перетворювача в РНС."""
    return {'buck': Uo/Ui, 'boost': 1 - Ui/Uo}.get(kind, Uo/(Ui + Uo))

def currents(kind, D, Io=INMAX):
    """Середні струми: ключа у відкритому стані I_к, дроселя L1 і (для SEPIC) дроселя L2."""
    Ik = Io if kind == 'buck' else Io/(1 - D)
    return Ik, (Io*D/(1 - D) if kind == 'sepic' else Ik), (Io if kind == 'sepic' else 0.0)

def u_on(kind, Ui, Uo=UOUT):
    """Напруга дроселя, коли ключ замкнений."""
    return Ui - Uo if kind == 'buck' else Ui

print(f"{'U_вх, В':>8}{'D':>9}{'I_к, А':>10}{'I_L1, А':>10}{'I_L2, А':>10}{'I_вх, А':>10}")
for Ui in (UMIN, UIN, UMAX):
    Dk = duty(KIND, Ui); Ik, I1, I2 = currents(KIND, Dk)
    print(f'{Ui:>8.2f}{Dk:>9.3f}{Ik:>10.3f}{I1:>10.3f}{(f"{I2:.3f}" if KIND == "sepic" else "—"):>10}{UOUT*INMAX/Ui:>10.3f}')
DNOM = duty(KIND, UIN); IK, IL1, IL2 = currents(KIND, DNOM)
''', hidden=False)
nb.md(r'''
### 4.2. Дроселі та конденсатори <a class="anchor" id="sec-4-2"></a>

Індуктивність знаходять з $\Delta I_L=\dfrac{U_{L1}D}{Lf_к}$ для тієї вхідної напруги, при якій добуток $U_{L1}D$ найбільший, і округлюють до більшого стандартного значення. Дроселі SEPIC беруть однаковими.
''')
nb.code(r'''
Us3 = (UMIN, UIN, UMAX)
# Крок 1. Допустимий розмах пульсацій струму дроселя: 30 % від найбільшого середнього струму
Ik_m, I1_m, I2_m = max((currents(KIND, duty(KIND, U)) for U in Us3), key=lambda x: x[0])
dI_max = RIPPLE_I*(0.5*(I1_m + I2_m) if KIND == 'sepic' else I1_m)
# Крок 2. Індуктивність для найгіршої вхідної напруги
L_calc = max(u_on(KIND, U)*duty(KIND, U) for U in Us3)/(FS*dI_max); LV = round_up(L_calc)
dI = u_on(KIND, UIN)*DNOM/(LV*FS)                                    # фактичний розмах при номінальній напрузі
I_sat = max((currents(KIND, duty(KIND, U))[1] + u_on(KIND, U)*duty(KIND, U)/(LV*FS)/2) for U in Us3)
print(f'ΔI_L ≤ {dI_max:.3f} А → L ≥ {L_calc*1e6:.1f} мкГн, обрано L = {LV*1e6:g} мкГн' + (' (L1 = L2)' if KIND == 'sepic' else ''))
print(f'При U_вх = {UIN:g} В: ΔI_L = {dI:.3f} А; найбільший миттєвий струм L1 = {I_sat:.2f} А → струм насичення не менше {1.25*I_sat:.2f} А')
# Крок 3. Вихідний конденсатор: ємнісна складова 0,5 % від U_вих, ESR — ще 0,5 %
D_m = max(duty(KIND, U) for U in Us3); dUc = RIPPLE_U*UOUT
C_calc = max(u_on(KIND, U)*duty(KIND, U)/(LV*FS) for U in Us3)/(8*FS*dUc) if KIND == 'buck' else INMAX*D_m/(FS*dUc)
CV = max(round_up(C_calc), 10e-6); i_esr = dI if KIND == 'buck' else IK + dI/2*(2 if KIND == 'sepic' else 1); ESR = min(dUc/i_esr, 30e-3)
print(f'C_вих ≥ {C_calc*1e6:.1f} мкФ, обрано {CV*1e6:g} мкФ; ESR ≤ {dUc/i_esr*1e3:.1f} мОм (у моделі {ESR*1e3:.1f} мОм)')
# Крок 4. Розділовий конденсатор SEPIC
C1V = round_up(INMAX*D_m/(FS*0.05*UIN)) if KIND == 'sepic' else 10e-6
if KIND == 'sepic': print(f'C1 = {C1V*1e6:g} мкФ (ΔU_C1 ≤ 5 % від U_вх), робоча напруга не менше {1.5*UMAX:.0f} В, діючий струм {INMAX*np.sqrt(D_m/(1 - D_m)):.2f} А')
''', hidden=False)
nb.md(r'''
### 4.3. Навантаження ключа й діода <a class="anchor" id="sec-4-3"></a>
''')
nb.code(r'''
dIk = dI*(2 if KIND == 'sepic' else 1)                               # розмах пульсацій струму ключа (у SEPIC — двох дроселів)
U_sw = {'buck': UMAX, 'boost': UOUT}.get(KIND, UMAX + UOUT)          # максимальна напруга закритого ключа і діода
Ik_pk = Ik_m + (max(u_on(KIND, U)*duty(KIND, U) for U in Us3)/(LV*FS))*(1 if KIND == 'sepic' else 0.5)
I_sw_rms = np.sqrt(DNOM*(IK**2 + dIk**2/12)); I_d_avg = INMAX*((1 - DNOM) if KIND == 'buck' else 1)
print(f'Максимальна напруга ключа і діода: {U_sw:.1f} В → клас приладів не нижче {1.5*U_sw:.0f} В (запас 50 %)')
print(f'Піковий струм ключа (найгірший випадок): {Ik_pk:.2f} А; діюче значення при U_вх = {UIN:g} В: {I_sw_rms:.2f} А')
print(f'Середній струм діода: {I_d_avg:.2f} А')
''', hidden=False)
nb.md(r'''
**Запитання до розрахунку** *(відповіді — у звіт)*: який стандартний клас напруги транзистора ви оберете? Чи підходить для вашого варіанту діод Шотткі на 60 В? Чому для низьковольтних варіантів вигідніше синхронне випрямлення?

---

## Моделювання <a class="anchor" id="sec-5"></a>

### 5.1. Модель перетворювача <a class="anchor" id="sec-5-1"></a>

Функція `simulate()` складає схему обраного типу і запускає розрахунок з теоретичного усталеного режиму. При `real=False` ключ (1 мОм) і діод майже ідеальні — для перевірки формул; при `real=True` ключ має опір 50 мОм, діод замінено на Шотткі, а дроселі мають опір 20 мОм — для дослідження втрат. У моделі SEPIC паралельно до C1 увімкнено демпфер ($R_д$–$C_д$), який гасить повільні коливання контуру L1–C1–L2. Маленьке RC-коло (100 Ом, 100 пФ) у вузлі комутації імітує паразитну ємність.
''')
nb.code(r'''
def gain(kind, D, K=np.inf):
    """M = |U_вих|/U_вх ідеального перетворювача в РНС або РПС; K = 2·L_e·f/R."""
    if kind == 'buck': return D if K >= 1 - D else 2/(1 + np.sqrt(1 + 4*K/D**2))
    if kind == 'boost': return 1/(1 - D) if K >= D*(1 - D)**2 else (1 + np.sqrt(1 + 4*D**2/K))/2
    return D/(1 - D) if K >= (1 - D)**2 else D/np.sqrt(K)

def K_of(R, L=None, f=FS): L = L or LV; return 2*(L/2 if KIND == 'sepic' else L)*f/R

def simulate(D=None, Ui=UIN, R=RN, L=None, C=None, f=FS, real=False, Uo0=None, N=120, k=200):
    """Модель перетворювача KIND у ngspice; повертає осцилограми останніх 4 періодів (час — від нуля)."""
    kind = KIND; D = DNOM if D is None else D; L = L or LV; C = C or CV; T = 1/f; K = K_of(R, L, f)
    Uo = Uo0 or Ui*gain(kind, D, K); Io = Uo/R; ccm = K >= {'buck': 1 - D, 'boost': D*(1 - D)**2}.get(kind, (1 - D)**2)
    Ik, I1, I2 = currents(kind, D, Io); di = u_on(kind, Ui, Uo)*D*T/L; i1, i2 = (I1 - di/2, I2 - di/2) if ccm else (0.0, 0.0)
    rl, sw, dio = (20e-3, 'SW_50M', 'D_SCHOTTKY') if real else (1e-4, 'SW_IDEAL', 'D_IDEAL')
    c = Circuit(kind); c.include(lib('power')); c.V('in', 'in', c.gnd, Ui); pwm(c, 'g', 'g', D, f); s = -1 if kind == 'bb' else 1
    if kind in ('buck', 'bb'): c.V('is', 'in', 'sd', 0); c.S(1, 'sd', 'sw', 'g', c.gnd, model=sw)             # ключ від джерела
    else: c.V('is', 'sw', 'sd', 0); c.S(1, 'sd', c.gnd, 'g', c.gnd, model=sw)                                  # ключ на спільний провід
    a, b = {'buck': ('sw', 'out'), 'bb': ('sw', c.gnd)}.get(kind, ('in', 'sw')); c.V('il', a, 'l1', 0); c.L(1, 'l1', 'l2', L, initial_condition=i1); c.R('l', 'l2', b, rl)
    an_, ca_ = {'buck': (c.gnd, 'sw'), 'boost': ('sw', 'out'), 'bb': ('out', 'sw'), 'sepic': ('x', 'out')}[kind]; c.V('id', an_, 'da', 0); c.D(1, 'da', ca_, model=dio)
    if kind == 'sepic':
        u1 = Ui + Io*D*T/C1V/2; c.C(1, 'sw', 'x1', C1V, initial_condition=u1); c.R('c1', 'x1', 'x', 1e-3); Rd = np.sqrt(2*L/C1V)
        c.C('d', 'sw', 'xd', 4.7*C1V, initial_condition=Ui); c.R('d', 'xd', 'x', Rd); c.V('il2', c.gnd, 'm1', 0); c.L(2, 'm1', 'm2', L, initial_condition=i2); c.R('l2', 'm2', 'x', rl)
    c.R('sn', 'x' if kind == 'sepic' else 'sw', 'sn', 100); c.C('sn', 'sn', c.gnd, 100e-12)
    uc0 = Uo + (0 if kind == 'buck' else Io*D*T/C/2); c.R('esr', 'out', 'cx', ESR); c.C(2, 'cx', c.gnd, C, initial_condition=s*uc0); c.R('n', 'out', c.gnd, R)
    an = tran_checked(c, N*T, T/k); A, br = np.array, an.branches; t = A(an.time); m = tail(t, T, 4); usw, uo = A(an['sw']), A(an['out']); ux = A(an['x']) if kind == 'sepic' else usw
    r = dict(t=t[m] - t[m][0], ug=A(an['g'])[m], uk=usw[m], uo=uo[m], il=A(br['vil'])[m], isw=A(br['vis'])[m], id=A(br['vid'])[m], iin=-A(br['vin'])[m], T=T, R=R)
    r['us'] = (Ui - usw if kind in ('buck', 'bb') else usw)[m]                                                 # напруга на ключі
    r['ud'] = {'buck': -usw, 'boost': usw - uo, 'bb': uo - usw, 'sepic': ux - uo}[kind][m]                     # напруга на діоді (анод–катод)
    r['ul'] = {'buck': usw - uo, 'bb': usw}.get(kind, Ui - usw)[m]
    if kind == 'sepic': r['il2'] = A(br['vil2'])[m]; r['uc1'] = (usw - ux)[m]
    return r

def u_out(r): return abs(avg(r['t'], r['uo']))
''')
nb.md(r'''
### 5.2. Осцилограми усталеного режиму <a class="anchor" id="sec-5-2"></a>

Перевірте за осцилограмами: де закінчується інтервал 1; чи дорівнюють одна одній площі $u_L$ над віссю та під нею; який струм переривчастий — вхідний, вихідний чи обидва.
''')
nb.code(r'''
base = simulate(); q2 = base['t'] <= 2*base['T']*1.0001; tt = base['t'][q2]*1e6
curves = [('$u_{кер}$', [('ug', 'k', None)]), ('$u_L$, В', [('ul', VIOLET, None)]), ('$i_L$, А', [('il', RED, '$i_{L1}$' if KIND == 'sepic' else None)] + ([('il2', ORANGE, '$i_{L2}$')] if KIND == 'sepic' else [])),
          ('i, А', [('isw', BLUE, '$i_{VT1}$'), ('id', GREEN, '$i_{VD1}$')]), ('$u_{вих}$, В', [('uo', BLUE, None)])]
fig, axs = plt.subplots(5, 1, figsize=(9.5, 8.4), sharex=True)
for a, (lab, cs) in zip(axs, curves):
    for key, col, name in cs: a.plot(tt, base[key][q2], color=col, label=name, lw=1.8)
    a.set_ylabel(lab); a.margins(x=0, y=0.12)
    if cs[0][2]: lo, hi = a.get_ylim(); a.set_ylim(lo, hi + 0.35*(hi - lo)); a.legend(loc='upper right', ncol=2, fontsize=9)
axs[4].ticklabel_format(useOffset=False); axs[4].set_xlabel('t, мкс'); axs[0].set_title(f'Варіант {VARIANT}: {NAMES[KIND]}, D = {DNOM:.3f} (ngspice)'); plt.tight_layout(); plt.show()
''')
nb.md(r'''
### 5.3. Порівняння з теорією <a class="anchor" id="sec-5-3"></a>

Для пульсацій напруги враховано обидві складові. У схемах, де струм у конденсатор надходить через діод, розмах дорівнює більшому з двох значень: $\Delta U_C+r_CI_{min}$ або $r_CI_{max}$, де $I_{min}$, $I_{max}$ — граничні струми діода. У понижувальній схемі складові додаються зі зсувом у часі, тому розмах обчислено чисельно за трикутним струмом.
''')
nb.code(r'''
def ripple_theory():
    """Розмах пульсацій вихідної напруги, В."""
    if KIND == 'buck':
        x = np.linspace(0, 1, 4001); i = np.where(x < DNOM, -dI/2 + dI*x/DNOM, dI/2 - dI*(x - DNOM)/(1 - DNOM)); return np.ptp(np.cumsum(i)*x[1]/(FS*CV) + ESR*i)
    return max(INMAX*DNOM/(FS*CV) + ESR*(IK - dIk/2), ESR*(IK + dIk/2))

b, t_ = base, base['t']; one = t_ <= b['T']
rows = [('|U_вих|', UOUT, u_out(b), 'В'), ('середній струм L1' if KIND == 'sepic' else 'середній струм дроселя', IL1, avg(t_, b['il']), 'А'), ('розмах ΔI_L', dI, np.ptp(b['il'][one]), 'А'), ('середній вхідний струм', UOUT*INMAX/UIN, avg(t_, b['iin']), 'А')]
if KIND == 'sepic': rows += [('середній струм L2', IL2, avg(t_, b['il2']), 'А'), ('напруга розділового конденсатора', UIN, avg(t_, b['uc1']), 'В')]
rows += [('діючий струм ключа', I_sw_rms, rms(t_, b['isw']), 'А'), ('середній струм діода', I_d_avg, avg(t_, b['id']), 'А'), ('максимальна напруга ключа', {'buck': UIN, 'boost': UOUT}.get(KIND, UIN + UOUT), np.percentile(b['us'], 99.5), 'В'), ('розмах ΔU_вих', ripple_theory()*1e3, np.ptp(b['uo'][one])*1e3, 'мВ')]
compare(rows)
''')
nb.md(r'''
### 5.4. Зміна вхідної напруги на ±10 % <a class="anchor" id="sec-5-4"></a>

Регулятор реального перетворювача підтримує $U_{вих}$, змінюючи $D$. Тут для кожної вхідної напруги задаємо розрахований у п. 4.1 коефіцієнт заповнення і перевіряємо вихідну напругу. Останній стовпець показує, якою була б вихідна напруга, якби $D$ лишався номінальним.
''')
nb.code(r'''
print(f"{'U_вх, В':>8}{'D':>8}{'|U_вих|, В':>12}{'похибка, %':>12}{'ΔI_L, А':>10}{'|U_вих| при незмінному D, В':>30}")
for Ui in Us3:
    r = simulate(D=duty(KIND, Ui), Ui=Ui); r0 = simulate(D=DNOM, Ui=Ui)
    print(f"{Ui:>8.2f}{duty(KIND, Ui):>8.3f}{u_out(r):>12.3f}{(u_out(r)/UOUT - 1)*100:>12.2f}{np.ptp(r['il']):>10.3f}{u_out(r0):>30.3f}")
''')
nb.md(r'''
### 5.5. Регулювальна характеристика <a class="anchor" id="sec-5-5"></a>

Знімаємо $U_{вих}(D)$ при сталих $U_{вх}$ і $R_н$ для двох моделей. Для кривої «з втратами» використано рівняння балансу вольт-секунд, у якому враховано $r_{вв}$, $r_L$ та пряму напругу діода Шотткі. Наприклад, для підвищувальної схеми

$$(1-D)(U_{вих}+U_{пр})=U_{вх}-I_L(r_L+Dr_{вв}).$$
''')
nb.code(r'''
R_ON, R_L = 50e-3, 20e-3
def Uf(i): return 1.03*0.02587*np.log(max(i, 0)/2e-6 + 1) + 12e-3*max(i, 0)        # пряма ВАХ моделі D_SCHOTTKY (27 °C)

def balance(Uo, D, Ui, R):
    """Нев'язка балансу вольт-секунд з урахуванням втрат; у розв'язку дорівнює нулю."""
    Ik, I1, I2 = currents(KIND, D, Uo/R); d1 = 1 - D
    if KIND == 'buck': return D*(Ui - Ik*R_ON) - d1*Uf(Ik) - Ik*R_L - Uo
    if KIND == 'boost': return Ui - Ik*(R_L + D*R_ON) - d1*(Uo + Uf(Ik))
    if KIND == 'bb': return D*(Ui - Ik*R_ON) - Ik*R_L - d1*(Uo + Uf(Ik))
    return D*(Ui - Ik*R_ON) - D*I1*R_L - d1*I2*R_L - d1*(Uo + Uf(Ik))

def Uo_real(D, Ui=UIN, R=RN):
    """Вихідна напруга перетворювача з втратами (РНС)."""
    return brentq(balance, 0, 100*Ui, args=(D, Ui, R)) if balance(0, D, Ui, R) > 0 else 0.0

x = np.linspace(0.05, 0.9, 120); Dpts = [0.2, 0.35, 0.5, 0.65, 0.8]; K0 = K_of(RN); ideal, lossy = [], []
for Dk in Dpts:
    ideal.append(u_out(simulate(D=Dk))); lossy.append(u_out(simulate(D=Dk, real=True, Uo0=Uo_real(Dk))))
fig, ax = plt.subplots(figsize=(9, 4.8)); ax.plot(x, [UIN*gain(KIND, v, K0) for v in x], color=BLUE, label='ідеальна формула'); ax.plot(Dpts, ideal, 'o', color=BLUE, label='ngspice, ідеальні елементи')
ax.plot(x, [Uo_real(v) for v in x], color=RED, label='формула з втратами'); ax.plot(Dpts, lossy, 's', color=RED, label='ngspice, елементи з втратами'); ax.axhline(UOUT, color='gray', ls=':', label='задана $U_{вих}$')
ax.set_ylim(0, max(1.4*UOUT, 1.3*max(lossy))); ax.set_xlabel('D'); ax.set_ylabel('$|U_{вих}|$, В'); ax.set_title(f'Регулювальна характеристика: {NAMES[KIND]}, $R_н$ = {RN:.2f} Ом'); ax.legend(loc='upper left', fontsize=9); plt.tight_layout(); plt.show()
compare([(f'|U_вих| при D = {d_}, ідеальні елементи', UIN*gain(KIND, d_, K0), u, 'В') for d_, u in zip(Dpts, ideal)])
''')
nb.md(r'''
### 5.6. Режими неперервних і переривчастих струмів <a class="anchor" id="sec-5-6"></a>

Зменшуємо струм навантаження при сталому $D$ (елементи ідеальні). Знайдіть граничний струм за графіком і порівняйте його з розрахованим з умови $K=K_{гр}$. Поясніть, чому в режимі переривчастих струмів напруга зростає.
''')
nb.code(r'''
Kgr = {'buck': 1 - DNOM, 'boost': DNOM*(1 - DNOM)**2}.get(KIND, (1 - DNOM)**2); Rgr = K_of(1.0)/Kgr
Rs = [RN, 0.5*Rgr, 1.5*Rgr, 3*Rgr, 6*Rgr, 12*Rgr]; sims = [simulate(R=r_, C=min(CV, 22e-6), N=150) for r_ in Rs]; Us = [u_out(s) for s in sims]
r_x = np.logspace(np.log10(RN*0.8), np.log10(15*Rgr), 200); fig, ax = plt.subplots(1, 2, figsize=(13, 4.5)); u_x = np.array([UIN*gain(KIND, DNOM, K_of(v)) for v in r_x])
ax[0].semilogx(u_x/r_x, u_x, color=BLUE, label='теорія'); ax[0].semilogx([u/r_ for u, r_ in zip(Us, Rs)], Us, 'o', color=RED, label='ngspice'); ax[0].axvline(UOUT/Rgr, color='gray', ls=':'); ax[0].set_ylim(0, 1.15*max(u_x)); ax[0].text(UOUT/Rgr*1.08, 0.07*max(u_x), f'межа: {UOUT/Rgr*1e3:.0f} мА', color='gray')
ax[0].set_xlabel('$I_н$, А'); ax[0].set_ylabel('$|U_{вих}|$, В'); ax[0].set_title(f'Навантажувальна характеристика, D = {DNOM:.3f}'); ax[0].legend(loc='upper right')
for i_, col, lab in [(1, BLUE, 'РНС'), (2, ORANGE, 'РПС'), (4, RED, 'глибокий РПС')]:
    s = sims[i_]; q = s['t'] <= 2*s['T']; ax[1].plot(s['t'][q]*1e6, s['id'][q] if KIND == 'sepic' else s['il'][q], color=col, label=f'{lab}, $I_н$ = {Us[i_]/Rs[i_]*1e3:.0f} мА')
ax[1].set_xlabel('t, мкс'); ax[1].set_ylabel('$i_{VD1}$, А' if KIND == 'sepic' else '$i_L$, А'); ax[1].set_title('Струм діода' if KIND == 'sepic' else 'Струм дроселя'); ax[1].margins(x=0); lo, hi = ax[1].get_ylim(); ax[1].set_ylim(lo, hi + 0.35*(hi - lo)); ax[1].legend(loc='upper right', fontsize=9); plt.tight_layout(); plt.show()
print(f'K_гр = {Kgr:.3f}; граничний опір {Rgr:.1f} Ом, граничний струм {UOUT/Rgr*1e3:.0f} мА ({100*UOUT/Rgr/INMAX:.0f} % від I_н.max)')
compare([(f'|U_вих| при R_н = {r_:.1f} Ом ({"РНС" if K_of(r_) >= Kgr else "РПС"})', UIN*gain(KIND, DNOM, K_of(r_)), u, 'В') for r_, u in zip(Rs, Us)])
''')
nb.md(r'''
### 5.7. Втрати та ККД <a class="anchor" id="sec-5-7"></a>

Елементи мають втрати ($r_{вв}=50$ мОм, $r_L=20$ мОм, діод Шотткі). Спочатку знаходимо $D$, при якому перетворювач із втратами дає задану напругу, а потім за осцилограмами обчислюємо втрати в кожному елементі як середнє значення $u\,i$. Втрати перемикання модель з ідеальним фронтом не показує, тому їх додаємо за формулою при $t_{нар}=t_{сп}=20$ нс.
''')
nb.code(r'''
def duty_real(Io, Ui=UIN):
    """Найменше D, при якому перетворювач із втратами дає U_вих (РНС)."""
    g_ = np.linspace(0.02, 0.97, 400); v = np.array([balance(UOUT, d_, Ui, UOUT/Io) for d_ in g_]); i_ = np.argmax(v > 0) if KIND != 'boost' else np.argmax(v >= 0)
    if v[i_] < 0: raise ValueError('Задану напругу з такими втратами отримати неможливо')
    return brentq(lambda d_: balance(UOUT, d_, Ui, UOUT/Io), g_[max(i_ - 1, 0)], g_[i_]) if i_ else g_[0]

def losses(Io):
    """Розрахункові та виміряні в ngspice втрати провідності при струмі навантаження Io."""
    Dr = duty_real(Io); Ik, I1, I2 = currents(KIND, Dr, Io); two = KIND == 'sepic'; di = (UIN - UOUT if KIND == 'buck' else UIN)*Dr/(LV*FS); dk = di*(2 if two else 1)
    th = [R_ON*Dr*(Ik**2 + dk**2/12), Uf(Ik)*(1 - Dr)*Ik, R_L*(I1**2 + di**2/12 + (I2**2 + di**2/12 if two else 0))]
    r = simulate(D=Dr, R=UOUT/Io, real=True, Uo0=UOUT); t = r['t']; sm = [avg(t, r['us']*r['isw']), avg(t, r['ud']*r['id']), R_L*(rms(t, r['il'])**2 + (rms(t, r['il2'])**2 if two else 0))]
    return Dr, th, sm, u_out(r), 0.5*{'buck': UIN, 'boost': UOUT}.get(KIND, UIN + UOUT)*Ik*40e-9*FS

Dr, th, sm, U_r, P_sw = losses(INMAX); Pout = UOUT*INMAX; eta = lambda p: 100*Pout/(Pout + p)
print(f'D з урахуванням втрат: {Dr:.3f} (ідеальне {DNOM:.3f})')
compare([('|U_вих|', UOUT, U_r, 'В')] + [(n, a, b_, 'Вт') for n, a, b_ in zip(['втрати ключа (провідність)', 'втрати діода', 'втрати в дроселях'], th, sm)] + [('ККД без втрат перемикання', eta(sum(th)), eta(sum(sm)), '%')])
print(f'Втрати перемикання за формулою: {P_sw:.3f} Вт → ККД ≈ {eta(sum(sm) + P_sw):.1f} %')
Ios = INMAX*np.array([0.2, 0.35, 0.5, 0.75, 1.0]); res = [losses(i_) for i_ in Ios]; e_th = [100*UOUT*i_/(UOUT*i_ + sum(r[1]) + r[4]) for i_, r in zip(Ios, res)]; e_sm = [100*UOUT*i_/(UOUT*i_ + sum(r[2]) + r[4]) for i_, r in zip(Ios, res)]
fig, ax = plt.subplots(1, 2, figsize=(13, 4.2)); ax[0].bar(['ключ:\nпровідність', 'ключ:\nперемикання', 'діод', 'дроселі'], [sm[0], P_sw, sm[1], sm[2]], color=[BLUE, VIOLET, RED, ORANGE]); ax[0].set_ylabel('P, Вт'); ax[0].set_title(f'Розподіл втрат при $I_н$ = {INMAX:g} А')
ax[1].plot(Ios, e_th, color=BLUE, label='формули'); ax[1].plot(Ios, e_sm, 'o', color=RED, label='ngspice + втрати перемикання'); ax[1].set_xlabel('$I_н$, А'); ax[1].set_ylabel('ККД, %'); lo, hi = min(e_sm + e_th), max(e_sm + e_th); ax[1].set_ylim(lo - 0.4*(hi - lo) - 1, min(hi + 0.4*(hi - lo) + 1, 100)); ax[1].set_title('ККД залежно від навантаження'); ax[1].legend(loc='best'); plt.tight_layout(); plt.show()
''')
nb.md(r'''
### 5.8. Вплив індуктивності, частоти та навантаження <a class="anchor" id="sec-5-8"></a>

За допомогою повзунків перевірте й запишіть у звіт:

1. як змінюються $\Delta I_L$ і $\Delta U_{вих}$, якщо зменшити індуктивність удвічі; якщо подвоїти частоту;
2. при якій індуктивності перетворювач із повним навантаженням переходить у РПС;
3. чи впливає зміна $L$ на середню вихідну напругу в РНС.
''')
nb.code(r'''
def explore(kL=1.0, f_kHz=100, load=100):
    L_, f_, R_ = LV*kL, f_kHz*1e3, RN*100/load; r = simulate(L=L_, f=f_, R=R_); K = K_of(R_, L_, f_); q = r['t'] <= 2*r['T']*1.0001
    fig, ax = plt.subplots(2, 1, figsize=(9, 4.4), sharex=True); ax[0].plot(r['t'][q]*1e6, r['il'][q], color=RED, label='$i_{L1}$' if KIND == 'sepic' else '$i_L$')
    if KIND == 'sepic': ax[0].plot(r['t'][q]*1e6, r['il2'][q], color=ORANGE, label='$i_{L2}$')
    ax[0].legend(loc='upper right', ncol=2, fontsize=9); ax[0].set_ylabel('i, А'); lo, hi = ax[0].get_ylim(); ax[0].set_ylim(min(lo, 0), hi + 0.3*(hi - lo)); ax[1].plot(r['t'][q]*1e6, r['uo'][q], color=BLUE); ax[1].set_ylabel('$u_{вих}$, В'); ax[1].set_xlabel('t, мкс'); ax[1].ticklabel_format(useOffset=False); ax[1].margins(x=0)
    ax[0].set_title(f'L = {L_*1e6:.3g} мкГн, $f_к$ = {f_kHz} кГц, навантаження {load} %: ' + ('РНС' if K >= Kgr else 'РПС')); plt.tight_layout(); plt.show()
    print(f"ΔI_L = {np.ptp(r['il']):.3f} А, ΔU_вих = {np.ptp(r['uo'])*1e3:.1f} мВ, |U_вих| = {u_out(r):.3f} В (теорія {UIN*gain(KIND, DNOM, K):.3f} В)")
interact(explore, kL=widgets.SelectionSlider(options=[0.05, 0.1, 0.2, 0.5, 1.0, 2.0], value=1.0, description='L / L_розр', continuous_update=False),
         f_kHz=widgets.SelectionSlider(options=[50, 100, 200, 400], value=100, description='f_к, кГц', continuous_update=False), load=widgets.SelectionSlider(options=[5, 10, 25, 50, 100], value=100, description='I_н, %', continuous_update=False));
''')
nb.md(r'''
---

## Вимоги до звіту <a class="anchor" id="sec-6"></a>

Звіт має містити:

1. титульний аркуш, мету роботи, номер варіанту та вихідні дані;
2. схему перетворювача з позначеними струмами й напругами, еквівалентні схеми для обох станів ключа;
3. виведення регулювальної характеристики **своєї** схеми з балансу вольт-секунд;
4. розрахунок $D$, $L$, $C$ (для SEPIC — також $C_1$), струмів і напруг ключа та діода з проміжними числами;
5. осцилограми усталеного режиму з поясненням кожного інтервалу;
6. таблицю «розрахунок — моделювання» (п. 5.3) і таблицю для трьох вхідних напруг (п. 5.4);
7. регулювальну та навантажувальну характеристики, значення граничного струму;
8. розподіл втрат, ККД і пропозиції, як його підвищити;
9. результати досліду з повзунками (п. 5.8) та висновки.

---

## Контрольні запитання <a class="anchor" id="sec-7"></a>

1. Поясніть принцип дії понижувального перетворювача. Чому середня напруга на дроселі в усталеному режимі дорівнює нулю?
2. Як підвищувальний перетворювач отримує напругу, вищу за вхідну? Звідки береться струм навантаження, коли ключ замкнений?
3. Поясніть принцип дії інвертувального перетворювача. Чому його вихідна напруга має протилежну полярність?
4. Зобразіть схему SEPIC. Чому дорівнює напруга розділового конденсатора і чому?
5. За якою вхідною напругою обирають індуктивність у кожній з чотирьох схем?
6. Чим відрізняються пульсації вихідної напруги понижувальної та підвищувальної схем? Яка роль ESR конденсатора?
7. Що таке режим переривчастих струмів? Як у ньому залежить вихідна напруга від навантаження?
8. Чому не можна вмикати підвищувальний, інвертувальний перетворювач чи SEPIC без навантаження зі сталим $D$?
9. Чим відрізняються втрати провідності від втрат перемикання? Як кожні з них залежать від частоти й струму?
10. Чому при низькій вихідній напрузі діод замінюють транзистором (синхронне випрямлення)?
11. Навіщо потрібні вхідний і вихідний фільтри перетворювача? Чому вхідний фільтр демпфують?
12. Чому реальний коефіцієнт підвищення має максимум і як його обмежує опір дроселя?
''')
nb.conclusions()
nb.md(r'''
---

## Література <a class="anchor" id="sec-8"></a>

1. Лекція 5 «Понижувальний перетворювач» і Лекція 6 «Підвищувальний, інвертувальний, Ćuk та SEPIC перетворювачі» цього курсу.
2. Erickson R. W., Maksimović D. Fundamentals of Power Electronics. — 3rd ed. — Springer, 2020.
3. Mohan N., Undeland T. M., Robbins W. P. Power Electronics: Converters, Applications, and Design. — 3rd ed. — Wiley, 2003.
''')
nb.footer()
nb.save()
