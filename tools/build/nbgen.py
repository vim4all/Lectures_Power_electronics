"""Генератор конспектів лекцій (структура як у Lectures_Basics_of_radio_electronics_in_Ukrainian)."""
import os, re, json, base64, sys, textwrap
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell
from urllib.parse import quote

SCRATCH = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(SCRATCH))          # корінь репозиторію (tools/build/ → ../..)

LECTURES = [
    ('01', 'Вступ_до_силової_електроніки', 'Вступ до силової електроніки'),
    ('02', 'Силові_ключі_та_втрати', 'Силові напівпровідникові ключі та втрати в них'),
    ('03', 'Дроселі_трансформатори_конденсатори', 'Дроселі, трансформатори та конденсатори в перетворювачах'),
    ('04', 'Лінійні_стабілізатори', 'Лінійні стабілізатори напруги та LDO'),
    ('05', 'Понижувальний_перетворювач', 'Понижувальний перетворювач (buck)'),
    ('06', 'Підвищувальні_та_інвертувальні_перетворювачі', 'Підвищувальний, інвертувальний, Ćuk та SEPIC перетворювачі'),
    ('07', 'Керування_перетворювачами', 'ШІМ та керування перетворювачами зі зворотним зв\'язком'),
    ('08', 'Ізольовані_перетворювачі', 'Перетворювачі з гальванічною розв\'язкою'),
    ('09', 'Резонансні_перетворювачі', 'М\'яка комутація. Квазірезонансні та резонансні перетворювачі'),
    ('10', 'Некеровані_випрямлячі', 'Некеровані випрямлячі та згладжувальні фільтри'),
    ('11', 'Активні_випрямлячі_та_ККП', 'Керовані та активні випрямлячі. Корекція коефіцієнта потужності'),
    ('12', 'Інвертори_напруги_та_струму', 'Однофазні інвертори напруги та струму'),
    ('13', 'Трифазні_та_багаторівневі_інвертори', 'Трифазні та багаторівневі інвертори. Векторна ШІМ'),
    ('14', 'Перетворювачі_змінної_напруги', 'Перетворювачі змінної напруги у змінну'),
    ('15', 'Проєктування_перетворювача', 'Проєктування силового перетворювача'),
]
LABS = [
    ('1', 'Неізольовані_перетворювачі', 'Дослідження неізольованих перетворювачів постійної напруги'),
    ('2', 'Ізольовані_перетворювачі', 'Дослідження перетворювачів з гальванічною розв\'язкою'),
    ('3', 'Випрямлячі', 'Дослідження випрямлячів і корекції коефіцієнта потужності'),
    ('4', 'Інвертори', 'Дослідження інверторів напруги'),
]
N_LECT = len(LECTURES)


def fname(num):
    for n, f, t in LABS:
        if n == num:
            return f'Лб{n}_{f}.ipynb'
    for n, f, t in LECTURES:
        if n == num:
            return f'Лекція_{n}_{f}.ipynb'
    raise KeyError(num)


def title(num):
    return dict((n, t) for n, f, t in LECTURES + LABS)[num]


def launch_line(name):
    """Binder and Colab buttons that open this notebook (in the contents cell, which the PDF leaves out)."""
    q = quote(name)
    return ('▶️ **Запустити онлайн** (у браузері, без встановлення): '
            f'[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath={q}) '
            f'[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/{q})')


HIDE = {"jupyter": {"source_hidden": True}, "tags": ["hide-input"]}


