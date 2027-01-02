from nbgen import NB

nb = NB('06')
nb.header(['Підвищувальний перетворювач: принцип дії, регулювальна характеристика, пульсації, навантаження елементів',
           'Реальний коефіцієнт підвищення: вплив опорів і максимальний коефіцієнт заповнення',
           'Інвертувальний (buck-boost) перетворювач',
           'Режим переривчастих струмів у схемах з накопиченням енергії',
           'Перетворювачі Ćuk і SEPIC з розділовим конденсатором',
           'Чотириключовий понижувально-підвищувальний перетворювач',
           'Порівняння неізольованих схем і вибір топології'])
nb.toc([(0, 'Підвищувальний перетворювач', 'boost'),
        (1, '⚙️ PySpice: підвищувальний перетворювач 12 → 30 В', 'spice-boost'),
        (0, 'Реальний коефіцієнт підвищення', 'real-gain'),
        (1, '🔬 Вплив опору на характеристику', 'demo-gain'),
        (1, '⚙️ PySpice: максимум реальної характеристики', 'spice-gain'),
        (0, 'Інвертувальний перетворювач', 'buckboost'),
        (0, 'Режим переривчастих струмів', 'dcm'),
        (0, 'Перетворювач Ćuk', 'cuk'),
        (0, 'Перетворювач SEPIC', 'sepic'),
        (1, '🔬 Чотири схеми в ngspice', 'demo-all'),
        (0, 'Чотириключовий понижувально-підвищувальний перетворювач', 'four-switch'),
        (0, 'Порівняння та вибір схеми', 'compare'),
        (0, 'Приклад розрахунку підвищувального перетворювача', 'design'),
        (0, '📌 Підсумок лекції', 'summary'),
        (0, '📚 Рекомендована література', 'references')])
nb.setup(r'''
# ---------- допоміжні функції цієї лекції ----------
BLUE, RED, GREEN, ORANGE, VIOLET = '#2563eb', '#dc2626', '#16a34a', '#f59e0b', '#7c3aed'

def wire(d, *pts):
    """Ламана з'єднувальна лінія через задані точки."""
    for p, q in zip(pts[:-1], pts[1:]):
        d.add(elm.Line().endpoints(p, q))

def dots(d, *pts):
    for p in pts: d.add(elm.Dot().at(p))

def compare(rows):
    """Таблиця «формула / ngspice / похибка»; rows: (назва, формула, ngspice, одиниця)."""
    print(f"{'Величина':<36}{'формула':>10}{'ngspice':>10}   од.   похибка")
    for name, a, b, unit in rows:
        print(f'{name:<36}{a:>10.4g}{b:>10.4g}   {unit:<5}{(b/a - 1)*100:>+6.1f} %')

def stack(panels, title='', height=1.75):
    """Осцилограми одна під одною; panels: (підпис осі, [(t, y, колір, позначення або None), …])."""
    fig, axs = plt.subplots(len(panels), 1, figsize=(9, height*len(panels) + 0.7), sharex=True)
    axs = np.atleast_1d(axs)
    for ax, (ylab, curves) in zip(axs, panels):
        for tt, y, col, lab in curves:
            ax.plot(np.asarray(tt)*1e6, y, color=col, label=lab, lw=1.8)
        ax.set_ylabel(ylab); ax.margins(x=0, y=0.15)
        if any(cv[3] for cv in curves): ax.legend(loc='upper right', fontsize=9, framealpha=0.95, ncol=2)
    axs[-1].set_xlabel('t, мкс'); axs[0].set_title(title)
    return fig, axs

def gain(kind, D, K=np.inf):
    """|U_вих|/U_вх ідеального перетворювача; K = 2Lf/R (для Ćuk і SEPIC L — паралельне з'єднання L1 і L2)."""
    if kind == 'boost': return 1/(1 - D) if K >= D*(1 - D)**2 else (1 + np.sqrt(1 + 4*D**2/K))/2
    return D/(1 - D) if K >= (1 - D)**2 else D/np.sqrt(K)

def conv_sim(kind, Uin=12, D=0.6, f=100e3, L=47e-6, C=100e-6, R=20, rL=1e-3, esr=5e-3, C1=10e-6, N=100, k=250, Uo0=None):
    """Модель у ngspice: kind = 'boost', 'bb' (інвертувальний), 'cuk', 'sepic' (L1 = L2 = L). Старт із теоретичного усталеного режиму."""
    T = 1/f; two = kind in ('cuk', 'sepic'); K = 2*(L/2 if two else L)*f/R
    ccm = K >= (D if kind == 'boost' else 1)*(1 - D)**2
    Uo = Uo0 or Uin*gain(kind, D, K); Io = Uo/R; dI = Uin*D*T/L
    IL = Io*D/(1 - D) if two else Io/(1 - D); i0 = IL - dI/2 if ccm else 0.0; i20 = Io - dI/2 if ccm else 0.0
    dUc = Io*D*T/C if kind != 'cuk' else 0.0                             # на початку періоду конденсатор виходу заряджений найбільше
    c = Circuit(kind); c.include(lib('power')); c.V('in', 'in', c.gnd, Uin); pwm(c, 'g', 'g', D, f)
    sign = -1 if kind in ('bb', 'cuk') else 1
    if kind == 'bb':                                                     # ключ — від входу, дросель — на спільний провід
        c.V('is', 'in', 'sd', 0); c.S(1, 'sd', 'sw', 'g', c.gnd, model='SW_10M')
        c.V('il', 'sw', 'a', 0); c.L(1, 'a', 'b', L, initial_condition=i0); c.R('l', 'b', c.gnd, rL)
        c.V('id', 'out', 'an', 0); c.D(1, 'an', 'sw', model='D_IDEAL')
    else:                                                                # дросель — від входу, ключ — на спільний провід
        c.V('il', 'in', 'a', 0); c.L(1, 'a', 'b', L, initial_condition=i0); c.R('l', 'b', 'sw', rL)
        c.V('is', 'sw', 'sd', 0); c.S(1, 'sd', c.gnd, 'g', c.gnd, model='SW_10M')
    if kind == 'boost': c.V('id', 'sw', 'an', 0); c.D(1, 'an', 'out', model='D_IDEAL')
    if two:                                                              # розділовий конденсатор C1, діод і другий дросель
        U1 = (Uin + Uo if kind == 'cuk' else Uin) + Io*D*T/C1/2
        c.C(1, 'sw', 'xc', C1, initial_condition=U1); c.R('c1', 'xc', 'x', 5e-3)
        c.C('d', 'sw', 'xd', 47e-6, initial_condition=U1 - Io*D*T/C1/2); c.R('d', 'xd', 'x', 3)   # демпфер контуру L1–C1–L2
        c.V('id', 'x', 'an', 0); c.D(1, 'an', c.gnd if kind == 'cuk' else 'out', model='D_IDEAL')
        c.V('il2', 'out' if kind == 'cuk' else c.gnd, 'a2', 0); c.L(2, 'a2', 'b2', L, initial_condition=i20); c.R('l2', 'b2', 'x', rL)
    node = 'x' if two else 'sw'
    c.R('sn', node, 'sn', 100); c.C('sn', 'sn', c.gnd, 100e-12)          # маленьке RC-коло гасить паразитні коливання
    c.R('esr', 'out', 'cx', esr); c.C(2, 'cx', c.gnd, C, initial_condition=sign*(Uo + dUc/2)); c.R('n', 'out', c.gnd, R)
    an = tran_checked(c, N*T, T/k); A, b = np.array, an.branches
    r = dict(t=A(an.time), T=T, ug=A(an['g']), usw=A(an['sw']), uo=A(an['out']), il=A(b['vil']), isw=A(b['vis']), id=A(b['vid']), iin=-A(b['vin']))
    if two: r.update(il2=A(b['vil2']), uc1=A(an['sw']) - A(an['x']))
    return r

def last(r, n=1):
    """Останні n періодів розрахунку з відліком часу від нуля."""
    m = tail(r['t'], r['T'], n); w = {k: (v[m] if k != 'T' else v) for k, v in r.items()}
    w['t'] = w['t'] - w['t'][0]
    return w
''')

# ================================================================= 1
nb.md(r'''
---

# Підвищувальний перетворювач <a class="anchor" id="boost"></a>

''' + nb.goals(['Пояснювати, звідки береться напруга, вища за вхідну, і складати еквівалентні схеми двох інтервалів',
                'Виводити регулювальні характеристики схем boost, buck-boost, Ćuk і SEPIC з балансу вольт-секунд',
                'Розраховувати струми дроселів і ключів, пульсації, напругу розділового конденсатора',
                'Пояснювати, чому реальний підвищувальний перетворювач має максимум вихідної напруги, і знаходити його',
                'Порівнювати схеми за навантаженням ключа і обирати топологію під завдання']) + nb.concepts([
    ('Підвищувальний перетворювач (boost)', 'Перетворювач з $U_{вих} > U_{вх}$, у якому дросель з\'єднаний із джерелом, а ключ — зі спільним проводом'),
    ('Інвертувальний перетворювач (buck-boost)', 'Перетворювач, у якому вся енергія проходить через дросель; полярність виходу протилежна до входу'),
    ('Розділовий конденсатор', 'Конденсатор на шляху енергії між входом і виходом (Ćuk, SEPIC); не пропускає постійного струму'),
    ('Ćuk', 'Інвертувальна схема з двома дроселями та неперервними вхідним і вихідним струмами'),
    ('SEPIC', 'Неінвертувальна схема, що може і знижувати, і підвищувати напругу (Single-Ended Primary-Inductor Converter)'),
    ('Використання ключа', 'Відношення вихідної потужності до добутку максимальної напруги і діючого струму ключа')]))
