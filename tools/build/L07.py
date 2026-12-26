from nbgen import NB

nb = NB('07')
nb.header(['Навіщо потрібен зворотний зв\'язок; структура контуру керування і ШІМ-модулятор',
           'Усереднення: модель перетворювача для малих сигналів, метод простору станів',
           'Передавальна функція «керування — вихід», подвійний полюс LC-фільтра, нуль ESR, нуль у правій півплощині',
           'Керування за напругою: коефіцієнт петлі, запас за фазою, коректори типів I, II, III',
           'Реакція на стрибок навантаження: усереднена та перемикальна моделі в ngspice',
           'Керування за струмом і компенсація нахилу',
           'Цифрове керування, м\'який пуск і захисти'])
nb.toc([(0, 'Зворотний зв\'язок і ШІМ-модулятор', 'loop'),
        (1, '🔬 Робота ШІМ-модулятора', 'demo-pwm'),
        (0, 'Усереднена модель перетворювача', 'averaging'),
        (1, '⚙️ PySpice: усереднена модель проти перемикальної', 'spice-avg'),
        (0, 'Частотна характеристика «керування — вихід»', 'gvd'),
        (1, '⚙️ PySpice: «вимірювання» діаграми Боде', 'spice-bode'),
        (0, 'Нуль у правій півплощині', 'rhp'),
        (0, 'Керування за напругою та вибір коректора', 'voltage-mode'),
        (1, '🔬 Коректор типу III', 'demo-type3'),
        (1, '⚙️ PySpice: стрибок навантаження у замкненій системі', 'spice-step'),
        (0, 'Керування за струмом', 'current-mode'),
        (1, '🔬 Субгармонічна нестійкість', 'demo-slope'),
        (0, 'Цифрове керування', 'digital'),
        (0, 'М\'який пуск і захисти', 'protection'),
        (0, '📌 Підсумок лекції', 'summary'),
        (0, '📚 Рекомендована література', 'references')])
nb.setup(r'''
# ---------- допоміжні функції цієї лекції ----------
BLUE, RED, GREEN, ORANGE, VIOLET = '#2563eb', '#dc2626', '#16a34a', '#f59e0b', '#7c3aed'
# Базовий понижувальний перетворювач (той самий, що в Лекції 5): 48 → 12 В, 5 А, 100 кГц
UIN, UOUT, LB, CB, RN, RLB, RCB, FS = 48.0, 12.0, 68e-6, 100e-6, 2.4, 30e-3, 20e-3, 100e3
F0 = 1/(2*np.pi*np.sqrt(LB*CB)); FESR = 1/(2*np.pi*RCB*CB)

def wire(d, *pts):
    """Ламана з'єднувальна лінія через задані точки."""
    for p, q in zip(pts[:-1], pts[1:]):
        d.add(elm.Line().endpoints(p, q))

def dots(d, *pts):
    for p in pts: d.add(elm.Dot().at(p))

def compare(rows, h1='формула', h2='ngspice'):
    """Порівняльна таблиця; rows: (назва, перше значення, друге значення, одиниця)."""
    print(f"{'Величина':<40}{h1:>12}{h2:>14}   од.   різниця")
    for name, a, b, unit in rows:
        print(f'{name:<40}{a:>12.4g}{b:>14.4g}   {unit:<5}{(b/a - 1)*100:>+6.1f} %')

def modulator(c, ctl='d', Up=1.0, f=FS):
    """ШІМ-модулятор: пилкоподібна напруга 0…Up порівнюється з напругою вузла ctl; вихід g = 1, поки u(ctl) > пилка."""
    T = 1/f
    c.PulseVoltageSource('saw', 'saw', c.gnd, initial_value=0, pulsed_value=Up, delay_time=0, rise_time=0.998*T, fall_time=1e-3*T, pulse_width=5e-4*T, period=T)
    c.raw_spice += f'Bg g 0 V=0.5+0.5*tanh({500/Up}*(V({ctl})-V(saw)))\n'

def power_stage(c, switching, ctl='d', Up=1.0, U0=UOUT, I0=UOUT/RN, C0=CB, Rn=RN):
    """Силова частина: два ключі з модулятором (switching=True) або усереднене джерело u = U_вх·u_ctl/Up."""
    if switching:
        c.include(lib('power')); c.V('in', 'in', c.gnd, UIN); modulator(c, ctl, Up); c.raw_spice += 'Bn gn 0 V=1-V(g)\n'
        c.S(1, 'in', 'sw', 'g', c.gnd, model='SW_10M'); c.S(2, 'sw', c.gnd, 'gn', c.gnd, model='SW_10M')
        I0 = I0 - U0*(1 - U0/UIN)/(LB*FS)/2                        # миттєвий струм на початку періоду — мінімум пульсації
    else: c.raw_spice += f'Bs sw 0 V={UIN/Up}*V({ctl})\n'
    c.V('il', 'sw', 'a', 0); c.L(1, 'a', 'b', LB, initial_condition=I0); c.R('l', 'b', 'out', RLB)
    c.R('esr', 'out', 'cx', RCB); c.C(1, 'cx', c.gnd, C0, initial_condition=U0); c.R('n', 'out', c.gnd, Rn)

def period_avg(t, x, f=FS):
    """Ковзне середнє за один період комутації (прибирає пульсації)."""
    T = 1/f; tt = np.arange(t[0], t[-1], T/50); X = np.concatenate([[0], np.cumsum(np.diff(t)*(x[1:] + x[:-1])/2)])
    tc = tt[tt > T]; return tc - T/2, (np.interp(tc, t, X) - np.interp(tc - T, t, X))/T
''')

# ================================================================= 1
nb.md(r'''
---

# Зворотний зв'язок і ШІМ-модулятор <a class="anchor" id="loop"></a>

''' + nb.goals(['Пояснювати роботу ШІМ-модулятора і визначати його коефіцієнт передачі',
                'Будувати усереднену модель перетворювача та виводити передавальну функцію «керування — вихід»',
                'Розпізнавати на діаграмі Боде подвійний полюс, нуль ESR і нуль у правій півплощині',
                'Розраховувати коректор типу III для заданих частоти зрізу і запасу за фазою',
                'Пояснювати керування за піковим струмом і потребу в компенсації нахилу',
                'Оцінювати вплив затримки та роздільної здатності цифрової системи керування']) + nb.concepts([
    ('Коефіцієнт петлі $T(s)$', 'Добуток передавальних функцій усіх ланок замкненого контуру'),
    ('Частота зрізу $f_з$', 'Частота, на якій $\\lvert T\\rvert=1$ (0 дБ); визначає швидкодію системи'),
    ('Запас за фазою $\\varphi_з$', '$180°+\\arg T$ на частоті зрізу; міра віддаленості від самозбудження'),
    ('Усереднена модель', 'Модель, у якій напруги й струми замінено їхніми середніми за період комутації значеннями'),
    ('Коректор (компенсатор)', 'Підсилювач похибки з RC-колами, що формує потрібний вигляд $T(s)$'),
    ('Компенсація нахилу', 'Додавання пилкоподібного сигналу до виміряного струму для усунення субгармонічних коливань')]))