class NB:
    def __init__(self, num):
        self.num = num
        self.cells = []

    # ---------- базові комірки ----------
    def md(self, text):
        self.cells.append(new_markdown_cell(textwrap.dedent(text).strip('\n')))

    def code(self, src, hidden=True):
        c = new_code_cell(textwrap.dedent(src).strip('\n'))
        if hidden:
            c.metadata.update(json.loads(json.dumps(HIDE)))
        self.cells.append(c)

    # ---------- шапка / зміст / налаштування ----------
    def header(self, topics):
        lis = '\n'.join(f'  <li>{t}</li>' for t in topics)
        self.md(f'''
---

<table style="width:100%">
  <tr>
    <th>
        <div style="text-align: center; background-color: #f0f0f0; padding: 20px; border-radius: 10px;">
<p style="text-align: center;"> Конспект лекцій з дисципліни: </p>
<p style="text-align: center;"><b><h2>«Основи силової електроніки»</h2></b></p>
<p style="text-align: center;"><b><h3>Лекція {int(self.num)}. {title(self.num)}</h3></b></p>
<p style="text-align: center;"> Національний університет «Чернігівська політехніка»</p>
<hr/>
<p style="text-align: center;"><b>Питання лекції:</b></p>
<ul style="text-align: left;">
{lis}
</ul>
</div>
    </th>
    <th>
<div style="text-align: center; background-color: #f0f0f0; padding: 20px; border-radius: 10px;">
<p style="text-align: center;"> <b>Викладач:</b> </p>
<p style="text-align: center;"> Доктор філософії</p>
<p style="text-align: center;"> Пахалюк Богдан Петрович</p>
<hr/>
<p style="text-align: center; font-size: 0.9em;">Лекція {int(self.num)} з {N_LECT}</p>
</div>
    </th>
  </tr>
</table>

---
''')

    def toc(self, items):
        """items: list of (level, text, anchor)"""
        lines = []
        for lvl, text, anc in items:
            lines.append('    ' * lvl + f'* [{text}](#{anc})')
        body = '\n'.join(lines)
        self.md(f'''
---

<p style="text-align: center;"><b>Зміст</b></p>

{body}

> 💡 Код демонстрацій та інтерактивних графіків **згорнуто**, щоб не відволікати від матеріалу. Щоб переглянути його, натисніть на «⋯» (або на смужку ліворуч від комірки). Для роботи інтерактивних елементів виконайте всі комірки: *Run → Run All Cells*. Позначка 🔬 — інтерактивне моделювання (повзунки), ⚙️ — моделювання схеми в **PySpice/ngspice**.

{launch_line(fname(self.num))}

---
''')

    def setup(self, extra=''):
        self.md('''
**Підключення бібліотек.** NumPy/Matplotlib — чисельні розрахунки та графіки, ipywidgets — інтерактивні повзунки, PySpice + ngspice — схемотехнічне моделювання, schemdraw — побудова схем з умовними позначеннями за ДСТУ/IEC. SPICE-моделі реальних приладів зібрано в теці `models/`. Цю комірку потрібно виконати першою; у Google Colab вона спершу встановлює ngspice і бібліотеки та завантажує моделі (близько хвилини).
''')
        self.code(SETUP + ('\n' + textwrap.dedent(extra).strip('\n') if extra else ''), hidden=False)

    # ---------- оформлення блоків ----------
    def section(self, text, anchor, level=2):
        return f'{"#" * level} {text} <a class="anchor" id="{anchor}"></a>'

    def goals(self, items, title_='🎯 Мета вивчення розділу'):
        li = '\n'.join(f'> - {x}' for x in items)
        return f'''### {title_}

<div style="background-color: #eef2ff; padding: 16px 18px; border-radius: 10px; border-left: 4px solid #4f46e5; box-shadow: 0 1px 3px rgba(0,0,0,0.08);">

> Після вивчення цього розділу студент повинен вміти:
{li}

</div>
'''

    def concepts(self, rows):
        r = '\n'.join(f'| **{a}** | {b} |' for a, b in rows)
        return f'''
### 📖 Ключові поняття

| Поняття | Визначення |
|---------|-----------|
{r}
'''

    @staticmethod
    def box(kind, title_, text):
        styles = {
            'fact': ('💡 Цікаво знати', '#eff6ff', '#2563eb'),
            'mistake': ('⚠️ Типова помилка', '#fef2f2', '#dc2626'),
            'practice': ('⚡ Практичне застосування', '#fffbeb', '#f59e0b'),
            'summary': ('📌 Підсумок', '#f0fdf4', '#16a34a'),
            'note': ('📝 Зверніть увагу', '#f8fafc', '#64748b'),
        }
        head, bg, bd = styles[kind]
        if title_:
            head = f'{head}: {title_}'
        return f'''
---

### {head}

<div style="background-color: {bg}; padding: 16px 18px; border-radius: 10px; border-left: 4px solid {bd}; box-shadow: 0 1px 3px rgba(0,0,0,0.08);">

{textwrap.dedent(text).strip()}

</div>
'''

    def questions(self, title_, qa):
        out = [f'\n---\n\n### ✅ Питання для самоперевірки: {title_}\n']
        for i, (q, a) in enumerate(qa, 1):
            out.append(f'''<details style="margin: 10px 0; padding: 10px 14px; background: #ecfdf5; border-radius: 8px; border-left: 3px solid #0d9488;">
<summary style="cursor: pointer; font-weight: 600; color: #0f766e;"><b>Питання {i}.</b> {q}</summary>

> **Відповідь:** {a}

</details>
''')
        self.md('\n'.join(out))

    def problems(self, title_, items):
        out = [f'\n---\n\n### 📝 Задачі для самостійного розв\'язання: {title_}\n']
        for i, (task, sol) in enumerate(items, 1):
            out.append(f'''
<div style="background-color: #fff1f2; padding: 12px 18px; border-radius: 10px; border-left: 4px solid #e11d48; box-shadow: 0 1px 3px rgba(0,0,0,0.08); margin: 10px 0;">

**Задача {i}.** {task}

</div>

<details style="margin: 10px 0; padding: 10px 14px; background: #ecfdf5; border-radius: 8px; border-left: 3px solid #0d9488;">
<summary style="cursor: pointer; font-weight: 600; color: #0f766e;">Відповідь і розв'язання</summary>

> {sol}

</details>
''')
        self.md('\n'.join(out))

    def finish(self, summary_title, summary_text, refs_extra=()):
        self.md(f'''
---

## 📌 Підсумок лекції {int(self.num)}: {summary_title} <a class="anchor" id="summary"></a>

<div style="background-color: #f0fdf4; padding: 24px 18px; border-radius: 10px; border-left: 4px solid #16a34a; box-shadow: 0 1px 3px rgba(0,0,0,0.08);">

{textwrap.dedent(summary_text).strip()}

</div>
''')
        extra = ''.join(f'\n{i}. {r}' for i, r in enumerate(refs_extra, 6))
        self.md(f'''
---

## 📚 Рекомендована література та ресурси <a class="anchor" id="references"></a>

**Основна література**

1. Erickson R. W., Maksimović D. Fundamentals of Power Electronics. — 3rd ed. — Springer, 2020.
2. Mohan N., Undeland T. M., Robbins W. P. Power Electronics: Converters, Applications, and Design. — 3rd ed. — Wiley, 2003.
3. Kazimierczuk M. K. Pulse-Width Modulated DC-DC Power Converters. — 2nd ed. — Wiley, 2015.

**Додаткова література**

4. Rashid M. H. (ed.) Power Electronics Handbook. — 4th ed. — Butterworth-Heinemann, 2018.
5. Baliga B. J. Fundamentals of Power Semiconductor Devices. — 2nd ed. — Springer, 2019.{extra}

**Програмні інструменти, що використовуються в конспекті**

- [PySpice](https://pyspice.fabrice-salvaire.fr/) + [ngspice](https://ngspice.sourceforge.io/) — схемотехнічне моделювання (навчальні SPICE-моделі — у теці `models/`)
- [SchemDraw](https://schemdraw.readthedocs.io/) — побудова електричних схем
- [NumPy](https://numpy.org/doc/) / [SciPy](https://docs.scipy.org/doc/scipy/) / [Matplotlib](https://matplotlib.org/) — чисельні розрахунки та графіки
- [ipywidgets](https://ipywidgets.readthedocs.io/) — інтерактивні елементи керування
''')
        self.footer()

    def footer(self):
        """Navigation footer. The links sit in a <div> with blank lines around them: Markdown inside a
        <p> line is not parsed by Jupyter/GitHub and would show up as raw [..](..) text."""
        prev_ = f'{int(self.num) - 1:02d}'
        next_ = f'{int(self.num) + 1:02d}'
        parts = []
        if int(self.num) > 1:
            parts.append(f'⬅️ [Лекція {int(prev_)}. {title(prev_)}]({fname(prev_)})')
        if int(self.num) < N_LECT:
            parts.append(f'[Лекція {int(next_)}. {title(next_)}]({fname(next_)}) ➡️')
        nav = ' &nbsp;|&nbsp; '.join(parts)
        self.md(f'''
---

<div align="center">

{nav}

📖 [Глосарій термінів](Глосарій.md) &nbsp;·&nbsp; [Зміст курсу](README.md)

</div>

*Конспект підготовлено: Пахалюк Богдан Петрович, НУ «Чернігівська політехніка»*
''')

    # ---------- збереження / виконання ----------
    def save(self, execute=True):
        nb = new_notebook(cells=self.cells)
        nb.metadata = {
            'kernelspec': {'display_name': 'Python 3 (ipykernel)', 'language': 'python', 'name': 'python3'},
            'language_info': {'name': 'python', 'version': '3.12.3'},
        }
        path = os.path.join(REPO, fname(self.num))
        nbformat.write(nb, path)
        if execute:
            return run(path)
        return path