nb.md(r'''
Понижувальний перетворювач (Лекція 5) не може дати напругу, вищу за вхідну: середнє значення імпульсів не перевищує їхньої амплітуди. Однак ті самі елементи — ключ, діод, дросель — можна з'єднати інакше. Якщо дросель зі струмом розімкнути від спільного проводу, його ЕРС самоіндукції **додається** до напруги джерела. На цьому побудовано підвищувальний перетворювач. Він живить світлодіодні ланцюги від низьковольтної батареї, узгоджує сонячну панель з інвертором, працює в коректорах коефіцієнта потужності (Лекція 11).
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        y, xs, xc, xr = 3.4, 5.4, 9.0, 11.2
        d.add(EMF().endpoints((0, 0), (0, y)).label('$U_{вх}$', loc='top', ofst=0.15)); wire(d, (0, y), (1.8, y))
        d.add(elm.Capacitor().endpoints((1.6, y), (1.6, 0)).label('$C_{вх}$', loc='bottom')); dots(d, (1.6, y), (1.6, 0))
        d.add(elm.Inductor().endpoints((1.8, y), (4.6, y)).label('L1', loc='top', ofst=0.2)); wire(d, (4.6, y), (xs + 0.6, y))
        d.add(elm.Arrow().endpoints((2.6, y - 0.4), (3.8, y - 0.4)).label('$i_L$', loc='bottom'))
        q = d.add(MosfetD().at((xs, 2.8)).anchor('drain')); wire(d, q.drain, (xs, y)); wire(d, q.source, (xs, 0)); dots(d, (xs, y), (xs, 0))
        d.add(elm.Dot(open=True).at(q.gate).label('ШІМ', loc='bottom', fontsize=11)); d.add(elm.Label().at((xs + 1.15, q.gate[1] - 0.15)).label('VT1'))
        d.add(elm.Label().at((xs, y + 0.45)).label('$u_к$'))
        d.add(elm.Diode().endpoints((xs + 0.6, y), (xc - 0.6, y)).label('VD1', loc='top', ofst=0.15)); wire(d, (xc - 0.6, y), (xr, y))
        d.add(elm.Capacitor().endpoints((xc, y), (xc, 0)).label('$C_{вих}$', loc='bottom')); dots(d, (xc, y), (xc, 0))
        d.add(elm.Resistor().endpoints((xr, y), (xr, 0)).label('$R_н$', loc='bottom')); wire(d, (0, 0), (xr, 0)); d.add(elm.Ground().at((xs, 0)))
''')
nb.code(r'''
def boost_state(d, x0, on, title):
    """Еквівалентна схема одного інтервалу: провідні контури — кольором, розімкнена гілка — сірим."""
    y = 3.0; col = RED if on else GREEN; act = dict(color=col); cl = dict(color=BLUE) if on else act; off = dict(color='#9ca3af')
    d.add(EMF(**act).endpoints((x0, 0), (x0, y)).label('$U_{вх}$', loc='top', ofst=0.1))
    d.add(elm.Inductor(**act).endpoints((x0, y), (x0 + 3.0, y)).label('$u_L = U_{вх}$' if on else '$u_L = U_{вх}-U_{вих}$', loc='top', ofst=0.25, fontsize=11))
    d.add(elm.Arrow(**act).endpoints((x0 + 0.9, y - 0.35), (x0 + 2.1, y - 0.35)).label('$i_L$', loc='bottom'))
    xs, xc, xr = x0 + 3.0, x0 + 5.2, x0 + 6.8
    d.add(elm.Line(**act).endpoints((x0, 0), (xs, 0)))
    if on:
        d.add(elm.Line(**act).endpoints((xs, y), (xs, 0))); d.add(elm.Line(**off).endpoints((xs, y), (xs + 0.6, y))); d.add(elm.Line(**off).endpoints((xs + 1.5, y), (xc, y)))
        d.add(elm.Dot(open=True, **off).at((xs + 0.6, y))); d.add(elm.Dot(open=True, **off).at((xs + 1.5, y)))
        d.add(elm.Line(**off).endpoints((xs, 0), (xc, 0)))
    else:
        d.add(elm.Line(**act).endpoints((xs, y), (xc, y))); d.add(elm.Line(**act).endpoints((xs, 0), (xc, 0)))
        d.add(elm.Line(**off).endpoints((xs, y), (xs, 2.0))); d.add(elm.Line(**off).endpoints((xs, 0), (xs, 1.0))); d.add(elm.Line(**off).endpoints((xs + 0.03, 1.05), (xs + 0.45, 1.85)))
        d.add(elm.Dot(open=True, **off).at((xs, 2.0))); d.add(elm.Dot(open=True, **off).at((xs, 1.0)))
    d.add(elm.Label().at((xs + 1.05, y + 0.45)).label('VD1', color='#6b7280' if on else GREEN, fontsize=11))
    d.add(elm.Label().at((xs - 0.55, 1.35)).label('VT1', color=RED if on else '#6b7280', fontsize=11))
    d.add(elm.Line(**cl).endpoints((xc, y), (xr, y))); d.add(elm.Line(**cl).endpoints((xc, 0), (xr, 0)))
    d.add(elm.Capacitor(**cl).endpoints((xc, y), (xc, 0)).label('C', loc='bottom')); d.add(elm.Resistor(**cl).endpoints((xr, y), (xr, 0)).label('$R_н$', loc='bottom'))
    for p, cc in [((xs, y), act), ((xs, 0), act), ((xc, y), cl), ((xc, 0), cl)]: d.add(elm.Dot(**cc).at(p))
    d.add(elm.Label().at((x0 + 3.4, -0.9)).label(title, fontsize=12))

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        boost_state(d, 0, True, 'Інтервал 1: ключ замкнений, $0 < t < DT_к$')
        boost_state(d, 9.4, False, 'Інтервал 2: проводить діод, $DT_к < t < T_к$')
''')
nb.md(r'''
**Інтервал 1** ($0<t<DT_к$). Ключ з'єднує правий вивід дроселя зі спільним проводом. Уся вхідна напруга прикладена до дроселя: $u_L = U_{вх}$, струм наростає, енергія накопичується. Діод закритий вихідною напругою, навантаження живить **лише конденсатор**.

**Інтервал 2** ($DT_к<t<T_к$). Ключ розімкнений, струм дроселя відкриває діод і тече в навантаження й конденсатор: $u_L = U_{вх}-U_{вих}$. Струм має спадати, інакше усталеного режиму не буде, отже $U_{вих}>U_{вх}$.

### Регулювальна характеристика

Баланс вольт-секунд дроселя:

$$U_{вх}D + (U_{вх}-U_{вих})(1-D) = 0 \quad\Rightarrow\quad U_{вх} = U_{вих}(1-D),$$

$$\boxed{\,M = \frac{U_{вих}}{U_{вх}} = \frac{1}{1-D}\,}$$

При $D=0$ ключ не працює, і $U_{вих}=U_{вх}$ — струм просто тече крізь дросель і діод. Зі зростанням $D$ напруга необмежено зростає; наскільки це реально, з'ясуємо в наступному розділі.

### Струм дроселя

Баланс заряду конденсатора: протягом $DT_к$ він віддає $I_н$, протягом $(1-D)T_к$ отримує $I_L-I_н$. Звідси $-I_нD+(I_L-I_н)(1-D)=0$ і

$$\boxed{\,I_L = I_{вх} = \frac{I_н}{1-D}\,}$$

Середній струм дроселя **більший** за струм навантаження і дорівнює вхідному. Розмах пульсацій з першого інтервалу:

$$\Delta I_L = \frac{U_{вх}D}{Lf_к} = \frac{U_{вих}D(1-D)}{Lf_к}.$$

При сталій $U_{вих}$ він найбільший при $D=0{,}5$, тобто коли $U_{вх}=U_{вих}/2$.

### Пульсації вихідної напруги

Струм діода переривчастий, тому конденсатор навантажений значно сильніше, ніж у понижувальній схемі. Протягом $DT_к$ його розряджає повний струм навантаження:

$$\Delta U_C = \frac{I_нD}{f_кC}, \qquad \Delta U_{ESR} = r_C I_{L.max}, \qquad I_{C.д}\approx I_н\sqrt{\frac{D}{1-D}} .$$

У момент вмикання діода струм конденсатора стрибає на $I_{L.max}$, у момент вимикання — на $I_{L.min}$. Коли переважає ємнісна складова, точний розмах дорівнює $\Delta U_C+r_CI_{L.min}$; для вибору конденсатора беруть оцінку зверху $\Delta U_C+r_CI_{L.max}$.

Пульсації вже **не** залежать від індуктивності: збільшення $L$ їх не зменшить, допоможе лише більша ємність, менший ESR або вища частота. Зате **вхідний** струм неперервний — це перевага для джерела та електромагнітної сумісності.

### Навантаження ключа і діода

$$U_{VT.max}=U_{VD.max}=U_{вих}, \qquad I_{VT.max}=\frac{I_н}{1-D}+\frac{\Delta I_L}{2}, \qquad I_{VT.д}=\sqrt{D\left(I_L^2+\frac{\Delta I_L^2}{12}\right)}, \qquad I_{VD}=I_н .$$
''')
nb.md(r'''
### ⚙️ PySpice: підвищувальний перетворювач 12 → 30 В <a class="anchor" id="spice-boost"></a>

Базовий приклад лекції: $U_{вх}=12$ В, $D=0{,}6$, $L=47$ мкГн, $C=100$ мкФ (ESR 5 мОм), $f_к=100$ кГц, $R_н=20$ Ом. За формулами $U_{вих}=12/0{,}4=30$ В, $I_н=1{,}5$ А, $I_L=3{,}75$ А.
''')
nb.code(r'''
Ub, Db, fb, Lb, Cb, Rb = 12.0, 0.6, 100e3, 47e-6, 100e-6, 20.0
Uob = Ub/(1 - Db); Iob = Uob/Rb; ILb = Iob/(1 - Db); dIb = Ub*Db/(Lb*fb)
rb = conv_sim('boost', N=200); w = last(rb, 2); p = last(rb, 1); t_ = p['t']
fig, ax = stack([('$u_к$, В', [(w['t'], w['usw'], BLUE, None)]), ('$u_L$, В', [(w['t'], Ub - w['usw'], VIOLET, None)]),
                 ('i, А', [(w['t'], w['il'], RED, '$i_L = i_{вх}$'), (w['t'], w['id'], GREEN, '$i_{VD1}$')]), ('$u_{вих}$, В', [(w['t'], w['uo'], BLUE, None)])],
                'Підвищувальний перетворювач (ngspice)', 1.6)
ax[2].set_ylim(-0.4, 7.5); ax[3].ticklabel_format(useOffset=False); plt.tight_layout(); plt.show()
compare([('U_вих', Uob, avg(t_, p['uo']), 'В'), ('середній струм дроселя', ILb, avg(t_, p['il']), 'А'), ('розмах ΔI_L', dIb, np.ptp(p['il']), 'А'),
         ('діюче значення струму ключа', np.sqrt(Db*(ILb**2 + dIb**2/12)), rms(t_, p['isw']), 'А'), ('діюче значення струму C_вих', Iob*np.sqrt(Db/(1 - Db)), rms(t_, p['id'] - p['uo']/Rb), 'А'),
         ('розмах ΔU_вих (ємн. + ESR)', (Iob*Db/(fb*Cb) + 5e-3*(ILb - dIb/2))*1e3, np.ptp(p['uo'])*1e3, 'мВ'), ('максимальна напруга ключа', Uob, p['usw'].max(), 'В')])
''')
nb.md(nb.box('mistake', 'пряме з\'єднання входу з виходом', r'''
Навіть коли ключ не працює, вихід з'єднаний із входом через дросель і діод. Це має два наслідки. По-перше, у момент під'єднання живлення порожній вихідний конденсатор заряджається великим неконтрольованим струмом. По-друге, закривши ключ, **неможливо** захистити навантаження від короткого замикання: струм обмежують лише опори дроселя й діода. Для повного вимкнення потрібен додатковий послідовний ключ.
'''))