nb.md(r'''
У Лекціях 5 і 6 ми знайшли, яким має бути коефіцієнт заповнення для потрібної напруги. Але незмінний $D$ не забезпечить сталої напруги: $U_{вх}$ змінюється, навантаження коливається, на опорах і діодах є спади, а в режимі переривчастих струмів зникає навіть залежність $U_{вих}=DU_{вх}$. Тому вихідну напругу вимірюють, порівнюють з **опорною** і за різницею коригують $D$ — утворюють **зворотний зв'язок**.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        def block(x, y, w, text, col='k', h=1.2):
            d.add(elm.Rect(corner1=(0, 0), corner2=(w, h)).theta(0).at((x, y - h/2)).color(col)); d.add(elm.Label().theta(0).at((x + w/2, y - 0.12)).label(text, fontsize=11))
        def arrow(p, q, lab=None, loc='top', ofst=0.1):
            a = elm.Arrow().endpoints(p, q); d.add(a.label(lab, loc=loc, ofst=ofst) if lab else a)
        y, yb = 3.2, 0.6
        block(3.4, y, 2.6, 'Коректор\n$G_c(s)$', BLUE); block(7.6, y, 2.6, 'ШІМ\n$1/U_п$', BLUE); block(11.6, y, 3.4, 'Силова частина\n$G_{ud}(s)$', RED)
        block(7.6, yb, 2.6, 'Дільник $H$', GREEN)
        d.add(elm.Rect(corner1=(-0.32, -0.32), corner2=(0.32, 0.32)).theta(0).at((1.9, y))); d.add(elm.Label().at((1.9, y - 0.12)).label('Σ'))
        arrow((0.2, y), (1.58, y), '$U_{оп}$'); arrow((2.22, y), (3.4, y), '$u_{пох}$'); arrow((6.0, y), (7.6, y), '$u_{кер}$'); arrow((10.2, y), (11.6, y), '$D$')
        wire(d, (15.0, y), (17.4, y)); d.add(elm.Arrow().endpoints((16.4, y), (17.4, y)).label('$u_{вих}$', loc='top')); d.add(elm.Dot().at((16.0, y)))
        wire(d, (16.0, y), (16.0, yb)); arrow((16.0, yb), (10.2, yb)); wire(d, (7.6, yb), (1.9, yb)); arrow((1.9, yb), (1.9, y - 0.32))
        d.add(elm.Label().at((2.25, y - 0.85)).label('−', fontsize=15)); d.add(elm.Label().at((1.3, y - 0.5)).label('+', fontsize=13))
        arrow((12.6, 5.0), (12.6, y + 0.6)); d.add(elm.Label().at((12.6, 5.35)).label('$u_{вх}$')); arrow((14.0, 5.0), (14.0, y + 0.6)); d.add(elm.Label().at((14.0, 5.35)).label('$i_н$'))
''')
nb.md(r'''
*Структура контуру керування.* Вхідна напруга і струм навантаження діють як **збурення**, які контур має пригнічувати.

Якщо розірвати петлю в будь-якому місці й перемножити передавальні функції ланок, отримаємо коефіцієнт петлі

$$T(s)=G_c(s)\cdot\frac{1}{U_п}\cdot G_{ud}(s)\cdot H .$$

Замкнена система відпрацьовує опорну напругу з коефіцієнтом $\frac1H\cdot\frac{T}{1+T}$, а дію збурень **послаблює** в $1+T$ разів. Отже, на низьких частотах потрібне велике $|T|$ — для точності, а в околі $|T|=1$ — достатній запас за фазою, щоб знаменник $1+T$ не наближався до нуля.

### ШІМ-модулятор

Аналоговий модулятор — це компаратор, який порівнює повільну напругу керування $u_{кер}$ з пилкоподібною напругою амплітудою $U_п$ і частотою $f_к$. Поки $u_{кер}$ більша за пилку, ключ відкритий. З подібності трикутників

$$\boxed{\,D=\frac{u_{кер}}{U_п}\,}\qquad\Rightarrow\qquad \text{коефіцієнт передачі модулятора } \frac{1}{U_п}.$$

Пилка може наростати (модуляція заднього фронту, найпоширеніша), спадати (переднього) або бути симетричною трикутною (обох фронтів, типова для інверторів, Лекція 12). У реальних мікросхемах після компаратора стоїть **RS-тригер** (защіпка): він не дає ключу перемикнутися вдруге за період через завади.
''')
nb.md(r'''
### 🔬 Робота ШІМ-модулятора <a class="anchor" id="demo-pwm"></a>
''')
nb.code(r'''
def pwm_demo(u0=0.8, am=0.4, Up=2.0):
    n, tt = 24, np.linspace(0, 24, 12000); saw = Up*(tt % 1); uc = u0 + am*np.sin(2*np.pi*tt/n); g = uc > saw
    fig, ax = plt.subplots(2, 1, figsize=(10, 4.6), sharex=True, gridspec_kw=dict(height_ratios=[1.6, 1]))
    ax[0].plot(tt*10, saw, color='#9ca3af', lw=1.2, label='пилка'); ax[0].plot(tt*10, uc, color=RED, label='$u_{кер}$'); ax[0].set_ylabel('u, В'); ax[0].set_ylim(-0.1, Up*1.35); ax[0].legend(loc='upper right', ncol=2)
    ax[1].fill_between(tt*10, 0, g, step='post', color=BLUE, alpha=0.35, lw=0); Da = np.array([g[(tt >= k) & (tt < k + 1)].mean() for k in range(n)])
    ax[1].step(np.arange(n + 1)*10, np.append(Da, Da[-1]), where='post', color=RED, label='D за період'); ax[1].plot(tt*10, np.clip(uc/Up, 0, 1), 'k:', lw=1.3, label='$u_{кер}/U_п$'); ax[1].set_ylim(0, 1.6)
    ax[1].set_ylabel('імпульси, D'); ax[1].set_xlabel('t, мкс'); ax[1].legend(loc='upper right', ncol=2, fontsize=9); ax[1].margins(x=0); plt.tight_layout(); plt.show()
interact(pwm_demo, u0=widgets.FloatSlider(value=0.8, min=0, max=2, step=0.1, description='U₀, В'), am=widgets.FloatSlider(value=0.4, min=0, max=1, step=0.1, description='Амплітуда'),
         Up=widgets.FloatSlider(value=2, min=1, max=4, step=0.5, description='U_п, В'));
''')

# ================================================================= 2
nb.md(r'''
---

# Усереднена модель перетворювача <a class="anchor" id="averaging"></a>

Перетворювач — нелінійна система зі змінною структурою, а теорія автоматичного керування працює з лінійними. Місток між ними — **усереднення**. Нас цікавлять процеси, значно повільніші за період комутації, тож замінимо кожну величину її ковзним середнім:

$$\overline{x}(t)=\frac{1}{T_к}\int_{t-T_к}^{t}x(\tau)\,d\tau .$$

Пульсації зникають, а повільні зміни лишаються.

### Усереднений ключ

У понижувальному перетворювачі ключі формують напругу $u_к$, що дорівнює $U_{вх}$ протягом $dT_к$ і нулю решту часу. Її середнє — $\overline u_к=d\,\overline u_{вх}$, а середній вхідний струм $\overline i_{вх}=d\,\overline i_L$. Отже, пару ключів замінюють **ідеальним трансформатором** з регульованим коефіцієнтом $1:d$, який «пропускає» і постійний струм. LC-фільтр уже лінійний, його не чіпаємо.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.2) as d:
        y = 3.2
        d.add(EMF().endpoints((0, 0), (0, y)).label('$u_{вх}$', loc='top', ofst=0.15)); wire(d, (0, y), (2.6, y)); wire(d, (0, 0), (2.6, 0))
        d.add(CurrentSource(color=BLUE).endpoints((2.6, y), (2.6, 0)).label('$d\\,i_L$', loc='top', ofst=0.15))
        d.add(EMF(color=BLUE).endpoints((4.6, 0), (4.6, y)).label('$d\\,u_{вх}$', loc='bottom', ofst=0.15))
        d.add(elm.Rect(corner1=(0, 0), corner2=(5.35, y + 0.5)).theta(0).at((0.8, -0.25)).color(BLUE).linestyle('--')); d.add(elm.Label().at((3.7, y + 0.5)).label('усереднена пара ключів', color=BLUE, fontsize=11))
        wire(d, (4.6, y), (6.6, y)); d.add(elm.Inductor().endpoints((6.6, y), (8.8, y)).label('L', loc='top', ofst=0.2)); d.add(elm.Resistor().endpoints((8.8, y), (10.8, y)).label('$r_L$', loc='top'))
        d.add(elm.Arrow().endpoints((7.0, y - 0.4), (8.2, y - 0.4)).label('$i_L$', loc='bottom'))
        wire(d, (10.8, y), (13.6, y)); d.add(elm.Resistor().endpoints((11.4, y), (11.4, 1.6)).label('$r_C$', loc='bottom')); d.add(elm.Capacitor().endpoints((11.4, 1.6), (11.4, 0)).label('C', loc='bottom'))
        d.add(elm.Resistor().endpoints((13.6, y), (13.6, 0)).label('$R_н$', loc='bottom')); wire(d, (4.6, 0), (13.6, 0)); wire(d, (2.6, 0), (4.6, 0)); dots(d, (11.4, y), (11.4, 0)); d.add(elm.Ground().at((3.6, 0)))
''')
nb.md(r'''
### Метод простору станів

Загальний шлях, придатний для будь-якої схеми. Для кожного інтервалу записують рівняння стану з вектором $\mathbf x=(i_L,\ u_C)^T$:

$$\dot{\mathbf x}=\mathbf A_1\mathbf x+\mathbf B_1u_{вх}\ \text{(ключ замкнений)},\qquad \dot{\mathbf x}=\mathbf A_2\mathbf x+\mathbf B_2u_{вх}\ \text{(розімкнений)}$$

і зважують їх частками періоду:

$$\dot{\overline{\mathbf x}}=\left[d\mathbf A_1+(1-d)\mathbf A_2\right]\overline{\mathbf x}+\left[d\mathbf B_1+(1-d)\mathbf B_2\right]u_{вх}.$$

Для ідеального понижувального перетворювача структура LC-кола та навантаження не змінюється, змінюється лише під'єднання джерела:

$$\mathbf A_1=\mathbf A_2=\begin{pmatrix}0&-\frac1L\\[2pt]\frac1C&-\frac1{R_нC}\end{pmatrix},\qquad \mathbf B_1=\begin{pmatrix}\frac1L\\0\end{pmatrix},\qquad \mathbf B_2=\begin{pmatrix}0\\0\end{pmatrix}.$$

### Лінеаризація

Подамо величини як суму робочої точки і малого відхилення: $d=D+\hat d$, $u_{вх}=U_{вх}+\hat u_{вх}$, $\overline{\mathbf x}=\mathbf X+\hat{\mathbf x}$. Добутками малих величин знехтуємо:

$$\dot{\hat{\mathbf x}}=\mathbf A\hat{\mathbf x}+\mathbf B\hat u_{вх}+\left[(\mathbf A_1-\mathbf A_2)\mathbf X+(\mathbf B_1-\mathbf B_2)U_{вх}\right]\hat d .$$

Для понижувальної схеми $\mathbf A_1=\mathbf A_2$, тому керування входить лише як джерело $U_{вх}\hat d$ перед LC-фільтром: модель лінійна щодо $d$ за сталої $U_{вх}$, а її динаміка не залежить від $D$. Для підвищувальної та інвертувальної схем $\mathbf A_1\ne\mathbf A_2$, і поведінка залежить від робочої точки.

**Межі застосовності.** Усереднена модель нічого не знає про пульсації і втрачає точність, коли частота сигналу наближається до $f_к/2$. Практично їй довіряють до $f_к/10\ldots f_к/5$.
''')
nb.md(r'''
### ⚙️ PySpice: усереднена модель проти перемикальної <a class="anchor" id="spice-avg"></a>

Коефіцієнт заповнення розімкненого перетворювача стрибком змінюється з 0,25 до 0,30. Перемикальна модель має два ключі та модулятор, усереднена — одне кероване джерело напруги $U_{вх}d$, для якого крок розрахунку може бути в десятки разів більшим.
''')
nb.code(r'''
def d_step(switching, D0=0.25, D1=0.30, t1=0.2e-3, t_end=2.2e-3):
    c = Circuit('D step'); U0 = D0*UIN/(1 + RLB/RN)
    c.PulseVoltageSource('d', 'd', c.gnd, initial_value=D0, pulsed_value=D1, delay_time=t1, rise_time=1e-7, fall_time=1e-7, pulse_width=1, period=2)
    power_stage(c, switching, U0=U0, I0=U0/RN); an = tran_checked(c, t_end, 4e-8 if switching else 2e-6); A = np.array
    return A(an.time), A(an['out']), A(an.branches['vil'])
ts, us, is_ = d_step(True); ta, ua, ia = d_step(False)
fig, ax = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
for a, ys, ya, lab in [(ax[0], us, ua, '$u_{вих}$, В'), (ax[1], is_, ia, '$i_L$, А')]:
    a.plot(ts*1e3, ys, color='#93c5fd', lw=1, label='перемикальна'); a.plot(ta*1e3, ya, color=RED, lw=1.8, label='усереднена'); a.set_ylabel(lab); a.legend(loc='upper right'); a.margins(x=0)
ax[1].set_xlabel('t, мс'); ax[0].set_title('Стрибок коефіцієнта заповнення 0,25 → 0,30'); plt.tight_layout(); plt.show()
tm, um = period_avg(ts, us); q = tm > 2.0e-3; z = 1/RN*np.sqrt(LB/CB)/2 + (RLB + RCB)/2*np.sqrt(CB/LB)
os_th = 0.05*UIN/(1 + RLB/RN)*np.exp(-np.pi*z/np.sqrt(1 - z**2))
compare([('найбільше значення u_вих, В', ua.max(), um.max(), 'В'), ('усталене значення, В', 0.3*UIN/(1 + RLB/RN), um[q].mean(), 'В'), ('найбільший струм дроселя (середній)', ia.max(), period_avg(ts, is_)[1].max(), 'А')], 'усереднена', 'перемикальна')
print(f'Коефіцієнт згасання ζ ≈ {z:.3f}; перерегулювання за формулою 2-го порядку {os_th:.2f} В, в усередненій моделі {ua.max() - 0.3*UIN/(1 + RLB/RN):.2f} В')
''')