class Lab(NB):
    """Лабораторна робота: та сама картка, зміст і нижня навігація, що й у лекціях."""
    def header(self, goals):
        super().header(goals)
        c = self.cells[-1]
        c.source = (c.source.replace('Конспект лекцій з дисципліни:', 'Лабораторна робота з дисципліни:')
                    .replace(f'Лекція {int(self.num)}. ', f'Лабораторна робота {int(self.num)}. ')
                    .replace('Питання лекції:', 'Мета роботи:')
                    .replace(f'Лекція {int(self.num)} з {N_LECT}', f'Лабораторна робота {int(self.num)} з {len(LABS)}'))

    def conclusions(self):
        self.md("""
---

## Висновки <a class="anchor" id="conclusions"></a>

*(заповнюється студентом)*
""")

    def footer(self):
        n = int(self.num); parts = []
        if n > 1:
            parts.append(f'⬅️ [Лабораторна робота {n-1}. {title(str(n-1))}]({fname(str(n-1))})')
        if n < len(LABS):
            parts.append(f'[Лабораторна робота {n+1}. {title(str(n+1))}]({fname(str(n+1))}) ➡️')
        nav = ' &nbsp;|&nbsp; '.join(parts)
        self.md(f"""
---

<div align="center">

{nav}

📖 [Глосарій термінів](Глосарій.md) &nbsp;·&nbsp; [Зміст курсу](README.md)

</div>

*Лабораторну роботу підготовлено: Пахалюк Богдан Петрович, НУ «Чернігівська політехніка»*
""")