# ================================================================= 2
nb.md(r'''
---

# Реальний коефіцієнт підвищення <a class="anchor" id="real-gain"></a>

Ідеальна формула обіцяє $U_{вих}\to\infty$ при $D\to1$. Але при $D=1$ ключ закоротив би дросель назавжди, діод не проводив би ніколи, і вихідна напруга дорівнювала б **нулю**. Отже, реальна крива мусить мати максимум. Щоб його знайти, врахуємо опір обмотки дроселя $r_L$.

Струм дроселя вважаємо майже сталим, $I_L = I_н/(1-D) = U_{вих}/[R_н(1-D)]$. На обох інтервалах напруга на **індуктивності** менша на $I_Lr_L$, тому баланс вольт-секунд набуває вигляду

$$U_{вх} - I_Lr_L - U_{вих}(1-D) = 0 .$$

Підставимо $I_L$ і позначимо $D' = 1-D$:

$$\boxed{\,M = \frac{1}{D'}\cdot\frac{1}{1+\dfrac{r_L}{D'^2R_н}} = \frac{D'}{D'^2+r_L/R_н}\,}, \qquad \eta = \frac{1}{1+\dfrac{r_L}{D'^2R_н}} .$$

Прирівняємо похідну за $D'$ до нуля: $(D'^2+r_L/R_н)-2D'^2=0$, звідки

$$D'_{опт} = \sqrt{\frac{r_L}{R_н}}, \qquad M_{max} = \frac12\sqrt{\frac{R_н}{r_L}}, \qquad \eta(M_{max}) = 50\,\% .$$

Права, спадна, гілка характеристики небезпечна для регулятора: побачивши, що напруга замала, він збільшує $D$, а напруга через це зменшується ще більше. Тому контролери **обмежують** $D_{max}$, а практично схему використовують до $M \approx 4\ldots5$. Опір відкритого ключа враховують так само, замінивши $r_L$ на $r_L+Dr_{вв}$, а спад на діоді — віднявши $D'U_{пр}$ від $U_{вх}$:

$$U_{вих} = \frac{U_{вх}-D'U_{пр}}{D'}\cdot\frac{1}{1+\dfrac{r_L+Dr_{вв}}{D'^2R_н}} .$$
''')
nb.md(r'''
### 🔬 Вплив опору на характеристику <a class="anchor" id="demo-gain"></a>
''')
nb.code(r'''
def real_gain_demo(ratio=0.01):
    D = np.linspace(0, 0.999, 600); Dp = 1 - D; M = Dp/(Dp**2 + ratio); eta = 1/(1 + ratio/Dp**2)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.3))
    ax[0].plot(D, np.minimum(1/Dp, 50), 'k--', lw=1.4, label='ідеальний'); ax[0].plot(D, M, color=RED, label=f'$r_L/R_н$ = {ratio:g}')
    D0 = 1 - np.sqrt(ratio); ax[0].plot(D0, 0.5/np.sqrt(ratio), 'o', color=BLUE); ax[0].axvspan(D0, 1, color=RED, alpha=0.08)
    ax[0].set_ylim(0, 12); ax[0].set_xlabel('D'); ax[0].set_ylabel('M'); ax[0].legend(loc='upper left'); ax[0].set_title(f'$M_{{max}}$ = {0.5/np.sqrt(ratio):.1f} при D = {D0:.2f}')
    ax[1].plot(M[D <= D0], 100*eta[D <= D0], color=GREEN, label='робоча гілка'); ax[1].plot(M[D > D0], 100*eta[D > D0], color=RED, ls='--', label='нестійка гілка')
    ax[1].set_xlabel('M'); ax[1].set_ylabel('ККД, %'); ax[1].set_ylim(0, 105); ax[1].legend(loc='lower left'); ax[1].set_title('ККД залежно від підвищення')
    plt.tight_layout(); plt.show()
interact(real_gain_demo, ratio=widgets.SelectionSlider(options=[0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1], value=0.01, description='r_L/R_н'));
''')
nb.md(r'''
### ⚙️ PySpice: максимум реальної характеристики <a class="anchor" id="spice-gain"></a>

Дросель базового перетворювача має тепер опір $r_L=0{,}2$ Ом ($r_L/R_н=0{,}01$), опір ключа 10 мОм. Очікуємо $M_{max}\approx5$ (60 В замість нескінченності) при $D\approx0{,}9$.
''')
nb.code(r'''
def gain_sweep(rl=0.2, ron=0.01):
    th = lambda D: Ub/(1 - D)/(1 + (rl + D*ron)/((1 - D)**2*Rb)); Ds = [0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95]; Us = []
    for D in Ds:
        w = last(conv_sim('boost', D=D, rL=rl, Uo0=th(D), N=120, k=200), 4); Us.append(avg(w['t'], w['uo']))
    x = np.linspace(0, 0.995, 300); fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.plot(x, np.minimum(Ub/(1 - x), 200), 'k--', lw=1.4, label='ідеальний'); ax.plot(x, th(x), color=BLUE, label='формула з опорами'); ax.plot(Ds, Us, 'o', color=RED, label='ngspice')
    ax.set_ylim(0, 100); ax.set_xlabel('D'); ax.set_ylabel('$U_{вих}$, В'); ax.set_title('$U_{вх}$ = 12 В, $R_н$ = 20 Ом, $r_L$ = 0,2 Ом, $r_{вв}$ = 10 мОм'); ax.legend(loc='upper left'); plt.tight_layout(); plt.show()
    compare([(f'U_вих при D = {D}', th(D), U, 'В') for D, U in zip(Ds, Us)])
gain_sweep()
''')
nb.questions('підвищувальний перетворювач', [
    ('Чому в усталеному режимі вихідна напруга цієї схеми не може бути меншою за вхідну?', 'Якби $U_{вих}<U_{вх}$, напруга на дроселі була б додатною на обох інтервалах, і струм необмежено зростав би, заряджаючи вихідний конденсатор, доки $U_{вих}$ не перевищить $U_{вх}$.'),
    ('Перетворювач 12 → 48 В віддає 2 А. Який середній струм дроселя?', '$D=0{,}75$, $I_L=I_н/(1-D)=8$ А. Стільки ж споживається від джерела: $12\\cdot8=96$ Вт $=48\\cdot2$ Вт.'),
    ('Чи зменшить пульсації вихідної напруги вдвічі більший дросель?', 'Майже ні: ємнісна складова $I_нD/(f_кC)$ не містить $L$. Зменшиться лише незначна частина, пов\'язана з піковим струмом на ESR.'),
    ('Чому контролер підвищувального перетворювача обмежує максимальний $D$?', 'Реальна характеристика має максимум при $D=1-\\sqrt{r_L/R_н}$. За ним зростання $D$ зменшує напругу, знак зворотного зв\'язку змінюється, а струм ключа зростає аж до короткого замикання джерела.')])