# ================================================================= 3
nb.md(r'''
---

# Частотна характеристика «керування — вихід» <a class="anchor" id="gvd"></a>

З лінеаризованої схеми вихідна напруга — це $U_{вх}\hat d$, поділена між $r_L+sL$ та $Z=R_н\parallel\left(r_C+\frac{1}{sC}\right)$. Нехтуючи $r_L$ та $r_C$ порівняно з $R_н$, дістанемо

$$\boxed{\,G_{ud}(s)=\frac{\hat u_{вих}}{\hat d}\approx U_{вх}\,\frac{1+\dfrac{s}{\omega_{ESR}}}{1+\dfrac{s}{Q\omega_0}+\dfrac{s^2}{\omega_0^2}}\,}$$

$$\omega_0=\frac{1}{\sqrt{LC}},\qquad \omega_{ESR}=\frac{1}{r_CC},\qquad \frac1Q\approx\frac{1}{R_н}\sqrt{\frac LC}+(r_L+r_C)\sqrt{\frac CL} .$$

- **Подвійний полюс** на $f_0$: після нього модуль спадає на 40 дБ/дек, а фаза в вузькій смузі падає майже на 180°. Що більше $Q$ (мале навантаження), то гостріший резонанс і різкіший стрибок фази.
- **Нуль ESR** на $f_{ESR}=1/(2\pi r_CC)$: послідовний опір конденсатора повертає до +90° фази і зменшує нахил до 20 дБ/дек. Для електролітичного конденсатора (470 мкФ, 50 мОм) це 6,8 кГц, для керамічного (22 мкФ, 3 мОм) — 2,4 МГц, тобто його фактично немає.
- **Коефіцієнт на низьких частотах** дорівнює $U_{вх}$. Коли вхідна напруга подвоюється, подвоюється і підсилення петлі. Щоб цього уникнути, амплітуду пилки роблять пропорційною $U_{вх}$ (пряма корекція за входом, feed-forward).
''')
nb.code(r'''
def Gud(s, Uin=UIN, L=LB, C=CB, R=RN, rL=RLB, rC=RCB):
    """Точна передавальна функція «керування — вихід» понижувального перетворювача (РНС)."""
    Z = 1/(1/R + 1/(rC + 1/(s*C))); return Uin*Z/(Z + rL + s*L)

def bode_axes(title=''):
    fig, ax = plt.subplots(2, 1, figsize=(9.5, 6), sharex=True); ax[0].set_ylabel('модуль, дБ'); ax[1].set_ylabel('фаза, °'); ax[1].set_xlabel('f, Гц'); ax[0].set_title(title); return fig, ax

def bode_plot(ax, f, G, **kw):
    ax[0].semilogx(f, 20*np.log10(abs(G)), **kw); ax[1].semilogx(f, np.degrees(np.unwrap(np.angle(G))), **{**kw, 'label': None})

def gud_demo(R=2.4, C_uF=100, esr_m=20):
    f = np.logspace(1.5, 5, 500); C, rc = C_uF*1e-6, esr_m*1e-3; fig, ax = bode_axes('$G_{ud}(f)$ понижувального перетворювача')
    bode_plot(ax, f, Gud(2j*np.pi*f, R=R, C=C, rC=rc), color=BLUE); f0 = 1/(2*np.pi*np.sqrt(LB*C)); ax[0].axvline(f0, color='gray', ls=':'); ax[0].text(f0*1.05, -35, '$f_0$')
    if rc:
        fz = 1/(2*np.pi*rc*C)
        if fz < 1e5: ax[0].axvline(fz, color=GREEN, ls=':'); ax[0].text(fz*1.05, 45, '$f_{ESR}$', color=GREEN)
    ax[1].axvline(FS/2, color=RED, ls='--', lw=1); ax[1].text(FS/2*0.95, -20, '$f_к/2$', color=RED, ha='right'); ax[0].set_ylim(-50, 65); ax[1].set_ylim(-190, 10); ax[1].set_yticks([-180, -135, -90, -45, 0]); plt.tight_layout(); plt.show()
    print(f'f0 = {f0/1e3:.2f} кГц, |G| на низьких частотах = {20*np.log10(abs(Gud(2j*np.pi*1, R=R, C=C, rC=rc))):.1f} дБ, пік = {20*np.log10(abs(Gud(2j*np.pi*f, R=R, C=C, rC=rc)).max()):.1f} дБ' + (f', f_ESR = {1/(2*np.pi*rc*C)/1e3:.1f} кГц' if rc else ''))
interact(gud_demo, R=widgets.SelectionSlider(options=[1.2, 2.4, 6, 12, 24], value=2.4, description='R_н, Ом'), C_uF=widgets.SelectionSlider(options=[22, 47, 100, 220, 470, 1000], value=100, description='C, мкФ'),
         esr_m=widgets.SelectionSlider(options=[0, 3, 10, 20, 50, 100], value=20, description='r_C, мОм'));
''')
nb.md(r'''
### ⚙️ PySpice: «вимірювання» діаграми Боде <a class="anchor" id="spice-bode"></a>

Перевіримо формулу двома способами. По-перше, малосигнальним аналізом `.ac` усередненої моделі. По-друге, так, як це роблять у лабораторії з аналізатором частотних характеристик: до $D$ **перемикальної** моделі додаємо малу синусоїду ($\pm0{,}02$) і з осцилограми виходу виділяємо складову тієї самої частоти.
''')
nb.code(r'''
def ac_average(f1=50, f2=1e5):
    c = Circuit('averaged AC'); c.SinusoidalVoltageSource('d', 'd', c.gnd, dc_offset=0.25, ac_magnitude=1); power_stage(c, False)
    an = c.simulator().ac(start_frequency=f1, stop_frequency=f2, number_of_points=60, variation='dec'); return np.array(an.frequency).real, np.array(an['out'])

def inject(fm, am=0.02):
    """Відгук перемикальної моделі на d = 0,25 + am·sin(2π·fm·t): комплексний коефіцієнт передачі на частоті fm."""
    k = max(2, int(fm*3e-4)); n = int(np.ceil(2.6e-3*fm))           # n періодів — на згасання перехідного процесу, k — на вимірювання
    c = Circuit('injection'); U0 = 0.25*UIN/(1 + RLB/RN)
    c.SinusoidalVoltageSource('d', 'd', c.gnd, offset=0.25, amplitude=am, frequency=fm); power_stage(c, True, U0=U0, I0=U0/RN)
    an = tran_checked(c, (n + k)/fm, 4e-8); t = np.array(an.time); tt = np.linspace(t[-1] - k/fm, t[-1], 20000, endpoint=False)
    return 2j*np.mean(np.interp(tt, t, np.array(an['out']))*np.exp(-2j*np.pi*fm*tt))/am

fac, gac = ac_average(); fm = np.array([1000, 2000, 5000, 10000, 20000]); gsw = np.array([inject(x) for x in fm])
fig, ax = bode_axes('Формула, усереднена і перемикальна моделі'); f = np.logspace(np.log10(50), 5, 400)
bode_plot(ax, f, Gud(2j*np.pi*f), color=BLUE, lw=4, alpha=0.35, label='формула'); bode_plot(ax, fac, gac, color=RED, lw=1.4, ls='--', label='.ac усередненої моделі')
ax[0].semilogx(fm, 20*np.log10(abs(gsw)), 'o', color=GREEN, label='перемикальна модель'); ph = np.degrees(np.angle(gsw)); ax[1].semilogx(fm, np.where(ph > 20, ph - 360, ph), 'o', color=GREEN)
ax[0].legend(loc='lower left'); ax[1].set_yticks([-180, -135, -90, -45, 0]); plt.tight_layout(); plt.show()
gt = Gud(2j*np.pi*fm); compare([(f'|G_ud| на {x/1e3:g} кГц', abs(a), abs(b), 'В') for x, a, b in zip(fm, gt, gsw)], 'формула', 'перемикальна')
k_ = [np.argmin(abs(fac - x)) for x in (1000, 10000)]; print(f'Усереднена модель (.ac): найбільше відхилення від формули {100*np.max(abs(abs(gac)/abs(Gud(2j*np.pi*fac)) - 1)):.2f} %')
''')