def run(path):
    from nbclient import NotebookClient
    from nbclient.exceptions import CellTimeoutError
    for attempt in range(3):          # nbclient зрідка «губить» відповідь ядра після комірки з віджетом — повторюємо
        nb = nbformat.read(path, as_version=4)
        client = NotebookClient(nb, timeout=90, kernel_name='python3',
                                resources={'metadata': {'path': REPO}}, store_widget_state=True,
                                record_timing=False)   # no per-cell timestamps in the saved notebook
        try:
            client.execute(); break
        except CellTimeoutError:
            print(f'  timeout, attempt {attempt + 1} — retry')
    else:
        raise RuntimeError('notebook execution kept timing out')
    # помилки всередині віджетів
    problems = []
    state = nb.metadata.get('widgets', {}).get('application/vnd.jupyter.widget-state+json', {}).get('state', {})
    for mid, m in state.items():
        for out in m.get('state', {}).get('outputs', []):
            if out.get('output_type') == 'error':
                problems.append(f"{out['ename']}: {out['evalue']}")
            if out.get('output_type') == 'stream' and out.get('name') == 'stderr':
                problems.append('stderr: ' + out.get('text', '')[:300])
    for i, c in enumerate(nb.cells):
        if c.cell_type == 'code':
            for o in c.get('outputs', []):
                if o.get('output_type') == 'stream' and o.get('name') == 'stderr':
                    problems.append(f'cell {i} stderr: ' + o.get('text', '')[:300])
    nbformat.write(nb, path)
    dump_images(path)
    if problems:
        print('PROBLEMS:', *problems, sep='\n  ')
    return path