# ================================================================= 3
nb.md(r'''
---

# Інвертувальний перетворювач <a class="anchor" id="buckboost"></a>

Іноді вхідна напруга може бути і вищою, і нижчою за потрібну (розряджений і повний акумулятор), або потрібна напруга іншої полярності. Для цього дросель ставлять **посередині**: спершу ключ під'єднує його до джерела, потім діод — до навантаження. Вся передана енергія проходить через магнітне поле дроселя; вхід і вихід ніколи не з'єднані безпосередньо.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        y, xs, xc, xr = 3.4, 5.6, 9.0, 11.2
        d.add(EMF().endpoints((0, 0), (0, y)).label('$U_{вх}$', loc='top', ofst=0.15))
        d.add(elm.Capacitor().endpoints((1.6, y), (1.6, 0)).label('$C_{вх}$', loc='bottom')); dots(d, (1.6, y), (1.6, 0))
        q = d.add(MosfetD().theta(90).at((2.6, y)).anchor('drain')); wire(d, (0, y), q.drain); wire(d, q.source, (6.1, y))
        wire(d, q.gate, (q.gate[0], q.gate[1] - 0.3)); d.add(elm.Dot(open=True).at((q.gate[0], q.gate[1] - 0.3)).label('ШІМ', loc='bottom')); d.add(elm.Label().at((q.gate[0], y + 1.1)).label('VT1'))
        d.add(elm.Inductor().endpoints((xs, y), (xs, 0)).label('L1', loc='bottom', ofst=0.2)); dots(d, (xs, y), (xs, 0))
        d.add(elm.Arrow().endpoints((xs - 0.4, 2.3), (xs - 0.4, 1.1)).label('$i_L$', loc='top'))
        d.add(elm.Diode().endpoints((xc - 0.6, y), (6.1, y)).label('VD1', loc='bottom', ofst=0.15)); wire(d, (xc - 0.6, y), (xr, y))
        d.add(elm.Capacitor().endpoints((xc, y), (xc, 0)).label('$C_{вих}$', loc='bottom')); dots(d, (xc, y), (xc, 0))
        d.add(elm.Resistor().endpoints((xr, y), (xr, 0)).label('$R_н$', loc='bottom')); wire(d, (0, 0), (xr, 0)); d.add(elm.Ground().at((xs, 0)))
        d.add(elm.Label().at((xc + 0.45, y - 0.55)).label('−', fontsize=15)); d.add(elm.Label().at((xc + 0.45, 0.3)).label('+', fontsize=15))
''')
nb.md(r'''
**Інтервал 1.** Ключ замкнений: $u_L=U_{вх}$, струм дроселя наростає. Діод закритий напругою $U_{вх}+|U_{вих}|$; навантаження живить конденсатор.

**Інтервал 2.** Ключ розімкнений. Струм дроселя зберігає напрямок (на схемі — донизу), тому тече зі спільного проводу в навантаження і повертається крізь діод до верхнього виводу дроселя. Верхній вивід навантаження отримує **від'ємний** потенціал. Для модуля вихідної напруги $u_L=-|U_{вих}|$.
''')
nb.code(r'''
def bb_state(d, x0, on, title):
    y = 3.0; col = RED if on else GREEN; act = dict(color=col); cl = dict(color=BLUE) if on else act; off = dict(color='#9ca3af'); a = act if on else off
    xs, xc, xr = x0 + 2.4, x0 + 4.9, x0 + 6.6
    d.add(EMF(**a).endpoints((x0, 0), (x0, y)).label('$U_{вх}$', loc='top', ofst=0.1)); d.add(elm.Line(**a).endpoints((x0, 0), (xs, 0)))
    if on: d.add(elm.Line(**act).endpoints((x0, y), (xs, y)))
    else:
        d.add(elm.Line(**off).endpoints((x0, y), (x0 + 0.8, y))); d.add(elm.Line(**off).endpoints((x0 + 1.6, y), (xs, y))); d.add(elm.Line(**off).endpoints((x0 + 0.85, y + 0.05), (x0 + 1.5, y + 0.5)))
        d.add(elm.Dot(open=True, **off).at((x0 + 0.8, y))); d.add(elm.Dot(open=True, **off).at((x0 + 1.6, y)))
    d.add(elm.Inductor(**act).endpoints((xs, y), (xs, 0))); d.add(elm.Arrow(**act).endpoints((xs - 0.35, 2.0), (xs - 0.35, 1.0)).label('$i_L$', loc='top'))
    d.add(elm.Label().at((xs + (1.0 if on else 1.05), 1.35)).label('$u_L = U_{вх}$' if on else '$u_L = -|U_{вих}|$', color=col, fontsize=11))
    if on:
        for p1, p2 in [((xs, y), (xs + 0.7, y)), ((xs + 1.6, y), (xc, y)), ((xs, 0), (xc, 0))]: d.add(elm.Line(**off).endpoints(p1, p2))
        d.add(elm.Dot(open=True, **off).at((xs + 0.7, y))); d.add(elm.Dot(open=True, **off).at((xs + 1.6, y)))
    else: d.add(elm.Line(**act).endpoints((xs, y), (xc, y))); d.add(elm.Line(**act).endpoints((xs, 0), (xc, 0)))
    d.add(elm.Line(**cl).endpoints((xc, y), (xr, y))); d.add(elm.Line(**cl).endpoints((xc, 0), (xr, 0)))
    d.add(elm.Capacitor(**cl).endpoints((xc, y), (xc, 0)).label('C', loc='bottom')); d.add(elm.Resistor(**cl).endpoints((xr, y), (xr, 0)).label('$R_н$', loc='bottom'))
    d.add(elm.Label().at((xr - 0.4, y - 0.6)).label('−', fontsize=14)); d.add(elm.Label().at((xr - 0.4, 0.3)).label('+', fontsize=14))
    for p, cc in [((xs, y), act), ((xs, 0), act), ((xc, y), cl), ((xc, 0), cl)]: d.add(elm.Dot(**cc).at(p))
    d.add(elm.Label().at((x0 + 3.3, -0.9)).label(title, fontsize=12))

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        bb_state(d, 0, True, 'Інтервал 1: ключ замкнений, $0 < t < DT_к$')
        bb_state(d, 9.2, False, 'Інтервал 2: проводить діод, $DT_к < t < T_к$')
''')
nb.md(r'''
Баланс вольт-секунд $U_{вх}D-|U_{вих}|(1-D)=0$ дає

$$\boxed{\,\frac{|U_{вих}|}{U_{вх}}=\frac{D}{1-D}\,}$$

При $D<0{,}5$ схема знижує напругу, при $D>0{,}5$ — підвищує. Зверніть увагу: $\frac{D}{1-D}=D\cdot\frac{1}{1-D}$ — добуток характеристик понижувальної та підвищувальної схем. Справді, інвертувальний перетворювач можна отримати, з'єднавши їх послідовно і вилучивши зайві елементи.

Струм навантаження надходить лише через діод, протягом $(1-D)T_к$, тому

$$I_L=\frac{I_н}{1-D}, \qquad \Delta I_L=\frac{U_{вх}D}{Lf_к}, \qquad \Delta U_C=\frac{I_нD}{f_кC}, \qquad U_{VT.max}=U_{VD.max}=U_{вх}+|U_{вих}| .$$

Дросель несе суму вхідного й вихідного струмів ($I_L=I_{вх}+I_н$), а ключ витримує суму напруг. **І вхідний, і вихідний струми переривчасті**, отже потрібні добрі конденсатори з обох боків. Така ціна універсальності.
''')
nb.md(r'''
### ⚙️ PySpice: інвертувальний перетворювач

Ті самі елементи й те саме $D=0{,}6$, що й у підвищувальному прикладі, але $R_н=12$ Ом. Очікуємо $U_{вих}=-18$ В, $I_н=1{,}5$ А, а струм дроселя — такі самі 3,75 А.
''')
nb.code(r'''
rbb = conv_sim('bb', R=12, N=200); w = last(rbb, 2); p = last(rbb, 1); t_ = p['t']; Uobb = 18.0; Iobb = 1.5
fig, ax = stack([('$u_L$, В', [(w['t'], w['usw'], VIOLET, None)]), ('i, А', [(w['t'], w['il'], RED, '$i_L$'), (w['t'], w['isw'], BLUE, '$i_{VT1}$'), (w['t'], w['id'], GREEN, '$i_{VD1}$')]),
                 ('$u_{вих}$, В', [(w['t'], w['uo'], BLUE, None)])], 'Інвертувальний перетворювач (ngspice)', 1.8)
ax[1].set_ylim(-0.4, 8.5); ax[2].ticklabel_format(useOffset=False); plt.tight_layout(); plt.show()
compare([('U_вих', -Uobb, avg(t_, p['uo']), 'В'), ('середній струм дроселя', Iobb/0.4, avg(t_, p['il']), 'А'), ('розмах ΔI_L', dIb, np.ptp(p['il']), 'А'),
         ('середній вхідний струм', Iobb*0.6/0.4, avg(t_, p['isw']), 'А'), ('розмах ΔU_вих (ємн. + ESR)', (Iobb*0.6/(fb*Cb) + 5e-3*(3.75 - dIb/2))*1e3, np.ptp(p['uo'])*1e3, 'мВ'),
         ('максимальна напруга ключа', 30.0, (Ub - p['usw']).max(), 'В')])
''')