# ================================================================= RHP
nb.md(r'''
---

# Нуль у правій півплощині <a class="anchor" id="rhp"></a>

Для підвищувального перетворювача те саме усереднення ($\overline u_к=(1-d)\overline u_{вих}$, $\overline i_{VD}=(1-d)\overline i_L$) і лінеаризація дають ($D'=1-D$)

$$G_{ud}(s)=\frac{U_{вх}}{D'^2}\cdot\frac{\left(1-\dfrac{s}{\omega_{п}}\right)\left(1+\dfrac{s}{\omega_{ESR}}\right)}{1+\dfrac{sL}{D'^2R_н}+\dfrac{s^2LC}{D'^2}},\qquad \boxed{\,f_{п}=\frac{\omega_п}{2\pi}=\frac{D'^2R_н}{2\pi L}\,}$$

Порівняно з понижувальною схемою є дві відмінності. Частота подвійного полюса $D'/(2\pi\sqrt{LC})$ **залежить від режиму**. А в чисельнику з'явився множник $1-s/\omega_п$ — нуль у **правій півплощині**. Він підвищує модуль, як звичайний нуль, але **зменшує** фазу, як полюс, — найгірше поєднання для стійкості.

**Фізична причина.** Енергія йде до виходу лише тоді, коли ключ закритий. Щоб підняти напругу, регулятор збільшує $D$ — і в першу мить діод проводить **коротший** час, а струм дроселя ще не встиг зрости. Напруга спершу **падає** і лише потім, коли дросель набере струм, зростає. Регулятор, швидший за цей процес, бачить зменшення напруги, ще більше збільшує $D$ — і система розгойдується.

Жоден коректор не скасує такий нуль. Лишається обрати частоту зрізу, у 3–5 разів нижчу за найменше значення $f_п$ (при мінімальній вхідній напрузі та найбільшому навантаженні), або зменшити $L$. Той самий нуль мають інвертувальна схема, SEPIC та зворотноходовий перетворювач у РНС; у режимі переривчастих струмів він зникає з робочого діапазону частот.
''')
nb.code(r'''
Ub, Db, Lr, Cr, Rr = 12.0, 0.6, 470e-6, 47e-6, 20.0          # підвищувальний 12 → 30 В з навмисно великим дроселем
def boost_stage(c, switching):
    c.V('in', 'in', c.gnd, Ub); c.V('il', 'in', 'a', 0); c.L(1, 'a', 'sw', Lr, initial_condition=3.75 - (Ub*Db/(Lr*FS)/2 if switching else 0))
    if switching: c.include(lib('power')); modulator(c); c.S(1, 'sw', c.gnd, 'g', c.gnd, model='SW_10M'); c.D(1, 'sw', 'out', model='D_IDEAL')
    else: c.raw_spice += 'Bs sw 0 V=(1-V(d))*V(out)\nBi 0 out I=(1-V(d))*I(Vil)\n'
    c.C(1, 'out', c.gnd, Cr, initial_condition=30 + (1.5*Db/(FS*Cr)/2 if switching else 0)); c.R('n', 'out', c.gnd, Rr)

def Gboost(s): D1 = 1 - Db; return Ub/D1**2*(1 - s*Lr/(D1**2*Rr))/(1 + s*Lr/(D1**2*Rr) + s**2*Lr*Cr/D1**2)
def boost_step(switching, t1=1e-4):
    c = Circuit('boost step'); c.PulseVoltageSource('d', 'd', c.gnd, initial_value=0.6, pulsed_value=0.65, delay_time=t1, rise_time=1e-7, fall_time=1e-7, pulse_width=1, period=2)
    boost_stage(c, switching); an = tran_checked(c, 8e-4, 4e-8 if switching else 1e-6); return np.array(an.time), np.array(an['out'])
tb, ub = boost_step(True); tba, uba = boost_step(False); tbm, ubm = period_avg(tb, ub)
fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
ax[0].plot(tb*1e6, ub, color='#93c5fd', lw=1, label='перемикальна'); ax[0].plot(tba*1e6, uba, color=RED, label='усереднена'); ax[0].axvline(100, color='gray', ls=':'); ax[0].set_xlabel('t, мкс'); ax[0].set_ylabel('$u_{вих}$, В'); ax[0].legend(loc='upper left'); ax[0].set_title('D: 0,60 → 0,65. Спершу напруга падає!')
f = np.logspace(1.5, 4.7, 500); g = Gboost(2j*np.pi*f); D1 = 1 - Db; fp = D1**2*Rr/(2*np.pi*Lr); g_no = g/(1 - 2j*np.pi*f/(2*np.pi*fp))
ax[1].semilogx(f, np.degrees(np.unwrap(np.angle(g))), color=RED, label='з нулем у правій півплощині'); ax[1].semilogx(f, np.degrees(np.unwrap(np.angle(g_no))), color=GREEN, ls='--', label='якби його не було'); ax[1].axvline(fp, color='gray', ls=':'); ax[1].text(fp*1.08, -40, f'$f_п$ = {fp/1e3:.2f} кГц', color='gray')
ax[1].set_xlabel('f, Гц'); ax[1].set_ylabel('фаза $G_{ud}$, °'); ax[1].set_yticks([-270, -180, -90, 0]); ax[1].legend(loc='lower left', fontsize=9); ax[1].set_title('Фазова характеристика'); plt.tight_layout(); plt.show()
c = Circuit('boost AC'); c.SinusoidalVoltageSource('d', 'd', c.gnd, dc_offset=Db, ac_magnitude=1); boost_stage(c, False); an = c.simulator().ac(start_frequency=100, stop_frequency=1e4, number_of_points=1, variation='dec')
fa, ga = np.array(an.frequency).real, np.array(an['out'])
compare([(f'|G_ud| boost на {x:.0f} Гц', abs(Gboost(2j*np.pi*x)), abs(y), 'В') for x, y in zip(fa, ga)])
compare([('початкова швидкість спаду ΔD·I_L/C', 0.05*3.75/Cr*1e-6, (30 - uba[np.argmin(abs(tba - 1.1e-4))])/10, 'В/мкс'), ('глибина провалу (моделі)', 30 - uba[tba < 3e-4].min(), ubm[(tbm > 6e-5) & (tbm < 9e-5)].mean() - ubm[(tbm > 1e-4) & (tbm < 3.5e-4)].min(), 'В')], 'формула/уср.', 'ngspice')
''')
nb.questions('модулятор, усереднення, передавальні функції', [
    ('Амплітуду пилки збільшили з 1 до 3 В. Як зміниться коефіцієнт петлі?', 'Коефіцієнт модулятора $1/U_п$ зменшиться утричі, тож $|T|$ впаде на 9,5 дБ на всіх частотах, частота зрізу знизиться.'),
    ('Чому усереднена модель не показує пульсацій і чи є це вадою?', 'Усереднення за період прибирає їх за означенням. Для аналізу стійкості й динаміки це перевага: модель лінійна й швидка. Для розрахунку пульсацій, пікових струмів і втрат потрібна перемикальна модель.'),
    ('Електролітичний конденсатор замінили керамічним тієї самої ємності. Що станеться з фазою петлі?', 'Нуль ESR зсунеться далеко вгору за частотою, зникне додаткове підняття фази до +90°. Запас за фазою зменшиться, і потрібен буде коректор з двома нулями (типу III).'),
    ('За яких умов нуль у правій півплощині найнебезпечніший?', 'При найменшому $f_п=D\'^2R_н/(2\\pi L)$: великий $D$ (низька вхідна напруга), мале $R_н$ (найбільше навантаження), велика індуктивність.')])

