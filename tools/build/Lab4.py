from nbgen import Lab

nb = Lab('4')
nb.header(['Навчитися розраховувати однофазні інвертори напруги, інвертори струму та трирівневі інвертори NPC, FC і T-type',
           'Побудувати моделі перетворювачів у PySpice/ngspice і перевірити розрахунок',
           'Дослідити форму та спектр напруги до і після фільтра, вплив індексу модуляції та частоти комутації'])
nb.toc([
    (0, 'Короткі теоретичні відомості', 'theory'),
    (1, 'Напруга, струм та індекс модуляції', 'th-m'),
    (1, 'Вихідний фільтр', 'th-filter'),
    (1, 'Ланка постійного струму та навантаження ключів', 'th-link'),
    (0, 'Варіанти завдань', 'variants'),
    (0, 'Розрахунок інвертора', 'calc'),
    (0, 'Схема інвертора за варіантом', 'scheme'),
    (0, 'Керівні сигнали', 'gates'),
    (0, 'Модель у ngspice', 'model'),
    (1, 'Часові діаграми до і після фільтра', 'waves'),
    (1, 'Спектр і коефіцієнт гармонік', 'spectrum'),
    (1, 'Порівняння розрахунку й моделювання', 'compare'),
    (0, 'Ланка постійного струму', 'link'),
    (0, 'Вплив індексу модуляції та частоти комутації', 'influence'),
    (0, 'Вимоги до звіту', 'report'),
    (0, 'Контрольні запитання', 'questions'),
    (0, 'Висновки', 'conclusions'),
    (0, 'Рекомендована література', 'references'),
])
nb.md(r'''
# Короткі теоретичні відомості <a class="anchor" id="theory"></a>

Детальний матеріал — у Лекції 12 (однофазні інвертори) та Лекції 13 (багаторівневі схеми). У роботі порівнюються п'ять перетворювачів:

| Тип | Позначення | Схема | Рівні на вході фільтра |
|---|---|---|---|
| Інвертор напруги | `VSI` | міст, однополярна ШІМ | $+U_d,\ 0,\ -U_d$ |
| Інвертор струму | `CSI` | міст із послідовними діодами | струм $+I_d,\ 0,\ -I_d$ |
| Трирівневий із фіксувальними діодами | `NPC` | одне плече, навантаження до середньої точки | $\pm U_d/2,\ 0$ |
| Трирівневий із плаваючим конденсатором | `FC` | те саме | $\pm U_d/2,\ 0$ |
| Трирівневий T-type | `T` | те саме | $\pm U_d/2,\ 0$ |

## Напруга, струм та індекс модуляції <a class="anchor" id="th-m"></a>

Позначимо $U_s$ — висоту імпульсу на вході фільтра: $U_s=U_d$ для мостового інвертора, $U_s=U_d/2$ для трирівневого плеча. За синусоїдної ШІМ

$$U_{1m}=m\,U_s,\qquad m\le1;\qquad\text{для інвертора струму}\quad I_{1m}=m\,I_d.$$

Напругу $U_d$ обирають так, щоб залишити запас: $m\approx0{,}85$. Коефіцієнт гармонік імпульсної напруги (або струму) **до фільтра** для всіх п'яти схем однаковий, бо імпульси $\pm U_s$ займають частку часу $m|\sin\vartheta|$:

$$K_г=\sqrt{\frac{4}{\pi m}-1}.$$

## Вихідний фільтр <a class="anchor" id="th-filter"></a>

Нехай $f_{еф}$ — частота пульсацій на вході фільтра: $2f_к$ для `VSI` і `FC`, $f_к$ для `NPC` і `T` (синфазні опорні сигнали двох смуг), $2f_к$ для `CSI`. Найбільший розмах пульсацій струму дроселя (за коефіцієнта заповнення 0,5) та напруги конденсатора

$$\boxed{\Delta I_L=\frac{U_s}{4Lf_{еф}}},\qquad\Delta U_{вих}=\frac{\Delta I_L}{8Cf_{еф}}.$$

Резонансну частоту $f_0=\dfrac{1}{2\pi\sqrt{LC}}$ обираємо $f_{еф}/10$: гармоніки комутації послаблюються у ≈100 разів. На основній частоті фільтр із навантаженням $R_н$ має коефіцієнт передачі

$$|H(f_1)|=\frac{1}{\sqrt{(1-\omega_1^2LC)^2+(\omega_1L/R_н)^2}},$$

який враховуємо у виборі $m$.

В **інверторі струму** фільтр дуальний — лише конденсатор:

$$\Delta U_{вих}=\frac{I_d}{4Cf_{еф}},\qquad I_{1m}=U_m\sqrt{\frac1{R_н^2}+(\omega_1C)^2}.$$

## Ланка постійного струму та навантаження ключів <a class="anchor" id="th-link"></a>

Пульсації ланки мають низьку частоту й від $f_к$ не залежать ($\cos\varphi=1$):

| Схема | Накопичувач | Пульсації |
|---|---|---|
| `VSI` | $C_d$ | розмах $\Delta U_d=\dfrac{S}{\omega_1C_dU_d}$, частота $2f_1$ |
| `NPC`, `T` | $C_1=C_2=C$ | амплітуда потенціалу точки 0: $\dfrac{8}{3\pi}\cdot\dfrac{mI_m}{2\omega_1C}$, частота $f_1$ |
| `FC` | $C_1=C_2=C$ | амплітуда потенціалу точки 0: $\dfrac{I_m}{2\omega_1C}$, частота $f_1$ |
| `CSI` | $L_d$ | розмах $\Delta I_d=\dfrac{S}{\omega_1L_dI_d}$, частота $2f_1$ |

Для трирівневих плечей у середню точку повертається струм навантаження, тож її потенціал коливається з основною частотою. У схемах `NPC` і `T` під час нульового рівня плече забирає цей струм назад, тож середній за період комутації струм точки 0 дорівнює $m|\sin\vartheta|\,i$, а перша гармоніка функції $|\sin\vartheta|\sin\vartheta$ становить $\tfrac{8}{3\pi}$. Плече `FC` з точкою 0 не з'єднане зовсім, тому конденсатори приймають **увесь** струм навантаження.

| Схема | Напруга на VT1 | Діюче значення струму VT1 |
|---|---|---|
| `VSI` | $U_d$ | $I_m/2$ |
| `FC` | $U_d/2$ | $I_m/2$ |
| `NPC` | $U_d/2$ | $I_m\sqrt{2m/(3\pi)}$ |
| `T` | $U_d$ (VT2, VT3: $U_d/2$) | $I_m\sqrt{2m/(3\pi)}$ |
| `CSI` | $\pm U_m$ | $I_d/\sqrt2$ |

Плаваючий конденсатор схеми `FC`: $\Delta U_{Cф}\approx\dfrac{I_m}{8mC_фf_к}$.
''')
nb.setup(r'''
# ---------- допоміжні функції для інверторів ----------
def tri(t, f, phase=0.0):
    """Трикутна опорна напруга −1…+1 (мінімум на початку періоду, phase — частка періоду)."""
    return 1 - 4*np.abs((np.asarray(t)*f + phase) % 1 - 0.5)

def crossings(t, d):
    """Моменти зміни знака d(t) (лінійна інтерполяція) і початковий логічний стан."""
    s = d > 0; k = np.flatnonzero(s[1:] != s[:-1])
    return t[k] - d[k]*(t[k+1] - t[k])/(d[k+1] - d[k]), bool(s[0])

def gate(c, name, t, d, dead=0.0, tr=2e-8, on_delay=True):
    """Керівний сигнал 0/1 В у вузлі name: 1, коли d(t) > 0. dead — затримка кожного ввімкнення (мертвий час)
    або, якщо on_delay=False, затримка кожного вимкнення (перекриття для інвертора струму)."""
    te, s = crossings(t, d); state = [(0.0, float(s))]; ev = []
    for x in te:
        s = not s; ev.append([x + (dead if s == on_delay else 0.0), s])
    k = 0
    while k < len(ev) - 1:                          # імпульси, коротші за затримку, випадають
        if ev[k+1][0] - ev[k][0] < 1.5*tr: del ev[k:k+2]; k = max(k - 1, 0)
        else: k += 1
    for x, s in ev:
        if x > tr: state += [(x - tr/2, float(not s)), (x + tr/2, float(s))]
    c.PieceWiseLinearVoltageSource(name, name, c.gnd, values=state)

def leg(c, n, hi, out, lo, t, d, dead=0.0, sw='SW_10M'):
    """Плече моста: верхній ключ (увімкнений при d > 0) і нижній (d < 0), обидва зі зворотними діодами."""
    gate(c, f'g{n}h', t, d, dead); gate(c, f'g{n}l', t, -d, dead)
    c.S(f'{n}h', hi, out, f'g{n}h', c.gnd, model=sw); c.D(f'{n}h', out, hi, model='D_IDEAL')
    c.S(f'{n}l', out, lo, f'g{n}l', c.gnd, model=sw); c.D(f'{n}l', lo, out, model='D_IDEAL')

def table(rows, unit='В'):
    """Таблиця: величина | формула | ngspice | похибка."""
    print(f'{"Величина":<44}{"формула":>10}{"ngspice":>10}{"похибка":>10}')
    for r in rows:
        name, a, b = r[:3]; u = r[3] if len(r) > 3 else unit
        print(f'{name:<44}{a:>10.4g}{b:>10.4g}{(b/a - 1)*100:>8.1f} %   {u}')

def fet(d, x, y, name):
    """МДН-ключ зі зворотним діодом: вісь стік–витік на x, центр на y; назва ліворуч угорі."""
    q = d.add(MosfetD().theta(0).at((x - 1.5, y)))
    d.add(elm.Label().at((x - 1.4, y + 0.5)).label(name, fontsize=12))
    return q

def wire(d, *pts, **kw):
    """Ламаний провід через точки pts."""
    for a, b in zip(pts[:-1], pts[1:]):
        d.add(elm.Line(**kw).endpoints(a, b))

def block(d, x, y, w, h, text, fs=11):
    """Прямокутний функціональний блок: ліва середина в (x, y), ширина w, висота h."""
    wire(d, (x, y - h/2), (x + w, y - h/2), (x + w, y + h/2), (x, y + h/2), (x, y - h/2))
    d.add(elm.Label().at((x + w/2, y)).label(text, loc='center', halign='center', valign='center', fontsize=fs))
''')
nb.md(r'''
# Варіанти завдань <a class="anchor" id="variants"></a>

Спроєктуйте, розрахуйте та промоделюйте перетворювач за своїм варіантом. Вихід однофазний, напруга й струм — діючі значення, навантаження активне.

| Тип перетворювача | 220 В, 50 Гц, 1 А | 220 В, 50 Гц, 10 А | 115 В, 400 Гц, 10 А | 115 В, 400 Гц, 1 А |
|---|:---:|:---:|:---:|:---:|
| Інвертор напруги (`VSI`) | 1 | 2 | 3 | 4 |
| Інвертор струму (`CSI`) | 5 | 6 | 7 | 8 |
| Трирівневий NPC (`NPC`) | 9 | 10 | 11 | 12 |
| Трирівневий із плаваючим конденсатором (`FC`) | 13 | 14 | 15 | 16 |
| Трирівневий T-type (`T`) | 17 | 18 | 19 | 20 |

**Впишіть номер свого варіанта** у наступну комірку і виконайте всі комірки (*Run → Run All Cells*).
''')
nb.code(r'''
VARIANT = 1        # <-- ваш варіант (1…20)

TYPES = ['VSI', 'CSI', 'NPC', 'FC', 'T']
NAMES = {'VSI': 'інвертор напруги (міст)', 'CSI': 'інвертор струму', 'NPC': 'трирівневий NPC',
         'FC': 'трирівневий із плаваючим конденсатором', 'T': 'трирівневий T-type'}
OUTPUTS = [(220.0, 50.0, 1.0), (220.0, 50.0, 10.0), (115.0, 400.0, 10.0), (115.0, 400.0, 1.0)]     # U, В; f1, Гц; I, А
VARIANTS = {4*a + b + 1: (kind, *out) for a, kind in enumerate(TYPES) for b, out in enumerate(OUTPUTS)}

kind, U, f1, I = VARIANTS[VARIANT]
print(f'Варіант {VARIANT}: {NAMES[kind]}, вихід {U:g} В, {f1:g} Гц, {I:g} А')
''', hidden=False)
nb.md(r'''
# Розрахунок інвертора <a class="anchor" id="calc"></a>

**Крок 1.** Визначаємо амплітуди, опір навантаження та потужність: $U_m=\sqrt2U$, $I_m=\sqrt2I$, $R_н=U/I$, $S=UI$.

**Крок 2.** Обираємо частоту комутації: 10 кГц для 50 Гц і 40 кГц для 400 Гц.

**Крок 3.** Обираємо напругу ланки $U_d$ (округлюємо догори до 10 В) або, для інвертора струму, струм $I_d$.

**Крок 4.** Розраховуємо фільтр: допустимі пульсації $\Delta I_L=0{,}3I_m$, $f_0=f_{еф}/10$; для інвертора струму $\Delta U_{вих}=0{,}1U_m$. Ємності округлюємо до ряду E12, індуктивності — до двох значущих цифр.

**Крок 5.** Уточнюємо $m$ з урахуванням коефіцієнта передачі фільтра.

**Крок 6.** Знаходимо елементи ланки, напруги та струми ключів.

Функція `design` виконує ці кроки для будь-якого варіанта. Проміжні результати перевірте вручну і наведіть у звіті.
''')
nb.code(r'''
def e12(x):
    """Найближчий номінал ряду E12."""
    s = np.array([1, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10]); k = 10.0**np.floor(np.log10(x)); return float(k*s[np.argmin(np.abs(s - x/k))])
def r2(x):
    """Округлення до двох значущих цифр."""
    return float(f'{x:.1e}')

def design(kind, U, f1, I, m0=0.85):
    p = dict(kind=kind, U=U, f1=f1, I=I); w = 2*np.pi*f1
    # 1. навантаження
    p['Um'], p['Im'], p['R'], p['S'] = np.sqrt(2)*U, np.sqrt(2)*I, U/I, U*I
    # 2. частоти
    p['fk'] = 10e3 if f1 < 100 else 40e3; p['fef'] = p['fk']*(1 if kind in ('NPC', 'T') else 2)
    if kind == 'CSI':
        # 3–5. струм ланки та конденсатор фільтра
        p['C'] = e12(p['Im']/m0/(4*p['fef']*0.1*p['Um'])); p['I1m'] = p['Um']*np.hypot(1/p['R'], w*p['C'])
        p['m'] = m0; p['Id'] = p['I1m']/m0; p['dU'] = p['Id']/(4*p['C']*p['fef'])
        # 6. ланка і ключі
        p['Ld'] = r2(p['S']/(w*p['Id']*0.2*p['Id'])); p['dlink'] = p['S']/(w*p['Id']*p['Ld'])
        p['Uvt'], p['Ivt'], p['Uin'] = p['Um'], p['Id']/np.sqrt(2), p['S']/p['Id']
    else:
        # 3. напруга ланки
        nU = 1 if kind == 'VSI' else 2; p['Ud'] = 10*np.ceil(nU*p['Um']/m0/10); p['Us'] = p['Ud']/nU
        # 4. фільтр
        p['L'] = r2(p['Us']/(4*p['fef']*0.3*p['Im'])); p['C'] = e12(1/(p['L']*(2*np.pi*p['fef']/10)**2)); p['f0'] = 1/(2*np.pi*np.sqrt(p['L']*p['C']))
        p['dI'] = p['Us']/(4*p['L']*p['fef']); p['dU'] = p['dI']/(8*p['C']*p['fef'])
        # 5. індекс модуляції
        p['H'] = 1/np.hypot(1 - w**2*p['L']*p['C'], w*p['L']/p['R']); p['m'] = p['Um']/p['H']/p['Us']; p['ILm'] = p['Um']*np.hypot(1/p['R'], w*p['C'])
        # 6. ланка і ключі
        if kind == 'VSI': p['Cd'] = e12(p['S']/(w*p['Ud']*0.05*p['Ud'])); p['dlink'] = p['S']/(w*p['Cd']*p['Ud'])
        else:
            i0 = p['ILm']*(1 if kind == 'FC' else 8/3/np.pi*p['m'])                 # амплітуда струму середньої точки
            p['Cd'] = e12(i0/(2*w*0.025*p['Ud'])); p['dlink'] = i0/(2*w*p['Cd'])
        p['Uvt'] = p['Ud']/2 if kind in ('NPC', 'FC') else p['Ud']
        p['Ivt'] = p['ILm']/2 if kind in ('VSI', 'FC') else p['ILm']*np.sqrt(2*p['m']/3/np.pi)
        if kind == 'FC': p['Cf'] = e12(p['Im']/(8*p['m']*p['fk']*0.05*p['Ud']/2)); p['dUf'] = p['Im']/(8*p['m']*p['Cf']*p['fk'])
    p['THD0'] = np.sqrt(4/np.pi/p['m'] - 1)
    return p

P = design(kind, U, f1, I)
LABELS = [('Um', 'Амплітуда вихідної напруги Um', 'В', 1), ('Im', 'Амплітуда струму навантаження Im', 'А', 1), ('R', 'Опір навантаження Rн', 'Ом', 1), ('S', 'Потужність S', 'ВА', 1),
          ('fk', 'Частота комутації fк', 'кГц', 1e-3), ('fef', 'Частота пульсацій fеф', 'кГц', 1e-3), ('Ud', 'Напруга ланки Ud', 'В', 1), ('Id', 'Струм ланки Id', 'А', 1), ('Uin', 'Середня напруга на вході моста', 'В', 1),
          ('m', 'Індекс модуляції m', '', 1), ('L', 'Дросель фільтра L', 'мГн', 1e3), ('C', 'Конденсатор фільтра C', 'мкФ', 1e6), ('f0', 'Резонансна частота фільтра f0', 'кГц', 1e-3),
          ('dI', 'Пульсації струму дроселя ΔI_L (розмах)', 'А', 1), ('dU', 'Пульсації вихідної напруги ΔU (розмах)', 'В', 1), ('Cd', 'Конденсатор ланки Cd (C1 = C2)', 'мкФ', 1e6), ('Ld', 'Дросель ланки Ld', 'мГн', 1e3),
          ('Cf', 'Плаваючий конденсатор Cф', 'мкФ', 1e6), ('dUf', 'Пульсації напруги Cф', 'В', 1), ('Uvt', 'Найбільша напруга на VT1', 'В', 1), ('Ivt', 'Діючий струм VT1', 'А', 1), ('THD0', 'Коефіцієнт гармонік до фільтра', '%', 100)]
for key, txt, unit, k in LABELS:
    if key in P: print(f'{txt:<44}{P[key]*k:>10.4g} {unit}')
''', hidden=False)
nb.md(nb.box('note', 'як обирати реальні прилади', r'''
Робоча напруга ключа має перевищувати розраховану щонайменше на 30–50 %, адже індуктивності монтажу створюють викиди. За струмом вибирають прилад так, щоб температура кристала з урахуванням втрат (Лекція 2) не перевищувала допустимої. Конденсатори ланки працюють зі значним низькочастотним струмом, тож перевіряють і його допустиме діюче значення.
'''))
nb.md(r'''
# Схема інвертора за варіантом <a class="anchor" id="scheme"></a>

Наступна комірка будує схему відповідно до типу з вашого варіанта. У трирівневих схемах виводи з позначкою 0 — це один вузол (середня точка дільника).
''')
nb.code(r'''
def draw_filter(d, x, y, csi=False, ret='0'):
    """Фільтр і навантаження праворуч від точки (x, y); нижній провід — вивід ret."""
    if not csi: d.add(elm.Inductor().endpoints((x, y), (x + 2.4, y)).label('$L$'))
    else: wire(d, (x, y), (x + 2.4, y))
    wire(d, (x + 2.4, y), (x + 5.2, y)); d.add(elm.Dot().at((x + 2.7, y))); d.add(elm.Dot().at((x + 2.7, y - 2.4)))
    d.add(elm.Capacitor().endpoints((x + 2.7, y), (x + 2.7, y - 2.4)).label('$C$', loc='bottom')); d.add(elm.Resistor().endpoints((x + 5.2, y), (x + 5.2, y - 2.4)).label('$R_н$', loc='bottom')); wire(d, (x + 5.2, y - 2.4), (x + 2.7, y - 2.4))
    if ret: wire(d, (x + 2.7, y - 2.4), (x + 1.8, y - 2.4)); d.add(elm.Dot(open=True).at((x + 1.72, y - 2.4))); d.add(elm.Label().at((x + 1.4, y - 2.5)).label(ret))

def draw_inverter(kind):
    with schemdraw.Drawing(fontsize=13, unit=2.2) as d:
        if kind in ('VSI', 'CSI'):
            H = 6 if kind == 'VSI' else 8; ya = H/2; d.add(EMF().endpoints((0, 0), (0, H)).label('$U_d$' if kind == 'VSI' else '$E$')); wire(d, (0, 0), (9, 0))
            if kind == 'VSI': wire(d, (0, H), (9, H)); d.add(elm.Capacitor().endpoints((1.4, H), (1.4, 0)).label('$C_d$', loc='bottom')); d.add(elm.Dot().at((1.4, H))); d.add(elm.Dot().at((1.4, 0)))
            else: d.add(elm.Inductor().endpoints((0, H), (2.6, H)).label('$L_d$')); wire(d, (2.6, H), (9, H)); d.add(elm.Label(color='#dc2626').at((1.4, H - 0.9)).label('$I_d\\ \\rightarrow$'))
            for x, a, b, nm in [(4.6, 1, 2, 'a'), (9, 3, 4, 'b')]:
                if kind == 'VSI':
                    fet(d, x, 4.5, f'VT{a}'); fet(d, x, 1.5, f'VT{b}'); wire(d, (x, 6), (x, 5.6)); wire(d, (x, 3.4), (x, 2.6)); wire(d, (x, 0.4), (x, 0))
                else:
                    for y, q in [(6.9, a), (2.9, b)]: d.add(Igbt().theta(0).at((x - 1.5, y))); d.add(elm.Label().at((x - 1.4, y + 0.5)).label(f'VT{q}')); d.add(elm.Diode().endpoints((x, y - 1.1), (x, y - 2.6)).label(f'VD{q}', loc='bottom'))
                    wire(d, (x, 4.3), (x, 4)); wire(d, (x, 0.3), (x, 0))
                d.add(elm.Dot().at((x, ya))); d.add(elm.Label().at((x + 0.3 if kind == 'VSI' else x - 0.4, ya + (0.4 if kind == 'VSI' else -0.05))).label(nm))
            d.add(elm.Dot().at((4.6, H))); d.add(elm.Dot().at((4.6, 0)))
            # вивід a — над схемою до фільтра, вивід b — нижній провід навантаження
            top = H + 1; wire(d, (4.6, ya), (6.3, ya), (6.3, top), (10.8, top)); draw_filter(d, 10.8, top, kind == 'CSI', None); wire(d, (13.5, top - 2.4), (13.5, ya), (9, ya))
        else:
            H = 12 if kind != 'T' else 7; mid = H/2; x = 8.5 if kind != 'T' else 10.5
            d.add(EMF().endpoints((0, 0), (0, H)).label('$U_d$')); wire(d, (0, H), (x, H)); wire(d, (0, 0), (x, 0))
            d.add(elm.Capacitor().endpoints((2.2, H), (2.2, mid)).label('$C_1$', loc='bottom')); d.add(elm.Capacitor().endpoints((2.2, mid), (2.2, 0)).label('$C_2$', loc='bottom'))
            for q in [H, mid, 0]: d.add(elm.Dot().at((2.2, q)))
            d.add(elm.Label().at((1.8, mid - 0.1)).label('0')); d.add(elm.Dot().at((x, mid)))
            if kind == 'T':
                fet(d, x, 5.4, 'VT1'); fet(d, x, 1.5, 'VT4'); wire(d, (x, 7), (x, 6.5)); wire(d, (x, 4.3), (x, 2.6)); wire(d, (x, 0.4), (x, 0))
                d.add(MosfetD().theta(90).at((4.7, 2.0))); d.add(MosfetD().flip().theta(90).at((7.1, 2.0))); wire(d, (2.2, 3.5), (3.6, 3.5)); wire(d, (5.8, 3.5), (6.0, 3.5)); wire(d, (8.2, 3.5), (x, 3.5))
                d.add(elm.Label().at((4.05, 2.15)).label('VT2')); d.add(elm.Label().at((7.8, 2.15)).label('VT3'))
            else:
                for k, y in enumerate((10.5, 7.5, 4.5, 1.5)): fet(d, x, y, f'VT{k + 1}'); wire(d, (x, y + 1.5), (x, y + 1.1)); wire(d, (x, y - 1.1), (x, y - 1.5))
                wire(d, (5.2, 9), (x, 9)); wire(d, (5.2, 3), (x, 3)); d.add(elm.Dot().at((x, 9))); d.add(elm.Dot().at((x, 3)))
                if kind == 'NPC': wire(d, (2.2, 6), (5.2, 6)); d.add(elm.Dot().at((5.2, 6))); d.add(elm.Diode().endpoints((5.2, 6), (5.2, 9)).label('VD5')); d.add(elm.Diode().endpoints((5.2, 3), (5.2, 6)).label('VD6'))
                else: d.add(elm.Capacitor().endpoints((5.2, 9), (5.2, 3)).label('$C_ф$', loc='bottom').label('$U_d/2$', loc='top')); d.add(elm.Label().at((5.55, 6.45)).label('+'))
            wire(d, (x, mid), (x + 1.3, mid)); draw_filter(d, x + 1.3, mid)

if SCHEMDRAW_AVAILABLE: draw_inverter(kind)
''')
nb.md(r'''
# Керівні сигнали <a class="anchor" id="gates"></a>

- `VSI` та `CSI` — однополярна ШІМ: завдання $\pm m\sin\omega_1t$ порівнюються зі спільним трикутним сигналом. В інверторі струму замість мертвого часу використано коротке **перекриття** 50 нс.
- `NPC` та `T` — два синфазні трикутні сигнали у верхній і нижній смугах; комплементарні пари VT1–VT3 і VT2–VT4.
- `FC` — два трикутні сигнали повної амплітуди, зсунуті на $180^\circ$; пари VT1–VT4 і VT2–VT3.

На рисунку частоту опорних сигналів для наочності зменшено до $20f_1$.
''')
nb.code(r'''
def modulator(kind, tm, m, f1, fk):
    """Сигнали різниці «завдання − опорний» для ключів VT1…VT4 (ключ відкритий, коли сигнал додатний); також завдання й опорні сигнали."""
    r = m*np.sin(2*np.pi*f1*tm); k = tri(tm, fk)
    if kind == 'VSI': return {1: r - k, 2: k - r, 3: -r - k, 4: r + k}, [r, -r], [k]
    if kind == 'CSI': return {1: r - k, 3: k - r, 2: -r - k, 4: r + k}, [r, -r], [k]
    if kind == 'FC': k2 = tri(tm, fk, 0.5); return {1: r - k, 4: k - r, 2: r - k2, 3: k2 - r}, [r], [k, k2]
    a, b = (k + 1)/2, (k - 1)/2; return {1: r - a, 3: a - r, 2: r - b, 4: b - r}, [r], [a, b]

tg4 = np.linspace(0, 1/f1, 8001); dg, rg, kg = modulator(kind, tg4, P['m'], f1, 20*f1)
fig, ax = plt.subplots(5, 1, figsize=(11, 6.5), sharex=True, gridspec_kw=dict(height_ratios=[3, 1, 1, 1, 1]))
for y, cl in zip(kg, ('#9ca3af', '#93c5fd')): ax[0].plot(tg4*1e3, y, color=cl, lw=1)
for y, cl in zip(rg, ('#dc2626', '#f59e0b')): ax[0].plot(tg4*1e3, y, color=cl)
ax[0].set_title(f'{NAMES[kind]}: завдання, опорні сигнали та стани ключів')
for q in range(1, 5): ax[q].fill_between(tg4*1e3, 0, dg[q] > 0, step='mid', color='#2563eb', alpha=0.75); ax[q].set_ylabel(f'VT{q}', rotation=0, labelpad=18); ax[q].set_yticks([]); ax[q].set_ylim(0, 1.15)
ax[4].set_xlabel('t, мс'); plt.tight_layout(); plt.show()
''')
nb.md(r'''
# Модель у ngspice <a class="anchor" id="model"></a>

Функція `simulate` складає схему за типом перетворювача. Ключі — керовані напругою, з опором 10 мОм; діоди майже ідеальні. Параметр `link=False` означає ідеальну ланку (джерело сталої напруги або струму), `link=True` — ланку з розрахованими конденсаторами чи дроселем. Моделювання починається з розрахованих початкових умов і триває два періоди, аналізується останній.
''')
nb.code(r'''
def simulate(p, m=None, fk=None, link=False, n=2, step=30):
    kind, f1 = p['kind'], p['f1']; m = m or p['m']; fk = fk or p['fk']; T1 = 1/f1; w1 = 2*np.pi*f1; R, C = p['R'], p['C']
    tm = np.linspace(0, n*T1, int(round(n*fk/f1))*200 + 1); s, _, _ = modulator(kind, tm, m, f1, fk); mm = min(m, 1.0)
    c = Circuit(kind); c.include(lib('power')); Y = 1/R + 1j*w1*C
    for q, x in s.items(): gate(c, f'g{q}', tm, x, dead=5e-8 if kind == 'CSI' else 0.0, on_delay=kind != 'CSI')
    def sw(q, a, b, model='SW_10M'): c.S(q, a, b, f'g{q}', c.gnd, model=model); c.D(q, b, a, model='D_IDEAL')
    if kind == 'CSI':
        Id = p['Id']; Uo = mm*Id/Y
        if link: c.V('e', 'e', c.gnd, p['Uin']); c.L('d', 'e', 'p', p['Ld'], initial_condition=Id)
        else: c.I('d', c.gnd, 'p', Id)
        c.R('p', 'p', c.gnd, 1e6); c.V('s1', 'p', 'p1', 0)
        for q, a, b in [(1, 'p1', 'a'), (3, 'p', 'b'), (2, 'a', c.gnd), (4, 'b', c.gnd)]: c.S(q, a, f'k{q}', f'g{q}', c.gnd, model='SW_10M'); c.D(q, f'k{q}', b, model='D_IDEAL')
        c.V('i', 'a', 'o', 0); ret = 'b'
    else:
        Uo = mm*p['Us']/(1 + 1j*w1*p['L']*Y); Ud = p['Ud']
        if kind == 'VSI':
            if link: c.I('d', c.gnd, 'p', p['S']/Ud); c.C('d', 'p', c.gnd, p['Cd'], initial_condition=Ud)
            else: c.V('d', 'p', c.gnd, Ud)
            nn, ret = c.gnd, 'b'
        else:
            nn, ret = 'n', c.gnd
            if link: c.V('d', 'p', 'n', Ud); c.C('d1', 'p', c.gnd, p['Cd'], initial_condition=Ud/2 + p['dlink']); c.C('d2', c.gnd, 'n', p['Cd'], initial_condition=Ud/2 - p['dlink'])
            else: c.V('d1', 'p', c.gnd, Ud/2); c.V('d2', c.gnd, 'n', Ud/2)
        c.V('s1', 'p', 'p1', 0)
        if kind == 'VSI': sw(1, 'p1', 'a'); sw(2, 'a', nn); sw(3, 'p', 'b'); sw(4, 'b', nn)
        elif kind == 'T': sw(1, 'p1', 'a'); sw(4, 'a', nn); sw(2, c.gnd, 'y'); sw(3, 'a', 'y')
        else:
            sw(1, 'p1', 'x'); sw(2, 'x', 'a'); sw(3, 'a', 'y'); sw(4, 'y', nn)
            if kind == 'NPC': c.D(5, c.gnd, 'x', model='D_IDEAL'); c.D(6, 'y', c.gnd, model='D_IDEAL')
            else: c.C('f', 'x', 'y', p['Cf'], initial_condition=Ud/2)
        c.V('i', 'a', 'q', 0); c.L(1, 'q', 'o', p['L'], initial_condition=(Uo*Y).imag)
    c.C(1, 'o', ret, C, initial_condition=Uo.imag); c.R(1, 'o', ret, R)
    an = tran_checked(c, n*T1, 1/fk/step); t = np.array(an.time); w = tail(t, T1); v = lambda q: np.array(an[q])[w] if q != c.gnd else 0.0; r = dict(t=t[w] - t[w][0], iL=np.array(an.branches['vi'])[w], i1=np.array(an.branches['vs1'])[w])
    r['uo'] = v('o') - v(ret); r['ua'] = v('a') - v(ret); r['up'] = v('p') if link or kind == 'CSI' else np.full(w.sum(), p.get('Us', 0.0))
    r['uvt'] = v('p1') - v({'VSI': 'a', 'CSI': 'k1', 'T': 'a'}.get(kind, 'x')); r['in'] = r['iL'] if kind == 'CSI' else r['ua']       # імпульсна величина до фільтра
    if kind == 'CSI': r['uvt'] = v('p1') - v('a')                                     # транзистор разом із послідовним діодом
    if link: r['link'] = np.array(an.branches['ld'])[w] if kind == 'CSI' else r['up']
    if kind == 'FC': r['uf'] = v('x') - v('y')
    return r

RES = simulate(P); print(f"Розраховано {len(RES['t'])} точок останнього періоду; діюче значення вихідної напруги {rms(RES['t'], RES['uo']):.1f} В")
''')
nb.md(r'''
## Часові діаграми до і після фільтра <a class="anchor" id="waves"></a>

Зліва — повний період, справа — кілька періодів комутації поблизу моменту, коли коефіцієнт заповнення імпульсів дорівнює 0,5 і пульсації найбільші.
''')
nb.code(r'''
def show_waves(p, r):
    csi = p['kind'] == 'CSI'; t = r['t']; ms = t*1e3; t0 = np.arcsin(min(0.5/p['m'], 1))/(2*np.pi*p['f1']); z = np.abs(t - t0) < 2.2/p['fef']
    rows = [(r['in'], '$i_{ab}$, А' if csi else 'до фільтра, В', '#2563eb'), (r['uvt'] if csi else r['iL'], '$u_{VT1+VD1}$, В' if csi else '$i_L$, А', '#dc2626'), (r['uo'], '$u_{вих}$, В', '#16a34a')]
    fig, ax = plt.subplots(3, 2, figsize=(14, 8), sharex='col', gridspec_kw=dict(width_ratios=[1.7, 1]))
    for j, (y, lab, cl) in enumerate(rows):
        ax[j, 0].plot(ms, y, color=cl, lw=0.7 if j < 2 else 2); ax[j, 0].set_ylabel(lab); ax[j, 1].plot((t[z] - t0)*1e6, y[z], color=cl); ax[j, 1].set_ylabel(lab)
    ax[0, 0].set_title(f"{NAMES[p['kind']]}: період основної частоти"); ax[0, 1].set_title('збільшений фрагмент'); ax[2, 0].set_xlabel('t, мс'); ax[2, 1].set_xlabel('t, мкс'); plt.tight_layout(); plt.show()

show_waves(P, RES)
''')
nb.md(r'''
## Спектр і коефіцієнт гармонік <a class="anchor" id="spectrum"></a>
''')
nb.code(r'''
def harm(t, x, f1, n, N=16384):
    """Гармоніки імпульсної напруги: усереднення по N відрізках періоду не дає похибки накладання спектрів від крутих фронтів."""
    q = np.concatenate([[0], np.cumsum(0.5*(x[1:] + x[:-1])*np.diff(t))]); y = np.diff(np.interp(np.linspace(t[0], t[0] + 1/f1, N + 1), t, q))*N*f1
    A = 2*np.abs(np.fft.rfft(y))[:n + 1]/N/np.sinc(np.arange(n + 1)/N); A[0] /= 2; return A

def spectra(p, r):
    """Амплітуди гармонік до і після фільтра до частоти 2,5·f_еф."""
    n = int(2.5*p['fef']/p['f1']); return harm(r['t'], r['in'], p['f1'], n), harm(r['t'], r['uo'], p['f1'], n)

def show_spectra(p, r):
    A, B = spectra(p, r); f = np.arange(len(A))*p['f1']/1e3; fig, ax = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
    for a, X, nm, cl in [(ax[0], A, 'до фільтра', '#2563eb'), (ax[1], B, 'після фільтра', '#16a34a')]:
        a.vlines(f[1:], 1e-3, 100*np.maximum(X[1:]/X[1], 1e-5), color=cl, lw=1.6); a.set_yscale('log'); a.set_ylim(1e-2, 300); a.set_ylabel('% основної'); a.set_title(f'{nm}: THD = {100*thd(X):.2f} % (гармоніки до 2,5$f_{{еф}}$)')
    ax[1].set_xlabel('f, кГц'); plt.tight_layout(); plt.show()

show_spectra(P, RES)
''')
nb.md(r'''
## Порівняння розрахунку й моделювання <a class="anchor" id="compare"></a>

Пульсації вимірюємо так: віднімаємо повільні складові (до 25-ї гармоніки) і шукаємо найбільший розмах залишку в межах періоду пульсацій. Коефіцієнт гармонік до фільтра обчислюємо через діюче значення всієї напруги, щоб урахувати всі гармоніки.
''')
nb.code(r'''
def ripple(t, x, f1, fef, n=25):
    """Найбільший розмах високочастотних пульсацій за період 1/f_еф."""
    tt = np.linspace(t[0], t[0] + 1/f1, 40*int(round(fef/f1)), endpoint=False); y = np.interp(tt, t, x); Y = np.fft.rfft(y); Y[:n + 1] = 0
    z = np.fft.irfft(Y, len(y)).reshape(-1, 40); return np.median(np.sort(np.ptp(z, axis=1))[-7:])

def compare(p, r):
    """Рядки таблиці: величина, розрахунок, ngspice, одиниця."""
    t, f1, csi = r['t'], p['f1'], p['kind'] == 'CSI'; A = harm(t, r['in'], f1, 3); rows = [('Вихідна напруга, діюче значення', p['U'], rms(t, r['uo']), 'В')]
    rows += [('Струм моста, основна гармоніка I1m', p['I1m'], A[1], 'А')] if csi else [('Напруга до фільтра, основна гармоніка', p['m']*p['Us'], A[1], 'В'), ('Струм дроселя, основна гармоніка', p['ILm'], harmonics(t, r['iL'], f1, 3)[1], 'А')]
    rows += [('Коефіцієнт гармонік до фільтра', 100*p['THD0'], 100*np.sqrt(2*rms(t, r['in'])**2/A[1]**2 - 1), '%')]
    if not csi: rows += [('Пульсації струму дроселя ΔI_L', p['dI'], ripple(t, r['iL'], f1, p['fef']), 'А')]
    rows += [('Пульсації вихідної напруги ΔU', p['dU'], ripple(t, r['uo'], f1, p['fef']), 'В'), ('Найбільша напруга на VT1', p['Uvt'], r['uvt'].max(), 'В'), ('Діюче значення струму VT1', p['Ivt'], rms(t, r['i1']), 'А')]
    if csi: rows += [('Середня напруга на вході моста', p['Uin'], avg(t, r['up']), 'В')]
    return rows

print(f'Варіант {VARIANT}: {NAMES[kind]}'); table(compare(P, RES)); print(f"THD вихідної напруги: {100*thd(spectra(P, RES)[1]):.2f} %")
''')
nb.md(r'''
Розбіжність основних величин має становити частки відсотка, а пульсацій — до кількох відсотків. Причини різниці: опір відкритих ключів, пульсації самої вихідної напруги (у формулах її вважають сталою протягом періоду комутації), а в інверторі струму — ще й перекриття. Якщо у вас виникла більша розбіжність, перевірте, чи не змінені формули у функції `design`.
''')
nb.md(r'''
# Ланка постійного струму <a class="anchor" id="link"></a>

Замінимо ідеальне джерело реальною ланкою з розрахованими накопичувачами:

- `VSI` — конденсатор $C_d$, який заряджає сталий струм $P/U_d$;
- `NPC`, `FC`, `T` — дільник $C_1$, $C_2$, під'єднаний до джерела $U_d$; навантаження повертає струм у середню точку;
- `CSI` — дросель $L_d$ між джерелом сталої напруги $E=P/I_d$ і мостом.

Порівняйте коефіцієнт гармонік вихідної напруги з попереднім дослідом: низькочастотні пульсації ланки потрапляють на вихід у вигляді третьої гармоніки, і фільтр її не затримує. У схемі `FC` зсув точки 0 просто додається до вихідної напруги з частотою $f_1$, тому змінюється лише основна гармоніка.
''')
nb.code(r'''
RL = simulate(P, link=True); HL = harmonics(RL['t'], RL['link'], P['f1'], 5); k_l = 1 if kind in ('NPC', 'FC', 'T') else 2; names_l = {'VSI': ('Напруга ланки $u_d$, В', 'Розмах пульсацій U_d', 2, 'В'), 'CSI': ('Струм ланки $i_d$, А', 'Розмах пульсацій I_d', 2, 'А')}.get(kind, ('Напруга на $C_1$, В', 'Амплітуда коливань точки 0', 1, 'В'))
fig, ax = plt.subplots(2, 1, figsize=(10, 5.5), sharex=True); ax[0].plot(RL['t']*1e3, RL['link'], color='#7c3aed'); ax[0].set_ylabel(names_l[0]); ax[0].set_title(f"Пульсації ланки з частотою {k_l*P['f1']:g} Гц"); ax[1].plot(RL['t']*1e3, RL['uo'], color='#16a34a'); ax[1].set_ylabel('$u_{вих}$, В'); ax[1].set_xlabel('t, мс'); plt.tight_layout(); plt.show()
table([(names_l[1], P['dlink'], names_l[2]*HL[k_l], names_l[3])]); HO, HO0 = spectra(P, RL)[1], spectra(P, RES)[1]
print(f'Вихідна напруга: {rms(RL["t"], RL["uo"]):.1f} В; третя гармоніка {100*HO[3]/HO[1]:.2f} %; THD {100*thd(HO):.2f} % (з ідеальною ланкою {100*thd(HO0):.2f} %)')
''')
nb.md(r'''
# Вплив індексу модуляції та частоти комутації <a class="anchor" id="influence"></a>

**Дослід 1.** Елементи схеми незмінні, індекс модуляції змінюємо від 0,4 до 1,3. За $m\le1$ вихідна напруга пропорційна $m$; за $m>1$ настає перемодуляція, і основна гармоніка описується виразом

$$U_{1m}=\frac{2U_s}{\pi}\left[m\arcsin\frac1m+\sqrt{1-\frac1{m^2}}\right].$$

**Дослід 2.** Індекс модуляції розрахунковий, а частоту комутації зменшуємо в 2 і 4 рази без зміни фільтра.
''')
nb.code(r'''
def gain_m(m):
    """Відносна амплітуда основної гармоніки до фільтра (з урахуванням перемодуляції)."""
    return m if m <= 1 else 2/np.pi*(m*np.arcsin(1/m) + np.sqrt(1 - 1/m**2))

mv = [0.4, 0.7, 1.0, 1.15, 1.3]; res_m = []
for x in mv:
    r = simulate(P, m=x, step=12); B = harmonics(r['t'], r['uo'], P['f1'], int(2.5*P['fef']/P['f1'])); res_m.append((B[1]/np.sqrt(2), 100*thd(B), 100*np.sqrt(np.sum(B[3:10:2]**2))/B[1]))
res_m = np.array(res_m); fv = [0.25, 0.5, 1.0]; res_f = np.array([100*thd(harmonics((r := simulate(P, fk=P['fk']*q, step=12))['t'], r['uo'], P['f1'], int(2.5*P['fef']/P['f1']))) for q in fv])
k_u = P['U']/P['m']; mm_ = np.linspace(0.3, 1.35, 80); fig, ax = plt.subplots(1, 3, figsize=(16, 4.4))
ax[0].plot(mm_, [k_u*gain_m(x) for x in mm_], color='#2563eb', label='розрахунок'); ax[0].plot(mv, res_m[:, 0], 'o', color='#dc2626', label='ngspice'); ax[0].axvline(1, color='gray', ls=':'); ax[0].set_xlabel('m'); ax[0].set_ylabel('основна гармоніка $U_{вих}$ (діюче), В'); ax[0].legend()
ax[1].plot(mv, res_m[:, 1], 'o-', color='#7c3aed', label='THD'); ax[1].plot(mv, res_m[:, 2], 's--', color='#f59e0b', label='гармоніки 3–9'); ax[1].axvline(1, color='gray', ls=':'); ax[1].set_xlabel('m'); ax[1].set_ylabel('% основної'); ax[1].legend(); ax[1].set_title('спотворення вихідної напруги')
ax[2].plot(np.array(fv)*P['fk']/1e3, res_f, 'o-', color='#16a34a'); ax[2].set_yscale('log'); ax[2].set_xlabel('$f_к$, кГц'); ax[2].set_ylabel('THD вихідної напруги, %'); ax[2].set_title('вплив частоти комутації'); plt.tight_layout(); plt.show()
print('   m    U_вих розрахунок, В   ngspice, В   THD, %'); [print(f'{x:5.2f}{k_u*gain_m(x):16.1f}{a:16.1f}{b:11.2f}') for x, (a, b, _) in zip(mv, res_m)]
print('\nf_к, кГц   THD, %'); [print(f"{q*P['fk']/1e3:7.1f}{x:10.2f}") for q, x in zip(fv, res_f)];
''')
nb.md(r'''
**Завдання для самостійної роботи.**

1. Поясніть, чому за $m>1$ коефіцієнт гармонік зростає, хоча фільтр не змінився.
2. За графіком впливу $f_к$ оцініть, у скільки разів зростає THD у разі зменшення частоти вдвічі, та порівняйте з очікуваним. Для інверторів з LC-фільтром послаблення пропорційне $f^2$, для інвертора струму з C-фільтром — $f$. Чи виконується це поблизу резонансу фільтра?
3. Змініть у функції `design` допустимі пульсації з $0{,}3I_m$ на $0{,}15I_m$ (для `CSI` — $0{,}1U_m$ на $0{,}05U_m$). Як змінилися елементи фільтра та THD?
4. Порівняйте індуктивність дроселя у варіантах `VSI`, `NPC` і `FC` з однаковим виходом. Чому вони різні?
''')
nb.code(r'''
# Довідка: розрахунок усіх схем для вашого виходу
print(f'Вихід {U:g} В, {f1:g} Гц, {I:g} А'); print(f"{'схема':<6}{'ланка':>12}{'m':>8}{'fеф, кГц':>10}{'L, мГн':>9}{'C, мкФ':>9}{'U_VT1, В':>10}{'I_VT1, А':>10}{'накопичувач ланки':>20}")
for q in TYPES:
    z = design(q, U, f1, I); lk = f"{z['Id']:.2f} А" if q == 'CSI' else f"{z['Ud']:.0f} В"; acc = f"{z['Ld']*1e3:.0f} мГн" if q == 'CSI' else f"{'' if q == 'VSI' else '2 × '}{z['Cd']*1e6:.0f} мкФ"
    print(f"{q:<6}{lk:>12}{z['m']:>8.3f}{z['fef']/1e3:>10.0f}{(f'{1e3*z[chr(76)]:.3g}' if 'L' in z else '—'):>9}{z['C']*1e6:>9.3g}{z['Uvt']:>10.0f}{z['Ivt']:>10.2f}{acc:>20}")
''')
nb.md(r'''
# Вимоги до звіту <a class="anchor" id="report"></a>

Звіт повинен містити:

1. Титульний аркуш, мету роботи, номер варіанта й вихідні дані.
2. Схему перетворювача з позначеннями елементів і короткий опис її станів.
3. Покроковий розрахунок: ланка постійного струму, індекс модуляції, фільтр, напруги та струми ключів. Підставте числа у формули, а не лише наведіть результат програми.
4. Обґрунтований вибір реальних транзисторів, діодів та конденсаторів (з посиланням на документацію виробника).
5. Діаграми керівних сигналів, напруг і струмів до та після фільтра.
6. Спектри й коефіцієнти гармонік до і після фільтра.
7. Таблицю «розрахунок — моделювання» з поясненням розбіжностей.
8. Результати дослідів з ланкою, індексом модуляції та частотою комутації.
9. Висновки: чи відповідає перетворювач завданню, які його переваги й недоліки порівняно з іншими схемами.
''')
nb.md(r'''
# Контрольні запитання <a class="anchor" id="questions"></a>

1. Чим відрізняються інвертор напруги та інвертор струму за вхідним накопичувачем, типом ключа та правилом комутації?
2. Для чого паралельно транзисторам інвертора напруги вмикають зворотні діоди? У які моменти вони проводять?
3. Що таке індекс модуляції? Чому для нього залишають запас?
4. Чому за однополярної ШІМ частота пульсацій удвічі вища за частоту комутації?
5. Як вибирають резонансну частоту вихідного фільтра?
6. Чому трирівневе плече з навантаженням до середньої точки потребує вдвічі більшої напруги $U_d$, ніж мостовий інвертор?
7. Для чого потрібні діоди VD5, VD6 у схемі NPC? Яка напруга на закритих ключах?
8. Як підтримується напруга плаваючого конденсатора? Чому частота пульсацій у схемі FC вдвічі вища, ніж у NPC?
9. Чому зовнішні ключі T-type вибирають на повну напругу $U_d$?
10. Чому пульсації ланки постійного струму не залежать від частоти комутації?
11. Що відбувається з третьою, п'ятою та сьомою гармоніками у разі перемодуляції? Чи послаблює їх фільтр?
12. Чому за частоти 400 Гц накопичувачі ланки менші, ніж за 50 Гц?
''')
nb.conclusions()
nb.md(r'''
# Рекомендована література <a class="anchor" id="references"></a>

1. Mohan N., Undeland T. M., Robbins W. P. Power Electronics: Converters, Applications, and Design. — 3rd ed. — Wiley, 2003.
2. Rashid M. H. (ed.) Power Electronics Handbook. — 4th ed. — Butterworth-Heinemann, 2018.
3. Holmes D. G., Lipo T. A. Pulse Width Modulation for Power Converters: Principles and Practice. — Wiley-IEEE Press, 2003.
4. Wu B., Narimani M. High-Power Converters and AC Drives. — 2nd ed. — Wiley-IEEE Press, 2017.
''')
nb.footer()
nb.save()