# ================================================================= 4
nb.md(r'''
---

# Режим переривчастих струмів <a class="anchor" id="dcm"></a>

Як і в Лекції 5, при малому навантаженні струм дроселя встигає спасти до нуля, і з'являється третій інтервал з $i_L=0$. Параметр $K=2Lf_к/R_н$ той самий, а критичні значення інші. Їх знаходять з умови $I_L=\Delta I_L/2$:

- **підвищувальний**: $\dfrac{U_{вих}}{R_н(1-D)}=\dfrac{U_{вих}D(1-D)}{2Lf_к}\Rightarrow K_{гр}=D(1-D)^2$; найбільше значення $4/27\approx0{,}148$ при $D=1/3$;
- **інвертувальний**: $\dfrac{|U_{вих}|}{R_н(1-D)}=\dfrac{|U_{вих}|(1-D)}{2Lf_к}\Rightarrow K_{гр}=(1-D)^2$.

### Виведення для підвищувального перетворювача

Баланс вольт-секунд: $U_{вх}D=(U_{вих}-U_{вх})D_2$, тобто $D_2=\dfrac{D}{M-1}$. Навантаження отримує струм через діод — трикутник з висотою $I_{max}=U_{вх}D/(Lf_к)$ і тривалістю $D_2T_к$:

$$\frac{I_{max}D_2}{2}=\frac{U_{вих}}{R_н} \quad\Rightarrow\quad \frac{D}{2Lf_к}\cdot\frac{D}{M-1}=\frac{M}{R_н} \quad\Rightarrow\quad M^2-M-\frac{D^2}{K}=0,$$

$$\boxed{\,M=\frac{1+\sqrt{1+4D^2/K}}{2}\,}\qquad K<D(1-D)^2 .$$

### Виведення для інвертувального перетворювача

$D_2=D/M$, і та сама умова $\frac{I_{max}D_2}{2}=\frac{|U_{вих}|}{R_н}$ дає $\dfrac{D^2}{2Lf_кM}=\dfrac{M}{R_н}$, звідки

$$\boxed{\,M=\frac{D}{\sqrt K}\,}\qquad K<(1-D)^2 .$$

Цей результат має наочний енергетичний зміст: за кожен період дросель бере від джерела порцію енергії $\frac12LI_{max}^2$ і **всю** її віддає навантаженню, тому $P=\frac{U_{вх}^2D^2}{2Lf_к}$ не залежить від $R_н$. За зменшення навантаження та сама потужність виділяється на більшому опорі, і напруга зростає: $U_{вих}=\sqrt{PR_н}$. Без навантаження вона зростала б **необмежено**.
''')
nb.code(r'''
def dcm_check(Dk=0.4):
    Rs = [20, 60, 120, 240, 480]; R = np.logspace(1, 2.9, 200); rows = []; fig, ax = plt.subplots(1, 2, figsize=(13, 4.3))
    for kind, name, col in [('boost', 'підвищувальний', BLUE), ('bb', 'інвертувальний', RED)]:
        U = []
        for x in Rs:
            w = last(conv_sim(kind, D=Dk, R=x, C=20e-6, N=100, k=200), 3); U.append(abs(avg(w['t'], w['uo'])))
            if x in (20, 120, 480): rows.append((f'{name}, R_н = {x} Ом', Ub*gain(kind, Dk, 2*Lb*fb/x), U[-1], 'В'))
            if kind == 'boost' and x in (20, 60, 240): ax[1].plot(w['t'][w['t'] < 2e-5]*1e6, w['il'][w['t'] < 2e-5], color={20: BLUE, 60: ORANGE, 240: RED}[x], label=f'{x} Ом')
        ax[0].semilogx(R, [Ub*gain(kind, Dk, 2*Lb*fb/x) for x in R], color=col, label=name + ', формула'); ax[0].plot(Rs, U, 'o', color=col, label='ngspice')
    ax[0].set_xlabel('$R_н$, Ом'); ax[0].set_ylabel('$|U_{вих}|$, В'); ax[0].set_title('D = 0,4 = const'); ax[0].legend(loc='upper left', fontsize=9)
    ax[1].set_xlabel('t, мкс'); ax[1].set_ylabel('$i_L$, А'); ax[1].set_title('Струм дроселя підвищувального перетворювача'); ax[1].set_ylim(-0.1, 3); ax[1].margins(x=0); ax[1].legend(title='$R_н$', loc='upper right', ncol=3, fontsize=9)
    plt.tight_layout(); plt.show(); compare(rows)
    print(f'Межа режимів при D = {Dk}: підвищувальний R_гр = {2*Lb*fb/(Dk*(1 - Dk)**2):.0f} Ом, інвертувальний R_гр = {2*Lb*fb/(1 - Dk)**2:.0f} Ом')
dcm_check()
''')
nb.md(nb.box('mistake', 'ввімкнення без навантаження', r'''
Понижувальний перетворювач без навантаження дасть щонайбільше $U_{вх}$. Підвищувальна, інвертувальна схеми, Ćuk і SEPIC без навантаження й без зворотного зв'язку заряджатимуть вихідний конденсатор кожного періоду, доки не проб'ється транзистор, діод або сам конденсатор. Обрив зворотного зв'язку дає той самий результат, тому захист від перенапруги на виході тут обов'язковий.
'''))