# ================================================================= 4
nb.md(r'''
---

# Керування за напругою та вибір коректора <a class="anchor" id="voltage-mode"></a>

''' + nb.goals(['Формулювати вимоги до коефіцієнта петлі', 'Обирати тип коректора за виглядом $G_{ud}$', 'Обчислювати номінали коректора типу III і перевіряти запас за фазою']) + r'''
### Яким має бути $T(s)$

1. **Низькі частоти**: якомога більше підсилення. Інтегратор у коректорі дає $|T|\to\infty$ на нульовій частоті, тобто нульову статичну похибку.
2. **Частота зрізу** $f_з$: що вища, то швидша реакція. Але вона обмежена: $f_з\le f_к/10\ldots f_к/5$ і $f_з\le f_п/3$ за наявності нуля в правій півплощині.
3. **Запас за фазою** $\varphi_з=180°+\arg T(f_з)$: 45–70°. Менше 30° — реакція на збурення матиме помітні коливання, 0° — самозбудження.
4. **Високі частоти**: швидкий спад, щоб пульсації частоти комутації не проходили на модулятор.

### Три типи коректорів

| Тип | Полюси / нулі | Найбільше підняття фази | Застосування |
|---|---|---|---|
| I | інтегратор | 0° (фаза −90°) | повільні петлі, коректори коефіцієнта потужності |
| II | інтегратор + нуль + полюс | до +90° | керування за струмом; напругою — якщо $f_{ESR}<f_з$ |
| III | інтегратор + 2 нулі + 2 полюси | до +180° | керування за напругою з подвійним полюсом LC |

Після $f_0$ понижувальний перетворювач має фазу близько −180°, інтегратор додає ще −90°. Щоб отримати $\varphi_з\approx60°$, коректор мусить **підняти** фазу приблизно на 150° — на це здатен лише тип III (якщо не допоможе нуль ESR).
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.0) as d:
        yi = 3.0; xf = 5.2
        d.add(elm.Dot(open=True).at((0, yi)).label('$u_{вих}$', loc='left')); wire(d, (0, yi), (1.0, yi)); d.add(elm.Dot().at((1.0, yi)))
        d.add(elm.Resistor().endpoints((1.0, yi), (4.6, yi)).label('R1', loc='bottom')); wire(d, (4.6, yi), (6.6, yi))
        wire(d, (1.0, yi), (1.0, yi + 1.4)); d.add(elm.Resistor().endpoints((1.0, yi + 1.4), (2.8, yi + 1.4)).label('R3', loc='top')); d.add(elm.Capacitor().endpoints((2.8, yi + 1.4), (4.6, yi + 1.4)).label('C3', loc='top')); wire(d, (4.6, yi + 1.4), (4.6, yi)); d.add(elm.Dot().at((4.6, yi)))
        d.add(elm.Resistor().endpoints((xf, yi), (xf, 0.8)).label('$R_б$', loc='bottom')); d.add(elm.Ground().at((xf, 0.8))); d.add(elm.Dot().at((xf, yi)))
        op = d.add(elm.Opamp().theta(0).at((6.6, yi)).anchor('in1')); wire(d, op.in2, (6.2, op.in2[1]), (6.2, 1.2)); d.add(elm.Dot(open=True).at((6.2, 1.2)).label('$U_{оп}$', loc='bottom'))
        xo = op.out[0] + 0.7; ya, yb2 = yi + 1.4, yi + 2.9; wire(d, op.out, (xo + 1.6, op.out[1])); d.add(elm.Dot().at((xo, op.out[1])))
        wire(d, (5.9, yi), (5.9, yb2)); dots(d, (5.9, yi), (5.9, ya), (xo, ya))
        d.add(elm.Resistor().endpoints((5.9, ya), (7.7, ya)).label('R2', loc='top')); d.add(elm.Capacitor().endpoints((7.7, ya), (xo, ya)).label('C1', loc='top'))
        d.add(elm.Capacitor().endpoints((5.9, yb2), (xo, yb2)).label('C2', loc='top')); wire(d, (xo, yb2), (xo, op.out[1]))
        cp = d.add(elm.Opamp().theta(0).at((xo + 1.6, op.out[1])).anchor('in2')); d.add(elm.Label().at((cp.center[0] + 0.1, cp.center[1] - 1.55)).label('компаратор', fontsize=11)); d.add(elm.Label().at((xo + 0.9, op.out[1] - 0.45)).label('$u_{кер}$'))
        wire(d, cp.in1, (cp.in1[0] - 0.4, cp.in1[1]), (cp.in1[0] - 0.4, cp.in1[1] + 0.9)); d.add(elm.Dot(open=True).at((cp.in1[0] - 0.4, cp.in1[1] + 0.9)).label('пилка, $U_п$', loc='top'))
        wire(d, cp.out, (cp.out[0] + 0.8, cp.out[1])); d.add(elm.Dot(open=True).at((cp.out[0] + 0.8, cp.out[1])).label('до драйвера', loc='bottom', fontsize=11))
''')
nb.md(r'''
*Коректор типу III на операційному підсилювачі та ШІМ-компаратор.* Напруга на інвертувальному вході в усталеному режимі дорівнює $U_{оп}$, тому $R_б=R_1\dfrac{U_{оп}}{U_{вих}-U_{оп}}$. Резистор $R_б$ увімкнений між віртуально сталою напругою і спільним проводом і **не впливає** на змінну складову, тому при такій схемі множник $H$ уже враховано в $G_c$.

Передавальна функція — відношення опорів кола зворотного зв'язку й вхідного кола (знак «мінус» — це сам від'ємний зворотний зв'язок):

$$G_c(s)=\frac{Z_{зз}}{Z_{вх}}=\frac{(1+sR_2C_1)\left[1+s(R_1+R_3)C_3\right]}{sR_1(C_1+C_2)\left(1+sR_2\frac{C_1C_2}{C_1+C_2}\right)(1+sR_3C_3)}.$$

Правило розміщення нулів і полюсів:

- нулі $f_{н1}\approx(0{,}5\ldots0{,}75)f_0$ і $f_{н2}\approx f_0$ компенсують подвійний полюс;
- полюс $f_{п1}=f_{ESR}$ компенсує нуль ESR (якщо $f_{ESR}$ вища за $f_к/2$, полюс зазвичай переносять на $f_к/2$; у прикладі 1 $f_{ESR}\approx80$ кГц менша за $f_к$, тож його залишено на $f_{ESR}$, а вище ніж $0{,}8f_к$ програма полюс не ставить);
- полюс $f_{п2}\approx f_к/2$ пригнічує пульсації;
- підсилення обирають так, щоб $|T(f_з)|=1$.

### Приклад 1. Розрахунок коректора типу III

Базовий перетворювач: $U_{вх}=48$ В, $U_{вих}=12$ В, $L=68$ мкГн, $C=100$ мкФ, $r_C=20$ мОм, $f_к=100$ кГц, $U_п=2$ В, $U_{оп}=2{,}5$ В. Потрібна частота зрізу $f_з=10$ кГц.
''')
nb.code(r'''
UP, UREF = 2.0, 2.5
def type3(fc, kz=1.0, fp2=FS/2, R1=10e3):
    """Номінали коректора типу III для частоти зрізу fc; kz зсуває обидва нулі вгору за частотою."""
    w = lambda f: 2*np.pi*f; fz1, fz2, fp1 = 0.6*F0*kz, F0*kz, min(FESR, 0.8*FS)
    s = 1j*w(fc); shape = (1 + s/w(fz1))*(1 + s/w(fz2))/(s*(1 + s/w(fp1))*(1 + s/w(fp2)))
    wi = UP/abs(shape*Gud(s))                                     # інтегральний коефіцієнт із умови |T(fc)| = 1
    Cs = 1/(wi*R1); C2 = Cs*fz1/fp2; C1 = Cs - C2
    C3 = (1/w(fz2) - 1/w(fp1))/R1
    return dict(R1=R1, R2=1/(w(fz1)*C1), R3=1/(w(fp1)*C3), C1=C1, C2=C2, C3=C3)

def Gc(s, k):
    """Передавальна функція коректора за номіналами."""
    return 1/(s*k['C2'] + 1/(k['R2'] + 1/(s*k['C1'])))*(1/k['R1'] + 1/(k['R3'] + 1/(s*k['C3'])))

def margins(k):
    f = np.logspace(1.5, 5.2, 6000); s = 2j*np.pi*f; T = Gc(s, k)*Gud(s)/UP; i = np.where((abs(T[:-1]) > 1) & (abs(T[1:]) <= 1))[0][-1]
    return f[i], 180 + np.degrees(np.unwrap(np.angle(T)))[i]

# Крок 1. Характерні частоти
print(f'1) f0 = {F0/1e3:.2f} кГц, f_ESR = {FESR/1e3:.1f} кГц')
# Крок 2. Що дає силова частина з модулятором на 10 кГц
g10 = Gud(2j*np.pi*10e3)/UP; print(f'2) |G_ud/U_п| на 10 кГц = {abs(g10):.3f} ({20*np.log10(abs(g10)):.1f} дБ), фаза {np.degrees(np.angle(g10)):.0f}° → коректор має підсилити у {1/abs(g10):.2f} раза')
# Крок 3. Номінали
K3 = type3(10e3); print('3) ' + ', '.join(f'{n} = {v/1e3:.2f} кОм' if n[0] == 'R' else f'{n} = {v*1e9:.2f} нФ' for n, v in K3.items()) + f', Rб = {10*UREF/(UOUT - UREF):.2f} кОм')
# Крок 4. Перевірка
fc_, pm_ = margins(K3); print(f'4) частота зрізу {fc_/1e3:.2f} кГц, запас за фазою {pm_:.0f}°')
''', hidden=False)
nb.md(r'''
Фактично номінали округлюють до стандартного ряду й перевіряють запас ще раз — невеликі відхилення на нього майже не впливають.

### 🔬 Коректор типу III <a class="anchor" id="demo-type3"></a>

Повзунок $k_z$ зсуває обидва нулі коректора: при $k_z=1$ вони стоять, як у прикладі. Зсуньте їх угору до 4–6 — підняття фази на $f_з$ зменшиться, і реакція на стрибок навантаження (праворуч, усереднена модель в ngspice) стане коливальною.
''')
nb.code(r'''
def closed_loop(k, switching, dI=2.5, t1=0.3e-3, t_end=1.2e-3):
    """Замкнена система: силова частина + коректор типу III на підсилювачі (10^4, 10 МГц) + модулятор; стрибок струму навантаження dI."""
    D = UOUT*(1 + RLB/RN)/UIN; uc = D*UP; c = Circuit('closed loop'); power_stage(c, switching, ctl='c', Up=UP)
    c.raw_spice += f'Ist out 0 PULSE(0 {dI} {t1} 1u 1u 1 2)\n'
    c.R(11, 'out', 'fb', k['R1']); c.R(13, 'out', 'm', k['R3']); c.C(13, 'm', 'fb', k['C3'], initial_condition=UOUT - UREF); c.R('b', 'fb', c.gnd, k['R1']*UREF/(UOUT - UREF))
    c.R(12, 'fb', 'z', k['R2']); c.C(11, 'z', 'c', k['C1'], initial_condition=UREF - uc); c.C(12, 'fb', 'c', k['C2'], initial_condition=UREF - uc)
    c.raw_spice += f'Bea 0 ea I=1e-3*({UREF}-V(fb))\nBo c 0 V=min(max(V(ea),0),{0.9*UP})\n'; c.R('ea', 'ea', c.gnd, 1e7); c.C('ea', 'ea', c.gnd, 16e-12, initial_condition=uc)
    an = tran_checked(c, t_end, 4e-8 if switching else 1e-6); A = np.array; return A(an.time), A(an['out']), A(an.branches['vil'])

def type3_demo(fc_k=10.0, kz=1.0):
    k = type3(fc_k*1e3, kz); f = np.logspace(2, 5, 500); s = 2j*np.pi*f; T = Gc(s, k)*Gud(s)/UP; f1_, pm = margins(k)
    fig = plt.figure(figsize=(13, 5.4)); a0 = fig.add_subplot(2, 2, 1); a1 = fig.add_subplot(2, 2, 3, sharex=a0); a2 = fig.add_subplot(1, 2, 2)
    for y, col, lab in [(Gud(s)/UP, BLUE, '$G_{ud}/U_п$'), (Gc(s, k), ORANGE, '$G_c$'), (T, RED, 'T')]:
        a0.semilogx(f, 20*np.log10(abs(y)), color=col, label=lab); a1.semilogx(f, np.degrees(np.unwrap(np.angle(y))), color=col)
    a0.axhline(0, color='k', lw=0.8); a0.set_ylim(-60, 75); a0.set_ylabel('дБ'); a0.legend(loc='upper right', ncol=3, fontsize=9); a1.set_yticks([-270, -180, -90, 0, 90]); a1.axhline(-180, color='k', lw=0.8); a1.set_ylabel('фаза, °'); a1.set_xlabel('f, Гц')
    for a in (a0, a1): a.axvline(f1_, color='gray', ls=':')
    t, u, i = closed_loop(k, False); a2.plot(t*1e3, u, color=BLUE); a2.set_xlabel('t, мс'); a2.set_ylabel('$u_{вих}$, В'); a2.set_title(f'Струм навантаження 5 → 7,5 А; $\\varphi_з$ = {pm:.0f}°'); plt.tight_layout(); plt.show()
    print(f'f_з = {f1_/1e3:.1f} кГц, запас за фазою {pm:.0f}°, провал {12 - u.min():.2f} В, перерегулювання {max(u.max() - 12, 0):.2f} В')
interact(type3_demo, fc_k=widgets.SelectionSlider(options=[3, 5, 7, 10, 15, 20], value=10, description='f_з, кГц', continuous_update=False),
         kz=widgets.SelectionSlider(options=[0.5, 1, 1.5, 2, 3, 4, 6], value=1, description='k_z', continuous_update=False));
''')
nb.md(r'''
### ⚙️ PySpice: стрибок навантаження у замкненій системі <a class="anchor" id="spice-step"></a>

Тепер найсуворіша перевірка: повна **перемикальна** модель із ключами, модулятором і підсилювачем похибки, номінали якої щойно розраховано. Струм навантаження стрибком зростає на 2,5 А (з 5 до 7,5 А). Для порівняння — та сама схема без зворотного зв'язку.

Оцінити провал напруги можна без моделювання. До того, як петля відреагує (час порядку $1/(2\pi f_з)$), різницю струмів дає конденсатор:

$$\Delta U_{вих}\lesssim\frac{\Delta I_н}{2\pi f_зC}, \qquad \text{але не менше ніж } r_C\Delta I_н .$$
''')
nb.code(r'''
t_s, u_s, i_s = closed_loop(K3, True); t_a, u_a, i_a = closed_loop(K3, False)
c = Circuit('open loop'); D_ = UOUT*(1 + RLB/RN)/UIN; c.V('d', 'd', c.gnd, D_); power_stage(c, False); c.raw_spice += 'Ist out 0 PULSE(0 2.5 0.3m 1u 1u 1 2)\n'; an = tran_checked(c, 1.2e-3, 1e-6); t_o, u_o = np.array(an.time), np.array(an['out'])
fig, ax = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True)
ax[0].plot(t_o*1e3, u_o, color='gray', ls='--', label='без зворотного зв\'язку'); ax[0].plot(t_s*1e3, u_s, color='#93c5fd', lw=3.5, label='перемикальна модель'); ax[0].plot(t_a*1e3, u_a, color=RED, lw=1.2, label='усереднена модель')
ax[0].set_ylabel('$u_{вих}$, В'); ax[0].legend(loc='lower right', fontsize=9); ax[0].set_ylim(9.6, 13.2); ax[0].set_title('Стрибок навантаження 5 → 7,5 А, $f_з$ = 10 кГц'); ax[0].margins(x=0)
ax[1].plot(t_s*1e3, i_s, color='#93c5fd', lw=1.2, label='перемикальна'); ax[1].plot(t_a*1e3, i_a, color=RED, label='усереднена'); ax[1].set_ylabel('$i_L$, А'); ax[1].set_xlabel('t, мс'); ax[1].legend(loc='lower right', fontsize=9); plt.tight_layout(); plt.show()
t_m, u_m = period_avg(t_s, u_s)
dip = lambda fz_, sw: 12 - period_avg(*closed_loop(type3(fz_), sw)[:2])[1].min()          # провал ковзного середнього
rows = [(f'провал напруги, f_з = {fz_/1e3:.0f} кГц', dip(fz_, False), dip(fz_, True), 'В') for fz_ in (5e3, 10e3, 15e3)]
compare(rows, 'усереднена', 'перемикальна')
print('Оцінка ΔI/(2π·f_з·C): ' + ', '.join(f'{x:.0f} кГц — {2.5/(2*np.pi*x*1e3*CB):.2f} В' for x in (5, 10, 15)) + f'; без зворотного зв\'язку провал {12 - u_o.min():.2f} В')
print(f'Усталена напруга після стрибка: {u_m[t_m > 1.1e-3].mean():.3f} В (похибку усунув інтегратор)')
''')
nb.md(r'''
Усереднена модель відтворює перемикальну тим точніше, чим повільніша петля: при $f_з=5$ кГц різниця менша за 1 %, а при 15 кГц (майже $f_к/7$) сягає 10–12 %. Причина в тому, що модулятор реагує на збурення не миттєво, а лише в момент чергового вимикання ключа, та ще й «бачить» пульсації напруги. Проста оцінка $\Delta I_н/(2\pi f_зC)$ дає провал із запасом.
''')
nb.md(nb.box('mistake', 'стійка модель — нестійкий пристрій', r'''
Коректор розраховують для номінального режиму, а реальний перетворювач працює в діапазоні режимів. $U_{вх}$ змінює підсилення петлі, навантаження — добротність, температура й старіння — ESR (у електролітичного конденсатора на морозі він зростає в рази). Перевіряйте запас за фазою в **усіх кутах** діапазону. Не забувайте і про вхідний фільтр (Лекція 5): його вихідний опір має бути значно меншим за вхідний опір замкненого перетворювача $U_{вх}^2/P$, інакше він змінить $G_{ud}$ і може зробити систему нестійкою.
'''))

