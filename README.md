<div align="center">

# ⚡ Основи силової електроніки

**Інтерактивний конспект лекцій і лабораторні роботи українською мовою**

Національний університет «Чернігівська політехніка»

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics)
[![PDF](https://img.shields.io/badge/PDF-завантажити-B31B1B?logo=adobeacrobatreader&logoColor=white)](https://github.com/vim4all/Lectures_Power_electronics/releases/latest)
[![Відеолекції](https://img.shields.io/badge/Відеолекції-15-FF0000?logo=youtube&logoColor=white)](https://vim4all.github.io/video/power/)
[![Check notebooks](https://github.com/vim4all/Lectures_Power_electronics/actions/workflows/notebooks.yml/badge.svg)](https://github.com/vim4all/Lectures_Power_electronics/actions/workflows/notebooks.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-notebooks-F37626?logo=jupyter&logoColor=white)
![PySpice](https://img.shields.io/badge/PySpice-ngspice-2E7D32)
![Мова](https://img.shields.io/badge/мова-українська-FFD500?labelColor=0057B7)

</div>

---

> [!NOTE]
> **🇬🇧 In English: Fundamentals of Power Electronics.** 15 interactive lectures and 4 lab works in Jupyter notebooks, taught in Ukrainian at Chernihiv Polytechnic National University by Bohdan Pakhaliuk, PhD.
>
> **Topics:** power switches and losses, inductors, transformers and capacitors, linear regulators, buck, boost and SEPIC converters, control, isolated and resonant converters, rectifiers and PFC, inverters, multilevel and matrix converters, converter design.
>
> **Inside:** derivations with worked examples, schematics drawn with SchemDraw, interactive plots, and SPICE simulation in PySpice + ngspice compared with the formulas. The notebooks are free to reuse under [CC BY 4.0](LICENSE).
>
> **Video:** [15 video lectures](https://vim4all.github.io/video/power/) in Ukrainian, with chapters.

**Викладач:** Пахалюк Богдан Петрович, доктор філософії

**Дисципліна:** Основи силової електроніки (15 лекцій, 4 лабораторні роботи)

**Мова викладання:** українська

## ✨ Що всередині

Кожна лекція — окремий Jupyter-зошит, який можна відкрити й виконати незалежно від інших.

- 🎬 **[Відеолекції](https://vim4all.github.io/video/power/)**: 15 відео з розділами, посилання є і в таблиці змісту нижче
- 📖 **Теорія** з виведенням формул, схемами заміщення для кожного стану ключів і розв'язаними прикладами
- 🔌 **Схеми**, побудовані кодом у [SchemDraw](https://schemdraw.readthedocs.io/) з умовними позначеннями за ДСТУ
- 🔬 **Інтерактивні графіки**: змінюйте параметри повзунками й одразу бачте результат
- ⚙️ **Моделювання** перетворювачів у [PySpice](https://pyspice.fabrice-salvaire.fr/) + [ngspice](https://ngspice.sourceforge.io/) з числовим порівнянням «формула — моделювання»; навчальні SPICE-моделі ключів і діодів — у теці `models/`
- 🧪 **Лабораторні роботи**: 20 варіантів, розрахунок перетворювача, його модель і порівняння результатів
- ✅ **Питання для самоперевірки** та 📝 **задачі** для самостійного розв'язання в кожному розділі
- 📖 **[Глосарій](Глосарій.md)**: українсько-англійський словник термінів і відповідність позначень у конспекті та в документації (datasheets)
- 📥 **PDF-версії** лекцій і лабораторних робіт для читання без Jupyter і друку

## 📥 Завантажити PDF

Готові PDF-версії не зберігаються в репозиторії: вони публікуються як файли [релізу](../../releases/latest). Інтерактивні графіки в PDF показано для значень параметрів за замовчуванням (значення підписано під графіком).

- 📘 [Усі лекції одним файлом (PDF)](../../releases/latest/download/Lectures_all.pdf)
- 📖 [Глосарій (PDF)](../../releases/latest/download/Glossary.pdf)

| Лекції | | | | Лабораторні роботи |
|:---:|:---:|:---:|:---:|:---:|
| [Лекція 1](../../releases/latest/download/Lecture_01.pdf) | [Лекція 2](../../releases/latest/download/Lecture_02.pdf) | [Лекція 3](../../releases/latest/download/Lecture_03.pdf) | [Лекція 4](../../releases/latest/download/Lecture_04.pdf) | [Лаб. 1](../../releases/latest/download/Lab_1.pdf) |
| [Лекція 5](../../releases/latest/download/Lecture_05.pdf) | [Лекція 6](../../releases/latest/download/Lecture_06.pdf) | [Лекція 7](../../releases/latest/download/Lecture_07.pdf) | [Лекція 8](../../releases/latest/download/Lecture_08.pdf) | [Лаб. 2](../../releases/latest/download/Lab_2.pdf) |
| [Лекція 9](../../releases/latest/download/Lecture_09.pdf) | [Лекція 10](../../releases/latest/download/Lecture_10.pdf) | [Лекція 11](../../releases/latest/download/Lecture_11.pdf) | [Лекція 12](../../releases/latest/download/Lecture_12.pdf) | [Лаб. 3](../../releases/latest/download/Lab_3.pdf) |
| [Лекція 13](../../releases/latest/download/Lecture_13.pdf) | [Лекція 14](../../releases/latest/download/Lecture_14.pdf) | [Лекція 15](../../releases/latest/download/Lecture_15.pdf) |  | [Лаб. 4](../../releases/latest/download/Lab_4.pdf) |

Посилання завжди ведуть на файли з останнього релізу.

## 🗺️ Карта курсу

```mermaid
flowchart LR
    subgraph P1["Основи та елементи"]
        direction TB
        L01["01 Вступ"] --> L02["02 Ключі та втрати"] --> L03["03 Дроселі, трансформатори, конденсатори"] --> L04["04 Лінійні стабілізатори"]
    end
    subgraph P2["Перетворювачі постійної напруги"]
        direction TB
        L05["05 Buck"] --> L06["06 Boost, SEPIC, Ćuk"] --> L07["07 Керування"] --> L08["08 Ізольовані"] --> L09["09 Резонансні"]
    end
    subgraph P3["Випрямлячі"]
        direction TB
        L10["10 Випрямлячі"] --> L11["11 Активні випрямлячі, ККП"]
    end
    subgraph P4["Інвертори та перетворювачі змінної напруги"]
        direction TB
        L12["12 Однофазні інвертори"] --> L13["13 Трифазні, багаторівневі"] --> L14["14 AC-AC"]
    end
    subgraph P5["Проєктування"]
        direction TB
        L15["15 Проєктування"]
    end
    P1 --> P2 --> P5
    P1 --> P3 --> P4 --> P5
```

## 📚 Зміст

> Натисніть назву теми, щоб переглянути її на GitHub, або ▶️, щоб запустити в Binder чи Google Colab (без встановлення, у браузері).

### Частина 1 · основи та елементи

| № | Тема | Ключові питання | Binder | Colab | Відео |
|:---:|---|---|:---:|:---:|:---:|
| **01** | [Вступ до силової електроніки](Лекція_01_Вступ_до_силової_електроніки.ipynb) | призначення, ККД, класифікація, діючі значення, коефіцієнт потужності, гармоніки | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_01_%D0%92%D1%81%D1%82%D1%83%D0%BF_%D0%B4%D0%BE_%D1%81%D0%B8%D0%BB%D0%BE%D0%B2%D0%BE%D1%97_%D0%B5%D0%BB%D0%B5%D0%BA%D1%82%D1%80%D0%BE%D0%BD%D1%96%D0%BA%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_01_%D0%92%D1%81%D1%82%D1%83%D0%BF_%D0%B4%D0%BE_%D1%81%D0%B8%D0%BB%D0%BE%D0%B2%D0%BE%D1%97_%D0%B5%D0%BB%D0%B5%D0%BA%D1%82%D1%80%D0%BE%D0%BD%D1%96%D0%BA%D0%B8.ipynb) | [🎬](https://vim4all.github.io/video/power/01/) |
| **02** | [Силові напівпровідникові ключі та втрати в них](Лекція_02_Силові_ключі_та_втрати.ipynb) | діод, МДН-транзистор, IGBT, SiC і GaN, втрати, драйвери, снабери | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_02_%D0%A1%D0%B8%D0%BB%D0%BE%D0%B2%D1%96_%D0%BA%D0%BB%D1%8E%D1%87%D1%96_%D1%82%D0%B0_%D0%B2%D1%82%D1%80%D0%B0%D1%82%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_02_%D0%A1%D0%B8%D0%BB%D0%BE%D0%B2%D1%96_%D0%BA%D0%BB%D1%8E%D1%87%D1%96_%D1%82%D0%B0_%D0%B2%D1%82%D1%80%D0%B0%D1%82%D0%B8.ipynb) | [🎬](https://vim4all.github.io/video/power/02/) |
| **03** | [Дроселі, трансформатори та конденсатори в перетворювачах](Лекція_03_Дроселі_трансформатори_конденсатори.ipynb) | баланс вольт-секунд, розрахунок дроселя, трансформатор, типи конденсаторів, ESR | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_03_%D0%94%D1%80%D0%BE%D1%81%D0%B5%D0%BB%D1%96_%D1%82%D1%80%D0%B0%D0%BD%D1%81%D1%84%D0%BE%D1%80%D0%BC%D0%B0%D1%82%D0%BE%D1%80%D0%B8_%D0%BA%D0%BE%D0%BD%D0%B4%D0%B5%D0%BD%D1%81%D0%B0%D1%82%D0%BE%D1%80%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_03_%D0%94%D1%80%D0%BE%D1%81%D0%B5%D0%BB%D1%96_%D1%82%D1%80%D0%B0%D0%BD%D1%81%D1%84%D0%BE%D1%80%D0%BC%D0%B0%D1%82%D0%BE%D1%80%D0%B8_%D0%BA%D0%BE%D0%BD%D0%B4%D0%B5%D0%BD%D1%81%D0%B0%D1%82%D0%BE%D1%80%D0%B8.ipynb) | [🎬](https://vim4all.github.io/video/power/03/) |
| **04** | [Лінійні стабілізатори напруги та LDO](Лекція_04_Лінійні_стабілізатори.ipynb) | параметричний і компенсаційний стабілізатори, LDO, придушення пульсацій, стійкість | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_04_%D0%9B%D1%96%D0%BD%D1%96%D0%B9%D0%BD%D1%96_%D1%81%D1%82%D0%B0%D0%B1%D1%96%D0%BB%D1%96%D0%B7%D0%B0%D1%82%D0%BE%D1%80%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_04_%D0%9B%D1%96%D0%BD%D1%96%D0%B9%D0%BD%D1%96_%D1%81%D1%82%D0%B0%D0%B1%D1%96%D0%BB%D1%96%D0%B7%D0%B0%D1%82%D0%BE%D1%80%D0%B8.ipynb) | [🎬](https://vim4all.github.io/video/power/04/) |

### Частина 2 · перетворювачі постійної напруги

| № | Тема | Ключові питання | Binder | Colab | Відео |
|:---:|---|---|:---:|:---:|:---:|
| **05** | [Понижувальний перетворювач (buck)](Лекція_05_Понижувальний_перетворювач.ipynb) | РНС і РПС, пульсації, вибір L і C, синхронний перетворювач | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_05_%D0%9F%D0%BE%D0%BD%D0%B8%D0%B6%D1%83%D0%B2%D0%B0%D0%BB%D1%8C%D0%BD%D0%B8%D0%B9_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_05_%D0%9F%D0%BE%D0%BD%D0%B8%D0%B6%D1%83%D0%B2%D0%B0%D0%BB%D1%8C%D0%BD%D0%B8%D0%B9_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87.ipynb) | [🎬](https://vim4all.github.io/video/power/05/) |
| **06** | [Підвищувальний, інвертувальний, Ćuk та SEPIC перетворювачі](Лекція_06_Підвищувальні_та_інвертувальні_перетворювачі.ipynb) | boost, buck-boost, Ćuk, SEPIC, порівняння | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_06_%D0%9F%D1%96%D0%B4%D0%B2%D0%B8%D1%89%D1%83%D0%B2%D0%B0%D0%BB%D1%8C%D0%BD%D1%96_%D1%82%D0%B0_%D1%96%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D1%83%D0%B2%D0%B0%D0%BB%D1%8C%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_06_%D0%9F%D1%96%D0%B4%D0%B2%D0%B8%D1%89%D1%83%D0%B2%D0%B0%D0%BB%D1%8C%D0%BD%D1%96_%D1%82%D0%B0_%D1%96%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D1%83%D0%B2%D0%B0%D0%BB%D1%8C%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [🎬](https://vim4all.github.io/video/power/06/) |
| **07** | [ШІМ та керування перетворювачами зі зворотним зв'язком](Лекція_07_Керування_перетворювачами.ipynb) | усереднена модель, частотні характеристики, компенсація, керування за струмом | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_07_%D0%9A%D0%B5%D1%80%D1%83%D0%B2%D0%B0%D0%BD%D0%BD%D1%8F_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D0%B0%D0%BC%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_07_%D0%9A%D0%B5%D1%80%D1%83%D0%B2%D0%B0%D0%BD%D0%BD%D1%8F_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D0%B0%D0%BC%D0%B8.ipynb) | [🎬](https://vim4all.github.io/video/power/07/) |
| **08** | [Перетворювачі з гальванічною розв'язкою](Лекція_08_Ізольовані_перетворювачі.ipynb) | зворотноходовий, прямоходовий, двотактний, півмостовий і мостовий | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_08_%D0%86%D0%B7%D0%BE%D0%BB%D1%8C%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_08_%D0%86%D0%B7%D0%BE%D0%BB%D1%8C%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [🎬](https://vim4all.github.io/video/power/08/) |
| **09** | [М'яка комутація. Квазірезонансні та резонансні перетворювачі](Лекція_09_Резонансні_перетворювачі.ipynb) | ZVS і ZCS, квазірезонансні ключі, фазозсувний міст, LLC | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_09_%D0%A0%D0%B5%D0%B7%D0%BE%D0%BD%D0%B0%D0%BD%D1%81%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_09_%D0%A0%D0%B5%D0%B7%D0%BE%D0%BD%D0%B0%D0%BD%D1%81%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [🎬](https://vim4all.github.io/video/power/09/) |

### Частина 3 · випрямлячі

| № | Тема | Ключові питання | Binder | Colab | Відео |
|:---:|---|---|:---:|:---:|:---:|
| **10** | [Некеровані випрямлячі та згладжувальні фільтри](Лекція_10_Некеровані_випрямлячі.ipynb) | однофазні й трифазні схеми, ємнісний та LC-фільтр, пусковий струм | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_10_%D0%9D%D0%B5%D0%BA%D0%B5%D1%80%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%B2%D0%B8%D0%BF%D1%80%D1%8F%D0%BC%D0%BB%D1%8F%D1%87%D1%96.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_10_%D0%9D%D0%B5%D0%BA%D0%B5%D1%80%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%B2%D0%B8%D0%BF%D1%80%D1%8F%D0%BC%D0%BB%D1%8F%D1%87%D1%96.ipynb) | [🎬](https://vim4all.github.io/video/power/10/) |
| **11** | [Керовані та активні випрямлячі. Корекція коефіцієнта потужності](Лекція_11_Активні_випрямлячі_та_ККП.ipynb) | синхронне випрямлення, ККП, активний випрямляч, ФАПЧ | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_11_%D0%90%D0%BA%D1%82%D0%B8%D0%B2%D0%BD%D1%96_%D0%B2%D0%B8%D0%BF%D1%80%D1%8F%D0%BC%D0%BB%D1%8F%D1%87%D1%96_%D1%82%D0%B0_%D0%9A%D0%9A%D0%9F.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_11_%D0%90%D0%BA%D1%82%D0%B8%D0%B2%D0%BD%D1%96_%D0%B2%D0%B8%D0%BF%D1%80%D1%8F%D0%BC%D0%BB%D1%8F%D1%87%D1%96_%D1%82%D0%B0_%D0%9A%D0%9A%D0%9F.ipynb) | [🎬](https://vim4all.github.io/video/power/11/) |

### Частина 4 · інвертори та перетворювачі змінної напруги

| № | Тема | Ключові питання | Binder | Colab | Відео |
|:---:|---|---|:---:|:---:|:---:|
| **12** | [Однофазні інвертори напруги та струму](Лекція_12_Інвертори_напруги_та_струму.ipynb) | VSI і CSI, синусоїдна ШІМ, спектр, вихідний фільтр | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_12_%D0%86%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D0%BE%D1%80%D0%B8_%D0%BD%D0%B0%D0%BF%D1%80%D1%83%D0%B3%D0%B8_%D1%82%D0%B0_%D1%81%D1%82%D1%80%D1%83%D0%BC%D1%83.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_12_%D0%86%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D0%BE%D1%80%D0%B8_%D0%BD%D0%B0%D0%BF%D1%80%D1%83%D0%B3%D0%B8_%D1%82%D0%B0_%D1%81%D1%82%D1%80%D1%83%D0%BC%D1%83.ipynb) | [🎬](https://vim4all.github.io/video/power/12/) |
| **13** | [Трифазні та багаторівневі інвертори. Векторна ШІМ](Лекція_13_Трифазні_та_багаторівневі_інвертори.ipynb) | трифазний міст, векторна ШІМ, NPC, плаваючі конденсатори, T-type | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_13_%D0%A2%D1%80%D0%B8%D1%84%D0%B0%D0%B7%D0%BD%D1%96_%D1%82%D0%B0_%D0%B1%D0%B0%D0%B3%D0%B0%D1%82%D0%BE%D1%80%D1%96%D0%B2%D0%BD%D0%B5%D0%B2%D1%96_%D1%96%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D0%BE%D1%80%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_13_%D0%A2%D1%80%D0%B8%D1%84%D0%B0%D0%B7%D0%BD%D1%96_%D1%82%D0%B0_%D0%B1%D0%B0%D0%B3%D0%B0%D1%82%D0%BE%D1%80%D1%96%D0%B2%D0%BD%D0%B5%D0%B2%D1%96_%D1%96%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D0%BE%D1%80%D0%B8.ipynb) | [🎬](https://vim4all.github.io/video/power/13/) |
| **14** | [Перетворювачі змінної напруги у змінну](Лекція_14_Перетворювачі_змінної_напруги.ipynb) | регулятори змінної напруги, перетворювачі з ланкою постійного струму, матричні | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_14_%D0%9F%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96_%D0%B7%D0%BC%D1%96%D0%BD%D0%BD%D0%BE%D1%97_%D0%BD%D0%B0%D0%BF%D1%80%D1%83%D0%B3%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_14_%D0%9F%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96_%D0%B7%D0%BC%D1%96%D0%BD%D0%BD%D0%BE%D1%97_%D0%BD%D0%B0%D0%BF%D1%80%D1%83%D0%B3%D0%B8.ipynb) | [🎬](https://vim4all.github.io/video/power/14/) |

### Частина 5 · проєктування

| № | Тема | Ключові питання | Binder | Colab | Відео |
|:---:|---|---|:---:|:---:|:---:|
| **15** | [Проєктування силового перетворювача](Лекція_15_Проєктування_перетворювача.ipynb) | повний приклад: ключі, дросель, втрати, радіатор, вхідний фільтр, перевірка | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_15_%D0%9F%D1%80%D0%BE%D1%94%D0%BA%D1%82%D1%83%D0%B2%D0%B0%D0%BD%D0%BD%D1%8F_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D0%B0.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B5%D0%BA%D1%86%D1%96%D1%8F_15_%D0%9F%D1%80%D0%BE%D1%94%D0%BA%D1%82%D1%83%D0%B2%D0%B0%D0%BD%D0%BD%D1%8F_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D0%B0.ipynb) | [🎬](https://vim4all.github.io/video/power/15/) |

### 🧪 Лабораторні роботи

| № | Робота | Що досліджується | Binder | Colab |
|:---:|---|---|:---:|:---:|
| **1** | [Дослідження неізольованих перетворювачів постійної напруги](Лб1_Неізольовані_перетворювачі.ipynb) | buck, boost, buck-boost, SEPIC: розрахунок, пульсації, РНС і РПС, ККД | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B11_%D0%9D%D0%B5%D1%96%D0%B7%D0%BE%D0%BB%D1%8C%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B11_%D0%9D%D0%B5%D1%96%D0%B7%D0%BE%D0%BB%D1%8C%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) |
| **2** | [Дослідження перетворювачів з гальванічною розв'язкою](Лб2_Ізольовані_перетворювачі.ipynb) | flyback, forward, push-pull, півміст, міст: розрахунок, індуктивність розсіювання | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B12_%D0%86%D0%B7%D0%BE%D0%BB%D1%8C%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B12_%D0%86%D0%B7%D0%BE%D0%BB%D1%8C%D0%BE%D0%B2%D0%B0%D0%BD%D1%96_%D0%BF%D0%B5%D1%80%D0%B5%D1%82%D0%B2%D0%BE%D1%80%D1%8E%D0%B2%D0%B0%D1%87%D1%96.ipynb) |
| **3** | [Дослідження випрямлячів і корекції коефіцієнта потужності](Лб3_Випрямлячі.ipynb) | однопівперіодний, із середньою точкою, мостовий; фільтр, гармоніки, ККП | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B13_%D0%92%D0%B8%D0%BF%D1%80%D1%8F%D0%BC%D0%BB%D1%8F%D1%87%D1%96.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B13_%D0%92%D0%B8%D0%BF%D1%80%D1%8F%D0%BC%D0%BB%D1%8F%D1%87%D1%96.ipynb) |
| **4** | [Дослідження інверторів напруги](Лб4_Інвертори.ipynb) | VSI, CSI, трирівневі NPC, з плаваючим конденсатором, T-type; спектр і фільтр | [▶️](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD?labpath=%D0%9B%D0%B14_%D0%86%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D0%BE%D1%80%D0%B8.ipynb) | [▶️](https://colab.research.google.com/github/vim4all/Lectures_Power_electronics/blob/main/%D0%9B%D0%B14_%D0%86%D0%BD%D0%B2%D0%B5%D1%80%D1%82%D0%BE%D1%80%D0%B8.ipynb) |

На початку кожної лабораторної роботи вкажіть свій варіант (`VARIANT`) — усі розрахунки й модель перерахуються автоматично.

## 🎓 Контрольні питання та де шукати відповіді

<details>
<summary><b>Показати таблицю (25 питань)</b></summary>

| № | Питання | Де шукати |
|---|---|---|
| 1 | Силові електронні ключі: біполярний транзистор, МДН-транзистор, IGBT | Лекція 2 |
| 2 | Драйвери транзисторів | Лекція 2 |
| 3 | Фільтри: вхідні, вихідні, завад | Лекції 3, 5, 15 |
| 4 | Класифікація перетворювачів постійної напруги. Втрати провідності та перемикання | Лекції 1, 2, 5 |
| 5 | Лінійні стабілізатори з малим спадом напруги (LDO) | Лекція 4 |
| 6 | Понижувальний перетворювач | Лекція 5; Лаб. 1 |
| 7 | Підвищувальний перетворювач | Лекція 6; Лаб. 1 |
| 8 | Інвертувальний перетворювач. Схема SEPIC | Лекція 6; Лаб. 1 |
| 9 | Прямоходовий перетворювач | Лекція 8; Лаб. 2 |
| 10 | Зворотноходовий перетворювач | Лекція 8; Лаб. 2 |
| 11 | Двотактні перетворювачі | Лекція 8; Лаб. 2 |
| 12 | Квазірезонансні перетворювачі: ZCS | Лекція 9 |
| 13 | Квазірезонансні перетворювачі: ZVS | Лекція 9 |
| 14 | Однопівперіодний і двопівперіодний випрямлячі | Лекція 10; Лаб. 3 |
| 15 | Мостовий випрямляч | Лекція 10; Лаб. 3 |
| 16 | Коректори коефіцієнта потужності | Лекція 11; Лаб. 3 |
| 17 | Активні випрямлячі: півмостовий і мостовий | Лекція 11 |
| 18 | Інвертор напруги | Лекція 12; Лаб. 4 |
| 19 | Інвертор струму | Лекція 12; Лаб. 4 |
| 20 | Багаторівневі інвертори: NPC | Лекція 13; Лаб. 4 |
| 21 | Багаторівневі інвертори: з плаваючими конденсаторами | Лекція 13; Лаб. 4 |
| 22 | Багаторівневі інвертори: T-type | Лекція 13; Лаб. 4 |
| 23 | Перетворювачі з ланкою постійного струму | Лекція 14 |
| 24 | Матричні перетворювачі | Лекція 14 |
| 25 | Розрахунок радіатора | Лекція 15 |

</details>

## 🧭 Як читати конспект

Код демонстрацій **згорнуто**, щоб не відволікати від матеріалу; розгорнути його можна натиснувши «⋯» ліворуч від комірки. Для роботи повзунків виконайте всі комірки: *Run → Run All Cells*.

| Позначка | Значення | | Позначка | Значення |
|:---:|---|---|:---:|---|
| 🎯 | Мета вивчення розділу | | ✅ | Питання для самоперевірки |
| 📖 | Основні поняття | | 📝 | Задачі для самостійного розв'язання |
| 🔬 | Інтерактивне моделювання | | ⚠️ | Типова помилка |
| ⚙️ | Моделювання схеми в PySpice | | 💡 | Цікаво знати |
| ⚡ | Практичне застосування | | 📌 | Підсумок розділу |

## 🚀 Запуск

**Онлайн:** натисніть [![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/vim4all/Lectures_Power_electronics/HEAD) — середовище з усіма бібліотеками та ngspice збереться автоматично (перший запуск триває кілька хвилин).

**Google Colab:** натисніть ▶️ у колонці Colab. Перша комірка зошита сама встановить ngspice, PySpice і schemdraw та завантажить SPICE-моделі (близько хвилини); потрібен обліковий запис Google.

**Локально** (Linux / WSL):

```bash
git clone https://github.com/vim4all/Lectures_Power_electronics.git
cd Lectures_Power_electronics
sudo apt install ngspice libngspice0-dev   # симулятор для PySpice
pip install -r requirements.txt jupyterlab
jupyter lab
```

У Windows без WSL встановіть ngspice командою `pyspice-post-installation --install-ngspice-dll`.

<details>
<summary><b>⚠️ Відомі особливості PySpice / ngspice</b></summary>

- **Повідомлення `Unsupported Ngspice version 42` і `Using SPARSE 1.3 as Direct Linear Solver`** — інформаційні, на результат не впливають; у зошитах їх приховано.
- **Пастка «атто»**: якщо задати струм як `0.001@u_A`, PySpice запише в netlist `0.001A`, а ngspice прочитає самотню `A` як префікс атто (10⁻¹⁸) — джерело мовчки стане нульовим. Постійні значення задавайте числами в амперах і вольтах, а амплітуди імпульсних джерел — з префіксом (`10@u_mA`).

</details>

<details>
<summary><b>🛠️ Для викладача: генерація та перевірка конспектів</b></summary>

Лекції генеруються сценаріями з `tools/build/` (`nbgen.py` — спільний шаблон оформлення, `LNN.py` — лекція NN, `LabN.py` — лабораторна робота N): сценарій збирає зошит із текстових і кодових комірок, виконує його та зберігає з результатами в корені репозиторію. Усі зображення з виконаного зошита додатково зберігаються в `tools/build/imgs/NN/` (не відстежуються git) для візуальної перевірки.

```bash
pip install nbclient nbformat ipykernel
tools/build/run.sh L11           # перегенерувати й виконати Лекцію 11
```

Перед публікацією всі зошити перевіряються: посилання змісту й навігації мають вести на існуючі якорі та файли, а всі комірки — виконуватися без помилок (зокрема всередині інтерактивних віджетів). Те саме автоматично виконується в GitHub Actions після кожного push.

```bash
python tools/check_notebooks.py            # посилання + виконання всіх комірок
python tools/check_notebooks.py --no-exec  # лише посилання (швидко)
python tools/check_notebooks.py Лб3        # лише зошити, у назві яких є «Лб3»
```

PDF-версії для релізу генеруються з уже виконаних зошитів (повторне виконання не потрібне); потрібні `xelatex` і `pandoc`:

```bash
sudo apt install texlive-xetex texlive-latex-extra texlive-fonts-recommended texlive-plain-generic texlive-lang-cyrillic pandoc fonts-dejavu
pip install nbconvert pypdf
python tools/regenerate_pdfs.py            # усі PDF -> pdf/
python tools/regenerate_pdfs.py Лекція_04  # лише вибрані
```

Щоб опублікувати новий реліз, достатньо створити тег версії — GitHub Actions збере всі PDF і прикріпить їх до релізу:

```bash
git tag v1.0.0 && git push origin v1.0.0
```

Структура репозиторію:

```
Лекція_NN_*.ipynb          лекції 1–15
Лб*_*.ipynb                лабораторні роботи 1–4
models/                    навчальні SPICE-моделі (ключі, діоди, МДН, IGBT)
Глосарій.md                українсько-англійський словник термінів
requirements.txt, apt.txt  залежності Python і системні пакети (також для Binder)
tools/build/               сценарії генерації лекцій і лабораторних робіт
tools/check_notebooks.py   перевірка посилань і виконання зошитів
tools/regenerate_pdfs.py   експорт зошитів у PDF
.github/workflows/         перевірка зошитів і збирання PDF для релізу в GitHub Actions
```

</details>

## 📖 Рекомендована література

1. Erickson R. W., Maksimović D. Fundamentals of Power Electronics. — 3rd ed. — Springer, 2020.
2. Mohan N., Undeland T. M., Robbins W. P. Power Electronics: Converters, Applications, and Design. — 3rd ed. — Wiley, 2003.
3. Kazimierczuk M. K. Pulse-Width Modulated DC-DC Power Converters. — 2nd ed. — Wiley, 2015.
4. Rashid M. H. (ed.) Power Electronics Handbook. — 4th ed. — Butterworth-Heinemann, 2018.
5. Baliga B. J. Fundamentals of Power Semiconductor Devices. — 2nd ed. — Springer, 2019.

## 🎓 Інші курси

- [Електронні прилади та мікроелектроніка](https://github.com/vim4all/Lectures_Electronic_devices)
- [Основи радіоелектроніки](https://github.com/vim4all/Lectures_Basics_of_radio_electronics_in_Ukrainian)
- [Схемотехніка радіотехнічних пристроїв](https://github.com/vim4all/Lectures_Schematics_of_radio_technical-devices_in_Ukrainian)
- [MicroPython на ESP32](https://github.com/vim4all/Lectures_MicroPython_for_ESP32)
- [Використання онлайн-інструментів на базі Python](https://github.com/vim4all/Jupyter_workshop): воркшоп з інструментів, на яких побудовано конспекти

## 📝 Як цитувати

> Пахалюк Б. П. Основи силової електроніки : інтерактивний конспект лекцій і лабораторні роботи. Чернігів : НУ «Чернігівська політехніка», 2026.

Файл [`CITATION.cff`](CITATION.cff) містить ті самі дані для GitHub.

## 📄 Ліцензія

Матеріали поширюються за ліцензією [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE): їх можна вільно використовувати, змінювати й поширювати з посиланням на автора.

---

<div align="center">

*Конспект підготовлено: [Пахалюк Богдан Петрович](https://vim4all.github.io), НУ «Чернігівська політехніка»*

</div>