def dump_images(path):
    """Зберігає всі PNG-виходи (включно з виходами віджетів) для візуальної перевірки."""
    nb = nbformat.read(path, as_version=4)
    num = os.path.basename(path).split('_')[0] + '_' + os.path.basename(path).split('_')[1][:12]
    outdir = os.path.join(SCRATCH, 'imgs', num)
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        os.remove(os.path.join(outdir, f))
    k = 0
    state = nb.metadata.get('widgets', {}).get('application/vnd.jupyter.widget-state+json', {}).get('state', {})
    for i, c in enumerate(nb.cells):
        if c.cell_type != 'code':
            continue
        outs = list(c.get('outputs', []))
        # outputs inside widgets referenced by this cell
        for o in c.get('outputs', []):
            mid = o.get('data', {}).get('application/vnd.jupyter.widget-view+json', {}).get('model_id')
            stack = [mid] if mid else []
            while stack:
                m = stack.pop()
                st = state.get(m, {}).get('state', {})
                outs += st.get('outputs', [])
                stack += [ch.replace('IPY_MODEL_', '') for ch in st.get('children', [])]
        for j, o in enumerate(outs):
            data = o.get('data', {})
            if 'image/png' in data:
                fn = os.path.join(outdir, f'c{i:02d}_{j}.png')
                with open(fn, 'wb') as fh:
                    fh.write(base64.b64decode(data['image/png']))
                k += 1
    print(f'{os.path.basename(path)}: {k} images -> {outdir}')