# ================================================================= 5
nb.md(r'''
---

# Керування за струмом <a class="anchor" id="current-mode"></a>

Інший підхід — додати швидкий **внутрішній** контур, який керує струмом дроселя, а напругу регулювати повільнішим зовнішнім контуром. Найпоширеніший варіант — керування за **піковим** струмом:

1. тактовий імпульс вмикає ключ на початку кожного періоду;
2. струм ключа вимірюють на резисторі $R_ш$ або трансформатором струму;
3. коли він досягає рівня $u_{кер}/R_ш$, заданого підсилювачем похибки, компаратор вимикає ключ.
''')
nb.code(r'''
if SCHEMDRAW_AVAILABLE:
    with schemdraw.Drawing(fontsize=12, unit=2.0) as d:
        y = 5.4; xk = 5.6
        d.add(EMF().endpoints((-1.2, 2.2), (-1.2, y)).label('$U_{вх}$', loc='top', ofst=0.15)); d.add(elm.Ground().theta(0).at((-1.2, 2.2)))
        d.add(elm.Resistor().endpoints((0.4, y), (2.4, y)).label('$R_ш$', loc='top')); wire(d, (-1.2, y), (0.4, y)); dots(d, (0.2, y))
        q = d.add(MosfetD().theta(90).at((2.6, y)).anchor('drain')); wire(d, (2.4, y), q.drain); wire(d, q.source, (xk + 0.4, y)); d.add(elm.Label().at((q.gate[0] + 0.0, y + 1.1)).label('VT1'))
        d.add(elm.Diode().theta(0).endpoints((xk, 2.9), (xk, y)).label('VD1', loc='bottom', ofst=0.15)); d.add(elm.Ground().at((xk, 2.9))); d.add(elm.Dot().at((xk, y)))
        d.add(elm.Inductor().endpoints((xk + 0.4, y), (xk + 2.8, y)).label('L1', loc='top', ofst=0.2)); wire(d, (xk + 2.8, y), (xk + 5.0, y)); d.add(elm.Capacitor().endpoints((xk + 3.4, y), (xk + 3.4, 2.9)).label('C', loc='bottom')); d.add(elm.Ground().at((xk + 3.4, 2.9)))
        d.add(elm.Resistor().endpoints((xk + 5.0, y), (xk + 5.0, 2.9)).label('$R_н$', loc='bottom')); d.add(elm.Ground().at((xk + 5.0, 2.9))); dots(d, (xk + 3.4, y), (xk + 5.0, y))
        def box(x, yy, w, h, text, col='k'):
            d.add(elm.Rect(corner1=(0, 0), corner2=(w, h)).theta(0).at((x, yy)).color(col)); d.add(elm.Label().theta(0).at((x + w/2, yy + h/2 - 0.12)).label(text, fontsize=11))
        gx = q.gate[0]; box(gx - 1.2, 1.7, 2.4, 1.1, 'RS-тригер', BLUE); wire(d, (gx, 2.8), q.gate)                         # тригер під затвором
        box(gx + 2.2, -0.4, 2.6, 1.1, 'Компаратор', BLUE); box(gx + 6.4, -0.4, 2.6, 1.1, 'Коректор', GREEN)
        d.add(elm.Arrow().endpoints((gx + 6.4, 0.15), (gx + 4.8, 0.15)).label('$u_{кер}$', loc='bottom')); wire(d, (gx + 2.2, 0.15), (gx + 0.6, 0.15)); d.add(elm.Arrow().endpoints((gx + 0.6, 0.15), (gx + 0.6, 1.7))); d.add(elm.Label().at((gx + 0.95, 1.2)).label('R', fontsize=11))
        d.add(elm.Arrow().endpoints((gx - 0.6, 0.5), (gx - 0.6, 1.7))); d.add(elm.Label().at((gx - 0.9, 1.2)).label('S', fontsize=11)); d.add(elm.Label().at((gx - 0.6, 0.05)).label('такт $f_к$', fontsize=11))
        xw = gx + 9.9; wire(d, (xk + 5.0, y), (xw, y), (xw, 0.15)); d.add(elm.Arrow().endpoints((xw, 0.15), (gx + 9.0, 0.15)))
        wire(d, (0.2, y), (0.2, -1.2), (gx + 3.5, -1.2)); d.add(elm.Arrow().endpoints((gx + 3.5, -1.2), (gx + 3.5, -0.4))); d.add(elm.Label().theta(0).at((5.0, -1.8)).label('сигнал струму (спад напруги на $R_ш$) + пилка компенсації', fontsize=11))
''')
nb.md(r'''
**Переваги.** Дросель поводиться як кероване джерело струму, тому в діапазоні частот нижче від $f_к/2$ подвійний полюс зникає, і лишається один полюс вихідного кола:

$$\frac{\hat u_{вих}}{\hat u_{кер}}\approx\frac{R_н}{R_ш}\cdot\frac{1+sr_CC}{1+s(R_н+r_C)C} .$$

Для корекції досить простішого **типу II**. Крім того, струм ключа обмежується в кожному періоді автоматично; кілька перетворювачів легко ділять струм порівну; зміна $U_{вх}$ одразу змінює нахил струму, тобто вплив входу пригнічується без участі повільної петлі. **Недоліки** — чутливість сигналу струму до завад у момент вмикання (його «засліплюють» на 100–200 нс) і субгармонічна нестійкість.

### Субгармонічна нестійкість

Нехай $m_1$ — швидкість наростання струму дроселя, $m_2$ — модуль швидкості спаду. В усталеному режимі $m_1D=m_2(1-D)$. Нехай на початку періоду струм відхилився на $\Delta i_0$. Пікове значення задано, тому ключ вимкнеться раніше на $\Delta t=\Delta i_0/m_1$. Після цього струм спадатиме довше на той самий час, і наприкінці періоду відхилення дорівнюватиме

$$\Delta i_1=-\frac{m_2}{m_1}\Delta i_0=-\frac{D}{1-D}\Delta i_0 .$$

При $D<0{,}5$ відхилення згасає, при $D>0{,}5$ — **зростає** і змінює знак кожного періоду: виникають коливання з частотою $f_к/2$.

**Компенсація нахилу.** До сигналу струму додають пилку зі швидкістю $m_к$ (або віднімають її від $u_{кер}$). Тоді поріг спадає з часом, і

$$\boxed{\,\frac{\Delta i_1}{\Delta i_0}=-\frac{m_2-m_к}{m_1+m_к}\,}$$

Система стійка для будь-якого $D<1$, якщо $m_к\ge m_2/2$. При $m_к=m_2$ відхилення зникає за один період. Надмірна компенсація повертає систему до керування за напругою і зменшує точність обмеження струму.
''')
nb.md(r'''
### 🔬 Субгармонічна нестійкість <a class="anchor" id="demo-slope"></a>

Модель розраховує струм дроселя період за періодом; перша точка зміщена на 0,2 А від усталеного значення. Спробуйте $D=0{,}4$ і $D=0{,}6$ без компенсації, а потім збільшуйте $m_к/m_2$.
''')
nb.code(r'''
def cm_wave(D, mk_rel, n=14, L=68e-6, Uo=12.0, d0=0.2, Iv=4.0):
    """Точки струму дроселя (t у періодах, i) при керуванні за піковим струмом; повертає також відношення відхилень."""
    T = 1/FS; m1 = Uo/D*(1 - D)/L*T; m2 = Uo/L*T; mk = mk_rel*m2; Ic = Iv + m1*D + mk*D                  # швидкості — у А за період
    i, pts, val = Iv + d0, [(0, Iv + d0)], [d0]
    for k in range(n):
        dk = np.clip((Ic - i)/(m1 + mk), 0, 1); pk = i + m1*dk; i = pk - m2*(1 - dk); pts += [(k + dk, pk), (k + 1, i)]; val.append(i - Iv)
    return np.array(pts), np.array(val), (Ic, mk)

def slope_demo(D=0.6, mk_rel=0.0):
    p, v, (Ic, mk) = cm_wave(D, mk_rel); p0 = cm_wave(D, mk_rel, d0=0.0)[0]; fig, ax = plt.subplots(figsize=(10.5, 4.3))
    ax.plot(p0[:, 0]*10, p0[:, 1], color='gray', ls='--', lw=1.2, label='усталений режим'); ax.plot(p[:, 0]*10, p[:, 1], color=RED, label='зі збуренням 0,2 А')
    for k in range(14): ax.plot([k*10, (k + 1)*10], [Ic, Ic - mk], color=BLUE, lw=1.2, label='поріг вимикання' if k == 0 else None)
    lo, hi = min(p[:, 1].min(), p0[:, 1].min()), max(p[:, 1].max(), Ic); ax.set_ylim(lo - 0.1*(hi - lo), hi + 0.3*(hi - lo)); ax.set_xlabel('t, мкс'); ax.set_ylabel('$i_L$, А'); ax.legend(loc='upper right', ncol=3, fontsize=9); r = -(1 - mk_rel)/((1 - D)/D + mk_rel)
    ax.set_title(f'D = {D:.2f}, $m_к/m_2$ = {mk_rel:.2f}: ' + ('стійко' if abs(r) < 1 else 'НЕСТІЙКО')); ax.margins(x=0); plt.tight_layout(); plt.show()
    print(f'Відношення сусідніх відхилень: формула {r:+.3f}, розрахунок {v[1]/v[0]:+.3f}; відхилення через 5 періодів {v[5]:+.3f} А')
interact(slope_demo, D=widgets.FloatSlider(value=0.6, min=0.2, max=0.8, step=0.05, description='D'), mk_rel=widgets.FloatSlider(value=0, min=0, max=1, step=0.1, description='m_к/m₂'));
''')