# ================================================================= 5
nb.md(r'''
---

# Перетворювач Ćuk <a class="anchor" id="cuk"></a>

Інвертувальний перетворювач має переривчасті струми і на вході, і на виході. Слободан Чук (Slobodan Ćuk) запропонував схему, в якій енергію переносить не дросель, а **конденсатор** $C_1$, а обидва зовнішні струми згладжено дроселями.
''')
nb.code(r'''
def two_inductor(d, x0, kind):
    """Силова частина Ćuk або SEPIC."""
    y, xs, xk, xc, xr = 3.4, x0 + 4.6, x0 + 7.6, x0 + 11.2, x0 + 13.2
    d.add(EMF().endpoints((x0, 0), (x0, y)).label('$U_{вх}$', loc='top', ofst=0.15))
    wire(d, (x0, y), (x0 + 0.6, y)); d.add(elm.Inductor().endpoints((x0 + 0.6, y), (x0 + 3.2, y)).label('L1', loc='top', ofst=0.2)); wire(d, (x0 + 3.2, y), (xs + 0.4, y))
    d.add(elm.Arrow().endpoints((x0 + 1.3, y - 0.4), (x0 + 2.5, y - 0.4)).label('$i_{L1}$', loc='bottom'))
    q = d.add(MosfetD().at((xs, 2.8)).anchor('drain')); wire(d, q.drain, (xs, y)); wire(d, q.source, (xs, 0)); dots(d, (xs, y), (xs, 0))
    d.add(elm.Dot(open=True).at(q.gate).label('ШІМ', loc='bottom', fontsize=11)); d.add(elm.Label().at((xs + 1.15, q.gate[1] - 0.15)).label('VT1'))
    d.add(elm.Capacitor().endpoints((xs + 0.4, y), (xk - 0.4, y)).label('C1', loc='top', ofst=0.15)); wire(d, (xk - 0.4, y), (xk + 0.4, y)); dots(d, (xk, y), (xk, 0))
    d.add(elm.Label().at((xs + 1.0, y + 0.3)).label('+')); d.add(elm.Label().at((xk - 1.0, y + 0.3)).label('−'))
    if kind == 'cuk':
        d.add(elm.Diode().endpoints((xk, y), (xk, 0)).label('VD1', loc='bottom', ofst=0.15))
        d.add(elm.Inductor().endpoints((xk + 0.4, y), (xc - 0.4, y)).label('L2', loc='top', ofst=0.2)); d.add(elm.Arrow().endpoints((xk + 2.4, y - 0.4), (xk + 1.2, y - 0.4)).label('$i_{L2}$', loc='bottom'))
    else:
        d.add(elm.Inductor().endpoints((xk, y), (xk, 0)).label('L2', loc='bottom', ofst=0.2)); d.add(elm.Arrow().endpoints((xk - 0.4, 1.1), (xk - 0.4, 2.3)).label('$i_{L2}$', loc='top'))
        d.add(elm.Diode().endpoints((xk + 0.4, y), (xc - 0.4, y)).label('VD1', loc='top', ofst=0.15))
    wire(d, (xc - 0.4, y), (xr, y)); d.add(elm.Capacitor().endpoints((xc, y), (xc, 0)).label('$C_{вих}$', loc='bottom')); dots(d, (xc, y), (xc, 0))
    d.add(elm.Resistor().endpoints((xr, y), (xr, 0)).label('$R_н$', loc='bottom')); wire(d, (x0, 0), (xr, 0)); d.add(elm.Ground().at((xs, 0)))
    up, dn = ('−', '+') if kind == 'cuk' else ('+', '−')
    d.add(elm.Label().at((xr - 0.45, y - 0.6)).label(up, fontsize=14)); d.add(elm.Label().at((xr - 0.45, 0.3)).label(dn, fontsize=14))

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d: two_inductor(d, 0, 'cuk')
''')
nb.md(r'''
**Інтервал 1** (ключ замкнений). Дросель L1 отримує $U_{вх}$ і накопичує енергію. Лівий вивід зарядженого $C_1$ з'єднано зі спільним проводом, тому його правий вивід має потенціал $-U_{C1}$: діод закритий, а конденсатор **розряджається** через L2 у навантаження.

**Інтервал 2** (ключ розімкнений). Струм L1 тече крізь $C_1$ і діод, **заряджаючи** конденсатор. Струм L2 замикається крізь той самий діод.

### Напруга розділового конденсатора

Баланс вольт-секунд для L1: $U_{вх}D+(U_{вх}-U_{C1})(1-D)=0$; для L2: $(U_{C1}-|U_{вих}|)D-|U_{вих}|(1-D)=0$. Звідси

$$U_{C1}=\frac{U_{вх}}{1-D}, \qquad |U_{вих}|=D\,U_{C1} \quad\Rightarrow\quad \boxed{\,\frac{|U_{вих}|}{U_{вх}}=\frac{D}{1-D}\,}, \qquad \boxed{\,U_{C1}=U_{вх}+|U_{вих}|\,}$$

Перша частина схеми — підвищувальна, друга — понижувальна. Середні струми дроселів — це просто вхідний і вихідний струми:

$$I_{L1}=I_{вх}=\frac{D}{1-D}I_н, \qquad I_{L2}=I_н .$$

Їхня рівність з балансом заряду $C_1$ легко перевірити: за $DT_к$ він віддає $I_{L2}D$, за $(1-D)T_к$ отримує $I_{L1}(1-D)$ — те саме.

Ключ і діод у відкритому стані проводять **суму** струмів $i_{L1}+i_{L2}$, тобто в середньому $I_н/(1-D)$, і витримують $U_{вх}+|U_{вих}|$ — точнісінько як в інвертувальній схемі. Пульсації напруги та діючий струм розділового конденсатора:

$$\Delta U_{C1}=\frac{I_нD}{f_кC_1}, \qquad I_{C1.д}\approx I_н\sqrt{\frac{D}{1-D}} .$$

Весь потік енергії йде крізь $C_1$, тому потрібен конденсатор з малим ESR і великим допустимим струмом (плівковий або керамічний). Дроселі разом із $C_1$ утворюють слабо згасаючий резонансний контур частотою $1/(2\pi\sqrt{(L_1+L_2)C_1})$, тому паралельно до $C_1$ часто вмикають демпфер $R_д$–$C_д$; є він і в нашій моделі (3 Ом, 47 мкФ). Натомість вихідний конденсатор працює, як у понижувальному перетворювачі: $\Delta U=\Delta I_{L2}/(8f_кC)$.

---

# Перетворювач SEPIC <a class="anchor" id="sepic"></a>

Якщо в схемі Ćuk поміняти місцями L2 і діод, вихідна напруга стає **додатною**. Отримуємо SEPIC — популярну схему для живлення від акумулятора, напруга якого проходить рівень вихідної: 12 В від батареї 9–16 В, 3,3 В від літієвого елемента 2,7–4,2 В.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d: two_inductor(d, 0, 'sepic')
''')
nb.code(r'''
def sepic_state(d, x0, on, title):
    """Еквівалентна схема SEPIC: струм L1 — червоний, струм L2 — зелений, коло навантаження — синє."""
    y = 3.0; xs, xk, xc, xr = x0 + 2.6, x0 + 5.0, x0 + 7.2, x0 + 8.8; g = '#9ca3af'; ln = lambda p, q, c: d.add(elm.Line(color=c).endpoints(p, q))
    d.add(EMF(color=RED).endpoints((x0, 0), (x0, y)).label('$U_{вх}$', loc='top', ofst=0.1)); d.add(elm.Inductor(color=RED).endpoints((x0, y), (xs, y)).label('L1', loc='top', ofst=0.2)); ln((x0, 0), (xs, 0), RED)
    d.add(elm.Arrow(color=RED).endpoints((x0 + 0.8, y - 0.35), (x0 + 1.9, y - 0.35)).label('$i_{L1}$', loc='bottom'))
    cc = GREEN if on else RED
    d.add(elm.Capacitor(color=cc).endpoints((xs, y), (xk, y)).label('C1', loc='top', ofst=0.15)); d.add(elm.Inductor(color=GREEN).endpoints((xk, y), (xk, 0)))
    d.add(elm.Arrow(color=GREEN).endpoints((xk - 0.35, 1.0), (xk - 0.35, 2.0)).label('$i_{L2}$', loc='top'))
    if on:
        ln((xs, y), (xs, 0), VIOLET); d.add(elm.Label().at((xs - 0.45, 1.3)).label('VT1', color=VIOLET, fontsize=11)); ln((xs, 0), (xk, 0), GREEN)
        ln((xk, y), (xk + 0.7, y), g); ln((xk + 1.5, y), (xc, y), g); ln((xk, 0), (xc, 0), g)
        d.add(elm.Dot(open=True, color=g).at((xk + 0.7, y))); d.add(elm.Dot(open=True, color=g).at((xk + 1.5, y)))
    else:
        ln((xs, y), (xs, 2.0), g); ln((xs, 1.0), (xs, 0), g); d.add(elm.Line(color=g).endpoints((xs + 0.03, 1.05), (xs + 0.45, 1.85)))
        d.add(elm.Dot(open=True, color=g).at((xs, 2.0))); d.add(elm.Dot(open=True, color=g).at((xs, 1.0)))
        ln((xk, y), (xc, y), VIOLET); d.add(elm.Label().at((xk + 1.1, y + 0.35)).label('VD1', color=VIOLET, fontsize=11)); ln((xs, 0), (xk, 0), RED); ln((xk, 0), (xc, 0), VIOLET)
    ln((xc, y), (xr, y), BLUE); ln((xc, 0), (xr, 0), BLUE)
    d.add(elm.Capacitor(color=BLUE).endpoints((xc, y), (xc, 0)).label('C', loc='bottom')); d.add(elm.Resistor(color=BLUE).endpoints((xr, y), (xr, 0)).label('$R_н$', loc='bottom'))
    for p in [(xs, y), (xs, 0), (xk, y), (xk, 0), (xc, y), (xc, 0)]: d.add(elm.Dot().at(p))
    d.add(elm.Label().at((x0 + 4.4, -0.9)).label(title, fontsize=12))

if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        sepic_state(d, 0, True, 'Інтервал 1: VT1 проводить $i_{L1}+i_{L2}$')
        sepic_state(d, 11.4, False, 'Інтервал 2: VD1 проводить $i_{L1}+i_{L2}$')
''')
nb.md(r'''
**Напруга на $C_1$.** Обійдемо контур «джерело — L1 — C1 — L2 — спільний провід». Середні напруги на обох дроселях дорівнюють нулю, тому

$$\boxed{\,U_{C1}=U_{вх}\,}$$

незалежно від $D$ і навантаження. Це менше, ніж у схемі Ćuk.

**Регулювальна характеристика.** На інтервалі 1 до L1 прикладено $U_{вх}$, а до L2 — напругу конденсатора, теж $U_{вх}$. На інтервалі 2 L1 має $U_{вх}-U_{C1}-U_{вих}=-U_{вих}$, L2 — $-U_{вих}$. Обидва рівняння балансу однакові:

$$U_{вх}D=U_{вих}(1-D)\quad\Rightarrow\quad\boxed{\,\frac{U_{вих}}{U_{вх}}=\frac{D}{1-D}\,}.$$

Напруги на L1 і L2 однакові в кожен момент часу, тому обидві обмотки можна розмістити на **одному осерді** (зв'язані дроселі). Тоді для тих самих пульсацій достатньо приблизно вдвічі меншої індуктивності кожної обмотки.

Струми: $I_{L1}=I_н\dfrac{D}{1-D}$, $I_{L2}=I_н$, пульсації $\Delta I_{L1,2}=\dfrac{U_{вх}D}{L_{1,2}f_к}$. Вхідний струм неперервний, а вихідний (крізь діод) — імпульсний, тому вихідний конденсатор розраховують, як у підвищувальній схемі.

**Межа РНС/РПС** для Ćuk і SEPIC визначається **сумою** струмів дроселів: використовують формули інвертувальної схеми з $K=2L_ef_к/R_н$, де $L_e=L_1L_2/(L_1+L_2)$, $K_{гр}=(1-D)^2$.

Розділовий конденсатор дає ще одну перевагу: немає шляху постійного струму від входу до виходу. Закривши ключ, навантаження можна повністю знеструмити, чого не вміє підвищувальна схема.
''')
nb.md(r'''
### 🔬 Чотири схеми в ngspice <a class="anchor" id="demo-all"></a>

Оберіть схему, коефіцієнт заповнення й навантаження. Вхідна напруга 12 В, дроселі по 47 мкГн, $C_1=10$ мкФ. Порівняйте, які струми переривчасті, та зверніть увагу на напругу розділового конденсатора.
''')
nb.code(r'''
NAMES = {'boost': 'підвищувальний', 'bb': 'інвертувальний', 'cuk': 'Ćuk', 'sepic': 'SEPIC'}
def four_demo(kind='sepic', D=0.6, R=12):
    two = kind in ('cuk', 'sepic'); K = 2*Lb*fb/R/(2 if two else 1); w = last(conv_sim(kind, D=D, R=R, N=80), 2); p = w['t'] <= w['T']; tt = w['t']
    cur = [(tt, w['iin'], RED, 'вхідний'), (tt, w['id'], GREEN, 'крізь діод')]
    cur2 = [(tt, w['il'], RED, '$i_{L1}$' if two else '$i_L$')] + ([(tt, w['il2'], ORANGE, '$i_{L2}$')] if two else [])
    v = [(tt, w['usw'], BLUE, '$u_к$'), (tt, w['uo'], GREEN, '$u_{вих}$')] + ([(tt, w['uc1'], VIOLET, '$u_{C1}$')] if two else [])
    fig, ax = stack([('u, В', v), ('дроселі, А', cur2), ('i, А', cur)], f'{NAMES[kind]}, D = {D:.2f}, $R_н$ = {R} Ом', 2.0)
    for a in ax: lo, hi = a.get_ylim(); a.set_ylim(lo, hi + 0.35*(hi - lo))
    plt.tight_layout(); plt.show()
    ccm = K >= (D if kind == 'boost' else 1)*(1 - D)**2; print('Режим:', 'неперервних струмів' if ccm else 'переривчастих струмів')
    rows = [('|U_вих|', Ub*gain(kind, D, K), abs(avg(tt, w['uo'])), 'В')]
    if two: rows.append(('U_C1', Ub if kind == 'sepic' else Ub + Ub*gain(kind, D, K), avg(tt, w['uc1']), 'В'))
    compare(rows)

interact(four_demo, kind=widgets.Dropdown(options=[(v, k) for k, v in NAMES.items()], value='sepic', description='Схема'),
         D=widgets.FloatSlider(value=0.6, min=0.2, max=0.75, step=0.05, description='D', continuous_update=False),
         R=widgets.SelectionSlider(options=[6, 12, 20, 40, 100, 200], value=12, description='R_н, Ом', continuous_update=False));
''')
nb.code(r'''
# Перевірка формул Ćuk і SEPIC у базовому режимі: 12 → 18 В, 1,5 А, D = 0,6
def tri_ripple(D, dI, C, rc, T):
    """Розмах напруги на конденсаторі з ESR при трикутному струмі (вихід Ćuk, як у Лекції 5)."""
    x = np.linspace(0, 1, 4001); i = np.where(x < D, -dI/2 + dI*x/D, dI/2 - dI*(x - D)/(1 - D)); return np.ptp(np.cumsum(i)*x[1]*T/C + rc*i)

rows = []
for kind, name in [('cuk', 'Ćuk'), ('sepic', 'SEPIC')]:
    q = last(conv_sim(kind, R=12, N=200), 1); t_ = q['t']; ic1 = np.where(q['isw'] > 0.5, -q['il2'], q['il'])
    rows += [(f'{name}: |U_вих|', 18.0, abs(avg(t_, q['uo'])), 'В'), (f'{name}: U_C1', 30.0 if kind == 'cuk' else 12.0, avg(t_, q['uc1']), 'В'), (f'{name}: I_L1', 2.25, avg(t_, q['il']), 'А'), (f'{name}: I_L2', 1.5, avg(t_, q['il2']), 'А'),
             (f'{name}: діючий струм C1', 1.5*np.sqrt(0.6/0.4), rms(t_, ic1), 'А'), (f'{name}: розмах ΔU_C1', 1.5*0.6/(fb*10e-6), np.ptp(q['uc1']), 'В'), (f'{name}: U_ключа, макс.', 30.0 + 0.45, q['usw'].max(), 'В'),
             (f'{name}: розмах ΔU_вих', (tri_ripple(0.6, dIb, Cb, 5e-3, 1/fb) if kind == 'cuk' else (1.5*0.6/(fb*Cb) + 5e-3*(3.75 - dIb)))*1e3, np.ptp(q['uo'])*1e3, 'мВ')]
compare(rows)
''')