SETUP = r'''
import sys, os
if 'google.colab' in sys.modules and not os.path.isdir('models'):   # Google Colab: ngspice, бібліотеки та SPICE-моделі (~1 хв)
    !apt-get -qq install -y ngspice libngspice0-dev > /dev/null
    %pip install -q PySpice==1.5 schemdraw==0.23
    !git clone -q --depth 1 https://github.com/vim4all/Lectures_Power_electronics.git /content/PowerEl
    %cd /content/PowerEl

import warnings
warnings.filterwarnings('ignore', message='Unable to import Axes3D')
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from ipywidgets import interact, interactive, fixed, HBox, VBox, Output
import ipywidgets as widgets
from IPython.display import display, HTML, Markdown
%matplotlib inline
try:                                     # схеми й графіки — лише PNG (менший розмір зошитів)
    get_ipython().display_formatter.formatters['image/svg+xml'].enabled = False
except Exception:
    pass

import PySpice.Logging.Logging as Logging
logger = Logging.setup_logging(logging_level='ERROR')
from PySpice.Spice.Netlist import Circuit
from PySpice.Unit import *

# ngspice ≥ 41 пише в stderr інформаційні повідомлення (напр. "Using SPARSE 1.3 as Direct Linear Solver"),
# які PySpice 1.5 вважає помилкою симуляції. Сприймаємо як помилку лише рядки, що містять "error".
from PySpice.Spice.NgSpice import Shared as _ngspice_shared
_orig_send_char = _ngspice_shared.NgSpiceShared._send_char
def _send_char(message_c, ngspice_id, user_data):
    message = _ngspice_shared.ffi_string_utf8(message_c)
    prefix, _, content = message.partition(' ')
    if prefix == 'stderr' and 'error' not in content.lower() and 'init file' not in content:
        self = _ngspice_shared.ffi.from_handle(user_data)
        self._stderr.append(content)
        return self.send_char(message, ngspice_id)
    return _orig_send_char(message_c, ngspice_id, user_data)
_ngspice_shared.NgSpiceShared._send_char = staticmethod(_send_char)

MODELS = 'models'   # тека з SPICE-моделями реальних приладів
def lib(name):
    """Шлях до бібліотеки моделей: lib('diodes') -> models/diodes.lib"""
    return f'{MODELS}/{name}.lib'

try:
    import schemdraw
    import schemdraw.elements as elm
    SCHEMDRAW_AVAILABLE = True
except ImportError:
    SCHEMDRAW_AVAILABLE = False
    print('schemdraw не встановлено (pip install schemdraw)')

plt.rcParams.update({
    'figure.figsize': (8, 4), 'axes.grid': True, 'grid.alpha': 0.3,
    'axes.labelsize': 12, 'axes.titlesize': 13, 'lines.linewidth': 2,
    'font.size': 11,
})

if SCHEMDRAW_AVAILABLE:
    # Умовні позначення за ДСТУ/IEC: резистор — прямокутник, джерело ЕРС — коло зі стрілкою
    from schemdraw.segments import Segment
    elm.style(elm.STYLE_IEC)

    class EMF(elm.Source):
        """Джерело ЕРС: стрілка всередині кола вказує напрямок дії ЕРС."""
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.segments.append(Segment([(.2, 0), (.8, 0)], arrow='->', arrowwidth=.16, arrowlength=.25))

    class CurrentSource(elm.Source):
        """Джерело струму: подвійна стрілка вказує напрямок струму."""
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.segments.append(Segment([(.15, 0), (.85, 0)], arrow='->', arrowwidth=.16, arrowlength=.2))
            self.segments.append(Segment([(.15, 0), (.62, 0)], arrow='->', arrowwidth=.16, arrowlength=.2))

    class SourceSinH(elm.Source):
        """Джерело змінної напруги для горизонтального розміщення: синусоїда всередині кола залишається горизонтальною."""
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            ph = np.linspace(-np.pi, np.pi, 41)
            self.segments.append(Segment(list(zip(0.5 + ph/np.pi*0.3, 0.18*np.sin(ph)))))

    class Mosfet(elm.Element):
        """МДН-транзистор за ДСТУ: затвор ліворуч, стік угорі, витік унизу, підкладка з'єднана з витоком.
        depletion=False — індукований канал (лінія каналу з трьох відрізків), True — вбудований (суцільна).
        Стрілка підкладки: до каналу для n-типу, від каналу — для p-типу. Виводи: gate, drain, source."""
        def __init__(self, ptype=False, depletion=False, **kwargs):
            super().__init__(**kwargs)
            xg, xc, xo = 0.7, 0.9, 1.5
            self.segments.append(Segment([(0, 0), (xg, 0)]))                       # вивід затвора
            self.segments.append(Segment([(xg, -0.55), (xg, 0.55)]))               # затвор
            if depletion:
                self.segments.append(Segment([(xc, -0.65), (xc, 0.65)]))
            else:
                for y0 in (0.35, -0.15, -0.65):
                    self.segments.append(Segment([(xc, y0), (xc, y0 + 0.3)]))
            self.segments.append(Segment([(xc, 0.5), (xo, 0.5), (xo, 1.1)]))       # стік
            self.segments.append(Segment([(xc, -0.5), (xo, -0.5), (xo, -1.1)]))    # витік
            self.segments.append(Segment([(xo, 0), (xo, -0.5)]))                   # підкладка — до витоку
            path = [(xc + 0.05, 0), (xo, 0)] if ptype else [(xo, 0), (xc + 0.05, 0)]
            self.segments.append(Segment(path, arrow='->', arrowwidth=.2, arrowlength=.25))
            self.anchors.update(gate=(0, 0), drain=(xo, 1.1), source=(xo, -1.1), center=(xc, 0))
            self.params['drop'] = (xo, -1.1)

    class MosfetD(Mosfet):
        """n-МДН ключ із внутрішнім діодом (анод — витік, катод — стік). Виводи: gate, drain, source."""
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            x = 2.05
            self.segments.append(Segment([(1.5, 0.8), (x, 0.8), (x, 0.2)]))
            self.segments.append(Segment([(1.5, -0.8), (x, -0.8), (x, -0.2)]))
            self.segments.append(Segment([(x - .2, .2), (x + .2, .2)]))
            self.segments.append(Segment([(x - .2, -.2), (x + .2, -.2), (x, .2), (x - .2, -.2)]))

    class Igbt(elm.Element):
        """IGBT (n-канальний) за IEC 60617. Виводи: gate, collector, emitter."""
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.segments.append(Segment([(0, 0), (0.7, 0)]))
            self.segments.append(Segment([(0.7, -0.5), (0.7, 0.5)]))
            self.segments.append(Segment([(0.9, -0.6), (0.9, 0.6)]))
            self.segments.append(Segment([(0.9, 0.25), (1.5, 0.65), (1.5, 1.1)]))
            self.segments.append(Segment([(0.9, -0.25), (1.5, -0.65)], arrow='->', arrowwidth=.2, arrowlength=.25))
            self.segments.append(Segment([(1.5, -0.65), (1.5, -1.1)]))
            self.anchors.update(gate=(0, 0), collector=(1.5, 1.1), emitter=(1.5, -1.1), center=(0.9, 0))
            self.params['drop'] = (1.5, -1.1)

# ---------- допоміжні функції для моделювання перетворювачів ----------
def tran_checked(circuit, end_time, step_time, max_time=None, start_time=0, uic=True):
    """Перехідний аналіз ngspice з перевіркою, що розрахунок дійшов до кінця (uic — старт із заданих початкових умов)."""
    sim = circuit.simulator(temperature=27, nominal_temperature=27)
    sim.options('METHOD=GEAR', reltol=2e-3, abstol=1e-7, vntol=1e-4, itl4=100)
    an = sim.transient(end_time=end_time, step_time=step_time, start_time=start_time,
                       max_time=max_time or step_time, use_initial_condition=uic)
    t = np.array(an.time)
    if t[-1] < 0.999*end_time:
        raise RuntimeError(f'ngspice зупинився на t = {t[-1]:.3g} с — розрахунок не збігся')
    return an

def pwm(c, name, node, D, f, phase=0.0, amp=1.0, tr=None):
    """Джерело керівних імпульсів 0/amp між node і землею: коефіцієнт заповнення D, частота f, зсув phase (частка періоду)."""
    T = 1/f; tr = tr or T/500
    # ширина на рівні 50 % дорівнює D·T
    c.PulseVoltageSource(name, node, c.gnd, initial_value=0, pulsed_value=amp, delay_time=phase*T,
                         rise_time=tr, fall_time=tr, pulse_width=max(D*T - tr, tr/10), period=T)

def tail(an_t, T, n=1):
    """Маска останніх n періодів T (усталений режим)."""
    return an_t >= an_t[-1] - n*T*(1 + 1e-9)

def avg(t, x):
    """Середнє значення (крок часу ngspice нерівномірний, тому інтегруємо)."""
    return np.trapezoid(x, t)/(t[-1] - t[0])

def rms(t, x):
    """Діюче (середньоквадратичне) значення."""
    return np.sqrt(np.trapezoid(np.asarray(x)**2, t)/(t[-1] - t[0]))

def harmonics(t, x, f1, n=50):
    """Амплітуди гармонік 0…n основної частоти f1 на цілому числі періодів (з інтерполяцією на рівномірну сітку)."""
    k = max(1, int(round((t[-1] - t[0])*f1 - 1e-6))); tt = np.linspace(t[-1] - k/f1, t[-1], 8192*k, endpoint=False)
    X = np.fft.rfft(np.interp(tt, t, x))/len(tt); A = 2*np.abs(X); A[0] /= 2
    return A[::k][:n + 1]

def thd(A):
    """Коефіцієнт гармонік THD за амплітудами A[1], A[2], …"""
    return np.sqrt(np.sum(A[2:]**2))/A[1]
'''