# ================================================================= 6
nb.md(r'''
---

# Цифрове керування <a class="anchor" id="digital"></a>

У сучасних перетворювачах коректор часто реалізує мікроконтролер: АЦП вимірює напругу раз на період, програма обчислює різницеве рівняння, а таймер формує ШІМ. Це дає гнучкість — зміну коефіцієнтів у русі, зв'язок, діагностику, складні алгоритми для ККП та інверторів. Найпростіший цифровий регулятор, ПІ:

$$e[n]=U_{оп}-u[n],\qquad y[n]=y[n-1]+K_i e[n],\qquad D[n]=K_pe[n]+y[n] .$$

З'являються й нові обмеження.

**Затримка.** Виміряне в поточному періоді впливає на ключ лише в наступному. Разом із ШІМ (оновлення раз на період) еквівалентна затримка $T_з\approx1{,}5T_к$. Вона не змінює модуля, але вносить фазовий зсув

$$\Delta\varphi=-360°\cdot f_з\,T_з .$$

При $f_к=100$ кГц і $f_з=10$ кГц це $-54°$: запас 66° з Прикладу 1 перетворився б на 12°. Тому в цифрових системах $f_з$ знижують до $f_к/20\ldots f_к/10$ або прискорюють вимірювання й обчислення.

**Роздільна здатність ШІМ.** Таймер з тактовою частотою $f_т$ має $N=f_т/f_к$ рівнів, тож найменша зміна напруги понижувального перетворювача $\Delta U=U_{вх}f_к/f_т$. При 100 МГц і 100 кГц маємо 1000 рівнів (≈10 біт) і крок 48 мВ для $U_{вх}=48$ В.

**Граничні цикли.** Якщо крок ШІМ грубіший за крок АЦП (перерахований до виходу), жодне значення $D$ не потрапляє в «нульову» зону похибки. Регулятор нескінченно перестрибує між сусідніми рівнями. Правило: роздільна здатність ШІМ має бути **кращою**, ніж АЦП. Її підвищують таймерами високої роздільної здатності та чергуванням сусідніх значень (dithering).
''')
nb.code(r'''
def digital_limits():
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.2)); x = np.linspace(0.01, 0.2, 100)
    for Td, col, lab in [(0, 'k', 'аналоговий'), (0.5, GREEN, '$T_з$ = 0,5 $T_к$'), (1.0, BLUE, '$T_з$ = $T_к$'), (1.5, RED, '$T_з$ = 1,5 $T_к$')]: ax[0].plot(x, 66 - 360*x*Td, color=col, label=lab)
    ax[0].axhspan(-45, 30, color=RED, alpha=0.08); ax[0].text(0.012, -20, 'недостатній запас', color=RED); ax[0].set_ylim(-45, 90); ax[0].set_xlabel('$f_з/f_к$'); ax[0].set_ylabel('запас за фазою, °'); ax[0].set_title('Втрата фази через затримку (початково 66°)'); ax[0].legend(loc='upper right', ncol=2, fontsize=9)
    f = np.logspace(4, 6.3, 200)
    for ft, col in [(100e6, RED), (400e6, BLUE), (5e9, GREEN)]: ax[1].loglog(f/1e3, UIN*f/ft*1e3, color=col, label=f'$f_т$ = {ft/1e6:g} МГц')
    ax[1].axhline(12*0.005*1e3, color='gray', ls=':'); ax[1].text(11, 12*0.005*1e3*1.15, '0,5 % від 12 В', color='gray'); ax[1].set_xlabel('$f_к$, кГц'); ax[1].set_ylabel('крок $U_{вих}$, мВ'); ax[1].set_title('Крок напруги через роздільну здатність ШІМ ($U_{вх}$ = 48 В)'); ax[1].legend(loc='lower right', fontsize=9)
    plt.tight_layout(); plt.show()
digital_limits()
''')