# ================================================================= 6
nb.md(r'''
---

# Чотириключовий понижувально-підвищувальний перетворювач <a class="anchor" id="four-switch"></a>

Схеми з одним ключем, здатні і знижувати, і підвищувати напругу, перевантажують його: сума напруг і сума струмів. Якщо поставити на дросель **два півмости**, вхідний VT1–VT2 та вихідний VT3–VT4, отримаємо неінвертувальну схему з одним дроселем.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        yt, ym, xa, xb = 5.4, 2.7, 4.4, 9.4
        d.add(EMF().endpoints((0, 0), (0, yt)).label('$U_{вх}$', loc='top', ofst=0.15)); wire(d, (0, yt), (xa, yt))
        d.add(elm.Capacitor().endpoints((1.6, yt), (1.6, 0)).label('$C_{вх}$', loc='bottom')); dots(d, (1.6, yt), (1.6, 0))
        for x, up, dn in [(xa, 'VT1', 'VT2'), (xb, 'VT4', 'VT3')]:
            q1 = d.add(MosfetD().theta(0).at((x, ym + 0.3)).anchor('source')); q2 = d.add(MosfetD().theta(0).at((x, ym - 0.3)).anchor('drain'))
            wire(d, (x, yt), q1.drain); wire(d, q1.source, q2.drain); wire(d, q2.source, (x, 0)); dots(d, (x, ym), (x, 0))
            for q, n in [(q1, up), (q2, dn)]: d.add(elm.Label().at((x + 1.2, q.gate[1] - 0.15)).label(n)); d.add(elm.Dot(open=True).at(q.gate))
        wire(d, (xa, ym), (xa + 1.2, ym)); d.add(elm.Inductor().endpoints((xa + 1.2, ym), (xb - 1.2, ym)).label('L1', loc='top', ofst=0.2)); wire(d, (xb - 1.2, ym), (xb, ym))
        wire(d, (xb, yt), (14.0, yt)); d.add(elm.Capacitor().endpoints((12.0, yt), (12.0, 0)).label('$C_{вих}$', loc='bottom')); dots(d, (12.0, yt), (12.0, 0))
        d.add(elm.Resistor().endpoints((14.0, yt), (14.0, 0)).label('$R_н$', loc='bottom')); wire(d, (0, 0), (14.0, 0)); d.add(elm.Ground().at((xa, 0)))
''')
nb.md(r'''
| Умова | Вхідний півміст | Вихідний півміст | $U_{вих}/U_{вх}$ |
|---|---|---|---|
| $U_{вх}$ помітно вища за $U_{вих}$ | VT1/VT2 комутують з $D_1$ | VT4 відкритий постійно, VT3 закритий | $D_1$ (понижувальний) |
| $U_{вх}$ помітно нижча за $U_{вих}$ | VT1 відкритий постійно, VT2 закритий | VT3/VT4 комутують, $D_3$ — для VT3 | $1/(1-D_3)$ (підвищувальний) |
| $U_{вх}\approx U_{вих}$ | обидва півмости комутують | обидва півмости комутують | $D_1/(1-D_3)$ |

Характеристику третього режиму легко вивести: середня напруга лівого виводу дроселя $D_1U_{вх}$, правого — $(1-D_3)U_{вих}$, а в усталеному режимі вони рівні. Кожен транзистор витримує лише $U_{вх}$ **або** $U_{вих}$, а в перших двох режимах комутують тільки два з чотирьох ключів. Тому ККД вищий, ніж у SEPIC, а габарити менші — ціною складнішого керування. Так побудовано зарядні пристрої ноутбуків з регульованою вихідною напругою та стабілізатори автомобільної мережі. Усі ключі активні, тож перетворювач двонапрямлений.
''')

# ================================================================= 7
nb.md(r'''
---

# Порівняння та вибір схеми <a class="anchor" id="compare"></a>

| Схема | $\lvert U_{вих}\rvert/U_{вх}$ (РНС) | Полярність | Макс. напруга ключа й діода | Середній струм відкритого ключа | $K_{гр}$ | Вхідний / вихідний струм | $U_{C1}$ |
|---|---|---|---|---|---|---|---|
| Понижувальна | $D$ | + | $U_{вх}$ | $I_н$ | $1-D$ | переривчастий / неперервний | — |
| Підвищувальна | $\frac{1}{1-D}$ | + | $U_{вих}$ | $\frac{I_н}{1-D}$ | $D(1-D)^2$ | неперервний / переривчастий | — |
| Інвертувальна | $\frac{D}{1-D}$ | − | $U_{вх}+\lvert U_{вих}\rvert$ | $\frac{I_н}{1-D}$ | $(1-D)^2$ | переривчасті обидва | — |
| Ćuk | $\frac{D}{1-D}$ | − | $U_{вх}+\lvert U_{вих}\rvert$ | $\frac{I_н}{1-D}$ | $(1-D)^2$ * | неперервні обидва | $U_{вх}+\lvert U_{вих}\rvert$ |
| SEPIC | $\frac{D}{1-D}$ | + | $U_{вх}+U_{вих}$ | $\frac{I_н}{1-D}$ | $(1-D)^2$ * | неперервний / переривчастий | $U_{вх}$ |
| Чотириключова | $\frac{D_1}{1-D_3}$ | + | $U_{вх}$; $U_{вих}$ | $I_L$ | — (синхронна) | залежить від режиму | — |

\* з $L_e=L_1\parallel L_2$ у виразі для $K$.

**Використання ключа** — скільки корисної потужності припадає на одиницю «встановленої потужності» $U_{VT.max}I_{VT.д}$. Без урахування пульсацій:

- понижувальна: $\dfrac{U_{вих}I_н}{U_{вх}\sqrt D I_н}=\sqrt D$;
- підвищувальна: $\dfrac{U_{вих}I_н}{U_{вих}\sqrt D\,I_н/(1-D)}=\dfrac{1-D}{\sqrt D}$;
- інвертувальна, Ćuk, SEPIC: $\sqrt D(1-D)$ — не більше ніж 0,385 (при $D=1/3$).

Висновок: якщо напругу треба лише знижувати або лише підвищувати, беріть відповідну просту схему; універсальні схеми — тільки тоді, коли без них не обійтися.
''')
nb.code(r'''
def comparison_plot():
    D = np.linspace(0.01, 0.99, 400); fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
    for y, col, lab in [(D, BLUE, 'понижувальна'), (1/(1 - D), RED, 'підвищувальна'), (D/(1 - D), GREEN, 'інвертувальна, Ćuk, SEPIC')]: ax[0].plot(D, y, color=col, label=lab)
    ax[0].axhline(1, color='gray', lw=0.8, ls=':'); ax[0].set_ylim(0, 6); ax[0].set_xlabel('D'); ax[0].set_ylabel('$|U_{вих}|/U_{вх}$'); ax[0].set_title('Регулювальні характеристики (РНС)'); ax[0].legend(loc='upper left')
    M = np.logspace(-1, 1, 400)
    ax[1].semilogx(M[M <= 1], np.sqrt(M[M <= 1]), color=BLUE, label='понижувальна'); Db_ = 1 - 1/M[M > 1.02]; ax[1].semilogx(M[M > 1.02], np.minimum((1 - Db_)/np.sqrt(Db_), 1.5), color=RED, label='підвищувальна')
    Du = M/(1 + M); ax[1].semilogx(M, np.sqrt(Du)*(1 - Du), color=GREEN, label='інвертувальна, Ćuk, SEPIC'); ax[1].set_ylim(0, 1.5)
    ax[1].set_xlabel('$|U_{вих}|/U_{вх}$'); ax[1].set_ylabel('$P_{вих}/(U_{VT.max}I_{VT.д})$'); ax[1].set_title('Використання ключа'); ax[1].legend(loc='upper left'); plt.tight_layout(); plt.show()
comparison_plot()
''')