# ================================================================= 7
nb.md(r'''
---

# М'який пуск і захисти <a class="anchor" id="protection"></a>

У момент увімкнення вихідний конденсатор розряджений. Регулятор бачить величезну похибку, встановлює найбільше $D$, і дросель разом із конденсатором отримує стрибок напруги. Амплітуда струму при стрибку $DU_{вх}$ без навантаження —

$$I_{max}\approx\frac{DU_{вх}}{\sqrt{L/C}},$$

тобто для базового перетворювача $12/0{,}825=14{,}5$ А навіть при номінальному $D$, а вихідна напруга перевищує номінальну. **М'який пуск** — плавне підвищення опорної напруги (або $D$) протягом $t_{п}$ = 1–20 мс. Тоді конденсатор заряджає лише невеликий струм $I_C=CU_{вих}/t_п$.
''')
nb.code(r'''
def startup(t_ramp):
    """Пуск перемикальної моделі з діодом з нульових початкових умов; D зростає до 0,25 за час t_ramp."""
    c = Circuit('startup'); c.include(lib('power')); c.raw_spice += f'Vd d 0 PULSE(0 0.25 0 {t_ramp} 1u 1 2)\n'; c.V('in', 'in', c.gnd, UIN); modulator(c)
    c.S(1, 'in', 'sw', 'g', c.gnd, model='SW_10M'); c.D(1, c.gnd, 'sw', model='D_IDEAL'); c.V('il', 'sw', 'a', 0); c.L(1, 'a', 'b', LB, initial_condition=0); c.R('l', 'b', 'out', RLB)
    c.R('esr', 'out', 'cx', RCB); c.C(1, 'cx', c.gnd, CB, initial_condition=0); c.R('n', 'out', c.gnd, RN)
    an = tran_checked(c, 3e-3, 5e-8); return np.array(an.time), np.array(an['out']), np.array(an.branches['vil'])
fig, ax = plt.subplots(2, 1, figsize=(10, 5), sharex=True); pk = {}
for tr, col, lab in [(1e-6, RED, 'без м\'якого пуску'), (2e-3, GREEN, 'м\'який пуск 2 мс')]:
    t, u, i = startup(tr); pk[tr] = (period_avg(t, i)[1].max(), period_avg(t, u)[1].max()); ax[0].plot(t*1e3, u, color=col, label=lab); ax[1].plot(t*1e3, i, color=col, lw=1)
ax[0].set_ylabel('$u_{вих}$, В'); ax[0].legend(loc='lower right'); ax[1].set_ylabel('$i_L$, А'); ax[1].set_xlabel('t, мс'); ax[0].margins(x=0); plt.tight_layout(); plt.show()
from scipy import signal
den = [LB*CB*(1 + RCB/RN), LB/RN + CB*(RCB + RLB*(1 + RCB/RN)), 1 + RLB/RN]; ts_, y_i = signal.step(([CB*(1 + RCB/RN)*12, 12/RN], den), T=np.linspace(0, 3e-3, 4000)); _, y_u = signal.step(([12*RCB*CB, 12], den), T=ts_)
compare([('пуск стрибком: найбільший струм', y_i.max(), pk[1e-6][0], 'А'), ('пуск стрибком: найбільша напруга', y_u.max(), pk[1e-6][1], 'В'), ('м\'який пуск: найбільший струм', 12/RN + CB*12/2e-3, pk[2e-3][0], 'А')])
''')
nb.md(r'''
Контролер перетворювача поєднує регулювання з набором захистів:

| Захист | Що контролює | Дія |
|---|---|---|
| Обмеження струму в кожному періоді (OCP) | пік струму ключа | негайно вимикає ключ до кінця періоду |
| Захист від короткого замикання | перевантаження протягом кількох періодів | пауза й повторний м'який пуск (hiccup) |
| Захист від перенапруги (OVP) | $u_{вих}$ незалежним компаратором | вимикає ключі або замикає вихід |
| Блокування при низькій напрузі (UVLO) | живлення контролера та $U_{вх}$ | забороняє роботу з недостатньою напругою затвора |
| Тепловий захист (OTP) | температуру кристала | вимкнення з гістерезисом |
| Обмеження $D_{max}$ | коефіцієнт заповнення | запобігає роботі за максимумом характеристики boost (Лекція 6) та насиченню трансформатора (Лекція 8) |

Захисти мають бути **незалежними** від основної петлі: якщо обірветься дільник зворотного зв'язку, регулятор сам відкриє ключ на максимум, і врятувати навантаження зможе лише окремий канал OVP. У цифрових системах швидкі захисти будують на апаратних компараторах, а не на програмі.
''')
nb.md(nb.box('practice', 'насичення інтегратора', r'''
Під час пуску або обмеження струму петля розімкнена, але інтегратор коректора продовжує накопичувати похибку. Коли режим відновлюється, він довго «розряджається», і вихідна напруга перевищує задану. Тому інтегратор зупиняють або скидають, щойно $D$ чи струм досягли межі (anti-windup). В аналогових мікросхемах вихід підсилювача похибки утримують на рівні напруги м'якого пуску.
'''))
nb.questions('коректори, керування за струмом, цифрове керування', [
    ('Чому для понижувального перетворювача з керамічним конденсатором недостатньо коректора типу II?', 'Вище $f_0$ силова частина має фазу близько −180°, інтегратор — ще −90°. Тип II піднімає фазу щонайбільше на 90°, і запас виявляється близьким до нуля. Нулів має бути два (тип III).'),
    ('Частоту зрізу підвищили вдвічі. Як зміниться провал напруги при стрибку навантаження?', 'Приблизно вдвічі зменшиться, доки його визначає ємність: $\\Delta U\\approx\\Delta I/(2\\pi f_зC)$. Меншим за $r_C\\Delta I$ він стати не може.'),
    ('За якого $D$ керування за піковим струмом без компенсації нахилу стає нестійким і яка частота коливань?', 'При $D>0{,}5$; відхилення змінює знак щоперіоду, тому частота коливань дорівнює $f_к/2$.'),
    ('Чому керування за струмом спрощує корекцію зовнішньої петлі?', 'Внутрішній контур перетворює дросель на кероване джерело струму; в передавальній функції замість подвійного LC-полюса лишається один полюс $1/(R_нC)$ і нуль ESR.'),
    ('Мікроконтролер має таймер 72 МГц, $f_к=300$ кГц, $U_{вх}=12$ В. Чи можна отримати крок вихідної напруги 10 мВ?', 'Ні: 240 рівнів дають крок $12/240=50$ мВ. Потрібен таймер високої роздільної здатності, нижча $f_к$ або чергування сусідніх значень.')])
nb.problems('керування перетворювачами', [
    (r'Понижувальний перетворювач: $U_{вх}=24$ В, $L=22$ мкГн, $C=220$ мкФ, $r_C=15$ мОм, $U_п=3$ В. Знайдіть $f_0$, $f_{ESR}$ та добуток коефіцієнтів силової частини і модулятора на низьких частотах у децибелах.',
     r'$f_0=1/(2\pi\sqrt{22\cdot10^{-6}\cdot220\cdot10^{-6}})=2{,}29$ кГц; $f_{ESR}=1/(2\pi\cdot0{,}015\cdot220\cdot10^{-6})=48{,}2$ кГц; $U_{вх}/U_п=8$, тобто 18,1 дБ.'),
    (r'Підвищувальний перетворювач 12 → 48 В має $L=22$ мкГн і навантаження 24 Ом. Знайдіть частоту нуля в правій півплощині та допустиму частоту зрізу. Як вона зміниться, якщо $U_{вх}$ знизиться до 9 В?',
     r'$D\prime=12/48=0{,}25$; $f_п=D\prime^2R_н/(2\pi L)=0{,}0625\cdot24/(2\pi\cdot22\cdot10^{-6})=10{,}9$ кГц, отже $f_з\le f_п/3\approx3{,}6$ кГц. При 9 В $D\prime=0{,}1875$, $f_п=6{,}1$ кГц, $f_з\le2{,}0$ кГц — розрахунок ведуть для цього випадку.'),
    (r'Понижувальний перетворювач 24 → 15 В з $L=33$ мкГн керується за піковим струмом. Чи потрібна компенсація нахилу? Знайдіть найменшу швидкість пилки $m_к=m_2/2$ і відношення сусідніх відхилень при ній.',
     r'$D=0{,}625>0{,}5$ — потрібна. $m_1=(24-15)/33=0{,}273$ А/мкс, $m_2=15/33=0{,}455$ А/мкс; без компенсації відношення $-m_2/m_1=-1{,}67$. При $m_к=m_2/2=0{,}227$ А/мкс: $-(0{,}455-0{,}227)/(0{,}273+0{,}227)=-0{,}455$ — відхилення згасає.'),
    (r'Аналогова петля має $f_з=20$ кГц і запас за фазою 60° при $f_к=200$ кГц. Її переносять у мікроконтролер із затримкою $1{,}5T_к$. Яким стане запас? До якої частоти треба знизити $f_з$, щоб втрата фази не перевищувала 15°?',
     r'$T_з=1{,}5/200\cdot10^{-3}=7{,}5$ мкс; $\Delta\varphi=-360\cdot20\cdot10^3\cdot7{,}5\cdot10^{-6}=-54°$, залишиться 6° — система майже самозбуджується. Для 15°: $f_з=15/(360\cdot7{,}5\cdot10^{-6})=5{,}6$ кГц.')])

nb.finish('керування перетворювачами', r'''
1. Зворотний зв'язок послаблює дію збурень у $1+T$ разів; $T=G_c\cdot\frac{1}{U_п}\cdot G_{ud}\cdot H$. ШІМ-модулятор дає $D=u_{кер}/U_п$.
2. Усереднення за період перетворює перетворювач на лінійну (після лінеаризації) систему. Модель точна до $f_к/10\ldots f_к/5$.
3. Понижувальна схема: $G_{ud}=U_{вх}\dfrac{1+s/\omega_{ESR}}{1+s/(Q\omega_0)+s^2/\omega_0^2}$ — подвійний полюс $f_0=1/(2\pi\sqrt{LC})$ і нуль $f_{ESR}=1/(2\pi r_CC)$.
4. Підвищувальна та інвертувальна схеми в РНС мають нуль у правій півплощині; для підвищувальної $f_п=\dfrac{(1-D)^2R_н}{2\pi L}$. Він обмежує частоту зрізу: $f_з\le f_п/3$.
5. Коректор типу III: інтегратор, два нулі біля $f_0$, полюси на $f_{ESR}$ і $f_к/2$. Мета — $f_з\approx f_к/10$ і запас за фазою 45–70°. Провал напруги при стрибку струму $\lesssim\Delta I/(2\pi f_зC)$.
6. Керування за піковим струмом усуває подвійний полюс і обмежує струм у кожному періоді; при $D>0{,}5$ потрібна компенсація нахилу $m_к\ge m_2/2$.
7. Цифрова система втрачає фазу через затримку ($-360°f_зT_з$) і має скінченний крок $\Delta U=U_{вх}f_к/f_т$.
8. М'який пуск обмежує струм заряду до $CU_{вих}/t_п$; захисти мають бути незалежними від основної петлі.

**Далі:** Лекція 8 додає до цих схем трансформатор — гальванічну розв'язку між входом і виходом.
''')
nb.save()