# ================================================================= 8
nb.md(r'''
---

# Приклад розрахунку підвищувального перетворювача <a class="anchor" id="design"></a>

**Завдання.** Світлодіодний світильник (24 В, 2 А) живиться від акумулятора 12 В, напруга якого змінюється в межах 10–14 В. Частота комутації 150 кГц, пульсації вихідної напруги — до 1 % (0,24 В). Розрахувати силову частину.
''')
nb.code(r'''
Uv, Ion, fv = 24.0, 2.0, 150e3
# Крок 1. Коефіцієнт заповнення і вхідний струм на межах діапазону (ідеальна схема)
for Ui in (10.0, 12.0, 14.0): print(f'1) U_вх = {Ui:g} В: D = {1 - Ui/Uv:.3f}, I_L = {Ion*Uv/Ui:.2f} А, U_вх·D = {Ui*(1 - Ui/Uv):.2f} В')
# Крок 2. Дросель: найбільший добуток U_вх·D — при U_вх = U_вих/2 = 12 В; ΔI_L ≤ 30 % від найбільшого I_L
ILm = Ion*Uv/10; Lv_min = 12*0.5/(fv*0.3*ILm); Lv = 33e-6
dI10 = 10*(1 - 10/Uv)/(Lv*fv); Ipk = ILm + dI10/2
print(f'2) L ≥ {Lv_min*1e6:.1f} мкГн → 33 мкГн; при 10 В: ΔI_L = {dI10:.2f} А, I_max = {Ipk:.2f} А → струм насичення ≥ {1.25*Ipk:.1f} А')
# Крок 3. Вихідний конденсатор: половину допуску (0,12 В) — на ємнісну складову, половину — на ESR
Dv = 1 - 10/Uv; Cmin = Ion*Dv/(fv*0.12); rcm = 0.12/Ipk
print(f'3) C ≥ {Cmin*1e6:.0f} мкФ → 100 мкФ; ESR ≤ {rcm*1e3:.0f} мОм; діючий струм ≈ {Ion*np.sqrt(Dv/(1 - Dv)):.2f} А')
# Крок 4. Ключ і діод: U_max = 24 В → клас 40–60 В
Iv = np.sqrt(Dv*(ILm**2 + dI10**2/12)); print(f'4) VT1: 60 В, діючий струм {Iv:.2f} А; VD1: Шотткі 60 В, середній струм {Ion:g} А')
# Крок 5. Втрати при 10 В: r_вв = 15 мОм, r_L = 20 мОм, U_пр = 0,45 В, перемикання 2×20 нс, ESR 15 мОм
Pp = [15e-3*Iv**2, 0.45*Ion, 20e-3*(ILm**2 + dI10**2/12), 0.5*Uv*ILm*40e-9*fv, 15e-3*Ion**2*Dv/(1 - Dv)]
print('5) втрати: ' + ', '.join(f'{n} {v:.2f}' for n, v in zip(['ключ', 'діод', 'дросель', 'перемикання', 'ESR'], Pp)) + f' Вт; разом {sum(Pp):.2f} Вт, ККД ≈ {100*48/(48 + sum(Pp)):.1f} %')
# Крок 6. Перевірка запасу до максимуму характеристики
print(f'6) M_max = 0,5·√(R_н/(r_L + r_вв)) = {0.5*np.sqrt(12/35e-3):.1f} ≫ {Uv/10:.1f} — робоча точка далеко від максимуму')
''', hidden=False)
nb.code(r'''
q = last(conv_sim('boost', Uin=10, D=Dv, f=fv, L=Lv, C=100e-6, R=12, esr=15e-3, N=150), 1); t_ = q['t']
compare([('U_вих при U_вх = 10 В', 24.0, avg(t_, q['uo']), 'В'), ('ΔI_L', dI10, np.ptp(q['il']), 'А'), ('максимальний струм ключа', Ipk, q['isw'][q['t'] > 1e-7].max(), 'А'),
         ('діючий струм ключа', Iv, rms(t_, q['isw']), 'А'), ('ΔU_вих', (Ion*Dv/(fv*100e-6) + 15e-3*(Ipk - dI10))*1e3, np.ptp(q['uo'])*1e3, 'мВ')])
print(f'Вимога: пульсації не більші за 240 мВ — {"виконано" if np.ptp(q["uo"]) < 0.24 else "НЕ виконано"}')
''')
nb.md(nb.box('practice', 'де що застосовують', r'''
**Підвищувальна** — драйвери світлодіодів, коректори коефіцієнта потужності, узгодження сонячних панелей. **Інвертувальна** — від'ємне живлення підсилювачів і дисплеїв, керування затворами. **SEPIC** — живлення від батареї, напруга якої проходить рівень виходу, при потужностях до десятків ватів. **Ćuk** — там, де потрібні малі пульсації обох струмів. **Чотириключова** — універсальні зарядні пристрої та бортові стабілізатори потужністю від десятків ватів до кіловат. Якщо замінити дросель інвертувальної схеми двообмотковим, отримаємо зворотноходовий перетворювач (Лекція 8).
'''))
nb.questions('інвертувальна схема, Ćuk, SEPIC, порівняння', [
    ('Чому в інвертувальній схемі ключ має витримувати $U_{вх}+|U_{вих}|$?', 'Коли проводить діод, нижній (для ключа — вихідний) вивід має потенціал $-|U_{вих}|$, а верхній — $+U_{вх}$; різниця прикладена до закритого ключа.'),
    ('Як без розрахунку знайти напругу розділового конденсатора SEPIC?', 'Середні напруги на L1 і L2 нульові, а $C_1$ через них під\'єднаний до джерела, тому $U_{C1}=U_{вх}$.'),
    ('У схемі Ćuk $U_{вх}=10$ В, $D=0{,}5$. Чому дорівнюють $U_{вих}$ і $U_{C1}$?', '$|U_{вих}|=10$ В (полярність протилежна), $U_{C1}=U_{вх}+|U_{вих}|=20$ В.'),
    ('Чому в SEPIC обидва дроселі можна намотати на одному осерді?', 'Напруги на них у кожен момент однакові ($U_{вх}$ на інтервалі 1, $-U_{вих}$ на інтервалі 2), отже, однакова й швидкість зміни потоку; обмотки з однаковою кількістю витків не заважають одна одній.'),
    ('Яка схема має найгірше використання ключа і чому?', 'Інвертувальна, Ćuk і SEPIC: ключ витримує суму вхідної та вихідної напруг і проводить суму вхідного та вихідного струмів. Максимум $P/(U\\,I_д)=0{,}385$.')])
nb.problems('підвищувальні та інвертувальні перетворювачі', [
    (r'Підвищувальний перетворювач 5 → 12 В, $I_н=1$ А, $f_к=300$ кГц. Знайдіть $D$, $I_L$, індуктивність для $\Delta I_L=0{,}3I_L$ та ємність для $\Delta U_C=60$ мВ.',
     r'$D=1-5/12=0{,}583$; $I_L=1/(1-D)=2{,}4$ А; $\Delta I_L=0{,}72$ А. $L=U_{вх}D/(f_к\Delta I_L)=5\cdot0{,}583/(3\cdot10^5\cdot0{,}72)=13{,}5$ мкГн. $C=I_нD/(f_к\Delta U_C)=0{,}583/(3\cdot10^5\cdot0{,}06)=32{,}4$ мкФ.'),
    (r'Дросель підвищувального перетворювача має $r_L=80$ мОм, навантаження 32 Ом. Якого найбільшого коефіцієнта підвищення можна досягти, за якого $D$? Який ККД при $M=4$ (на робочій гілці)?',
     r'$r_L/R_н=0{,}0025$; $D\prime_{опт}=0{,}05$, $D=0{,}95$, $M_{max}=1/(2\cdot0{,}05)=10$. Для $M=4$: $D\prime^2-D\prime/4+0{,}0025=0$, $D\prime=0{,}125+\sqrt{0{,}015625-0{,}0025}=0{,}2396$. $\eta=MD\prime=0{,}958$, тобто 95,8 %.'),
    (r'Інвертувальний перетворювач: $U_{вх}=24$ В, $L=22$ мкГн, $f_к=100$ кГц, $D=0{,}3$, $R_н=50$ Ом. Визначте режим і вихідну напругу.',
     r'$K=2\cdot22\cdot10^{-6}\cdot10^5/50=0{,}088<(1-0{,}3)^2=0{,}49$ — РПС. $M=D/\sqrt K=0{,}3/0{,}2966=1{,}011$; $U_{вих}=-24{,}3$ В (у РНС було б $-10{,}3$ В). Перевірка через енергію: $P=U_{вх}^2D^2/(2Lf_к)=576\cdot0{,}09/4{,}4=11{,}8$ Вт $=24{,}3^2/50$.'),
    (r'SEPIC живиться від акумулятора 9–16 В і дає 12 В, 1,5 А при $f_к=200$ кГц. Знайдіть межі $D$, максимальну напругу ключа, найбільший середній струм L1 та $C_1$ для $\Delta U_{C1}\le0{,}5$ В.',
     r'$D=U_{вих}/(U_{вх}+U_{вих})$: при 9 В $D=12/21=0{,}571$, при 16 В $D=12/28=0{,}429$. $U_{VT.max}=16+12=28$ В. $I_{L1}=I_нD/(1-D)=1{,}5\cdot12/9=2{,}0$ А. $C_1\ge I_нD/(f_к\Delta U_{C1})=1{,}5\cdot0{,}571/(2\cdot10^5\cdot0{,}5)=8{,}6$ мкФ. Керамічний конденсатор під напругою до 16 В втрачає помітну частину ємності, тому беремо 22 мкФ на напругу не менше 25 В.')])

nb.finish('схеми, що підвищують та інвертують напругу', r'''
1. **Підвищувальна**: $U_{вих}=\dfrac{U_{вх}}{1-D}$, $I_L=\dfrac{I_н}{1-D}$, $\Delta I_L=\dfrac{U_{вх}D}{Lf_к}$, $\Delta U_C=\dfrac{I_нD}{f_кC}$; ключ витримує $U_{вих}$. Навантаження завжди з'єднане з джерелом через дросель і діод.
2. З опором дроселя $M=\dfrac{D'}{D'^2+r_L/R_н}$, де $D'=1-D$; максимум $M_{max}=\frac12\sqrt{R_н/r_L}$ при $D'=\sqrt{r_L/R_н}$, де ККД лише 50 %. Тому $D$ обмежують.
3. **Інвертувальна**: $|U_{вих}|=U_{вх}\dfrac{D}{1-D}$, $I_L=\dfrac{I_н}{1-D}$, ключ витримує $U_{вх}+|U_{вих}|$, обидва зовнішні струми переривчасті.
4. **РПС**: підвищувальна — $M=\frac12\left(1+\sqrt{1+4D^2/K}\right)$ при $K<D(1-D)^2$; інвертувальна — $M=D/\sqrt K$ при $K<(1-D)^2$. Без навантаження напруга зростає необмежено.
5. **Ćuk**: $M=\dfrac{D}{1-D}$ з інверсією, $U_{C1}=U_{вх}+|U_{вих}|$, вхідний і вихідний струми неперервні. **SEPIC**: той самий $M$ без інверсії, $U_{C1}=U_{вх}$, дроселі можна зв'язати.
6. **Чотириключова** схема має $M=\dfrac{D_1}{1-D_3}$ і значно менше навантажує ключі, ніж одноключові універсальні схеми.

**Далі:** Лекція 7 пояснює, як вимірювати вихідну напругу й керувати коефіцієнтом заповнення, щоб система була точною, швидкою і стійкою.
''')
nb.save()
