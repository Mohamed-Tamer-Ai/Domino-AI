# 🀱 Dominoes AI Game | توثيق مشروع الذكاء الاصطناعي (Imperfect-Information Adversarial Search)

[![Algorithm](https://img.shields.io/badge/AI%20Algorithm-PIMC%20%2B%20Depth--Limited%20Minimax%20%2B%20Alpha--Beta-145739)](#)
[![Deduction](https://img.shields.io/badge/Reasoning-Belief%20State%20%26%20Logical%20Deduction-ecbe54)](#)
[![Interfaces](https://img.shields.io/badge/Dual%20UI-Tkinter%20GUI%20%26%20Unicode%20CLI-0f766e)](#)
[![Architecture](https://img.shields.io/badge/Architecture-Clean%20Game%20Contract%20%7C%20Immutable%20State-1d4ed8)](#)
[![Python](https://img.shields.io/badge/Python-3.x%20(Zero%20External%20Dependencies)-3776AB?logo=python&logoColor=white)](#)
[![Course](https://img.shields.io/badge/Course-Artificial%20Intelligence%20(BFCAI)-orange)](#)

> **AR:** مشروع **Dominoes AI** هو نظام ذكاء اصطناعي متكامل يحاكي لعبة **الدومينو القياسية (`Double-Six Dominoes` — 28 قطعة)** وهي بيئة **تنافسية ناقصة المعلومات (`Imperfect-Information Game`)**؛ حيث لا يرى الوكيل الذكي يد الخصم أو كومة السحب (`Boneyard`). يجمع الوكيل الذكي بين **الاستنتاج المنطقي (`Logical Deduction`)** من مرات السحب والتمرير السابقة، و**حالة الاعتقاد (`Belief State` / World Sampling)**، وخوارزمية **مونت كارلو بالمعلومات الكاملة (`Perfect-Information Monte Carlo — PIMC`)**، فوق محرك **`Depth-Limited Minimax`** المدعوم بـ **التقليم ألفا-بيتا (`Alpha-Beta Pruning`)** وترتيب الحركات (**الأثقل نقاطاً أولاً**). صُمم المشروع بنفس المعمارية النظيفة (`Clean Contract-Driven Modular Architecture`) لمشروعي **Dots and Boxes** و **Connect Four**، ويدعم $3$ أنماط لعب (`Human vs Human`, `Human vs AI`, `AI vs AI`)، و $3$ مستويات صعوبة (`Easy`, `Medium`, `Hard`)، وواجهتين تفاعليتين (**طاولة `Tkinter` الخضراء** و**واجهة طرفية `CLI`**) بدون أي مكتبات خارجية (`Pure Python Stdlib`).  
> **EN:** **Dominoes AI** is a complete **Imperfect-Information Adversarial Search** system for **Double-Six Dominoes** (`28` tiles). Because the opponent's hand and boneyard are hidden, the AI combines **Logical Deduction** from public draw/pass events, **Belief-State World Sampling**, and **Perfect-Information Monte Carlo (PIMC)** over **Depth-Limited Minimax with Alpha-Beta Pruning** and heavy-tile-first **Move Ordering**. Built with the exact same **Abstract `Game` Contract** and **Immutable `State`** architecture as the **Dots and Boxes** and **Connect Four** projects, it supports three play modes, three calibrated difficulty tiers, and dual pure-Python frontends (**Green-Felt `Tkinter` GUI** & **Unicode `CLI`**) with zero external dependencies.

🔗 **Quick Project Links (روابط المشروع السريعة):**
- 💻 **GitHub Repository (مستودع المشروع الرسمي):** [Domino-AI](https://github.com/Mohamed-Tamer-Ai/Domino-AI)
- 📜 **Architecture Contract (عقد المعمارية وتسمية الوحدات):** [CONTRACT.md](./CONTRACT.md)
- 🚀 **Main Entry Point (نقطة تشغيل النظام):** [main.py](./main.py)
- 🧠 **AI Engine (محرك البحث والـ PIMC):** [ai/minimax.py](./ai/minimax.py) • [ai/evaluation.py](./ai/evaluation.py) • [ai/difficulty.py](./ai/difficulty.py)
- 🧪 **Tests & Benchmarks (الاختبارات وقياس الأداء):** [tests/test_rules.py](./tests/test_rules.py) • [tests/test_minimax.py](./tests/test_minimax.py) • [tests/benchmark.py](./tests/benchmark.py)
- 📄 **Project Summary PDF (ملخص المشروع):** [Domino.pdf](./docs/Domino.pdf)
- 📘 **Line-by-Line Arabic Code Guide (شرح الكود سطر سطر):** [شرح_Domino_سطر_سطر.pdf](./docs/شرح_Domino_سطر_سطر.pdf)

---

## 📑 Table of Contents (فهرس المحتويات)
1. [نظرة عامة، توصيف المشكلة، وأهداف المشروع (Project Overview, Problem Statement & Objectives)](#-1-نظرة-عامة-توصيف-المشكلة-وأهداف-المشروع-project-overview-problem-statement--objectives)
2. [توصيف بيئة اللعب وتمثيل الفضاء البحثي (Game Environment, PEAS & State Space Formulation)](#-2-توصيف-بيئة-اللعب-وتمثيل-الفضاء-البحثي-game-environment-peas--state-space-formulation)
3. [البنية المعمارية للنظام وهندسة البرمجيات (System Architecture, Clean Contract & Tech Stack)](#-3-البنية-المعمارية-للنظام-وهندسة-البرمجيات-system-architecture-clean-contract--tech-stack)
4. [خوارزميات الذكاء الاصطناعي والبحث التنافسي (Adversarial Search: PIMC, Deduction, Alpha-Beta & Heuristics)](#-4-خوارزميات-الذكاء-الاصطناعي-والبحث-التنافسي-adversarial-search-pimc-deduction-alpha-beta--heuristics)
5. [أنماط اللعب وواجهات المستخدم المزدوجة (Play Modes & Dual UI: Tkinter GUI & CLI)](#-5-أنماط-اللعب-وواجهات-المستخدم-المزدوجة-play-modes--dual-ui-tkinter-gui--cli)
6. [الاختبارات القياسية وتقييم أداء الذكاء الاصطناعي (Verification Suite & AI Performance Benchmarks)](#-6-الاختبارات-القياسية-وتقييم-أداء-الذكاء-الاصطناعي-verification-suite--ai-performance-benchmarks)
7. [هيكل المستودع وتوصيف الملفات (Repository Structure & Modules Breakdown)](#-7-هيكل-المستودع-وتوصيف-الملفات-repository-structure--modules-breakdown)
8. [دليل التشغيل السريع والأوامر (Installation, Quick-Start & Execution Guide)](#-8-دليل-التشغيل-السريع-والأوامر-installation-quick-start--execution-guide)
9. [فريق العمل والإشراف الأكاديمي (Project Team & Academic Supervision)](#-9-فريق-العمل-والإشراف-الأكاديمي-project-team--academic-supervision)

---

## 📌 1. نظرة عامة، توصيف المشكلة، وأهداف المشروع (Project Overview, Problem Statement & Objectives)

```math
\text{Public Info + Lack Events} \rightarrow \text{Belief World Sampling} \rightarrow \text{PIMC}\big(\text{Alpha-Beta Minimax}\big) \rightarrow \text{Heuristic Evaluation} \rightarrow \text{Best Move}
```

### 1.1 توصيف المشكلة البحثية في الذكاء الاصطناعي (Problem Statement)
*تُمثل لعبة **Dominoes** مستوى أعلى من تحدي البحث التنافسي مقارنة بالألعاب ذات المعلومات الكاملة (مثل `Connect Four` و`Dots and Boxes`) بسبب إخفاء يد الخصم وكومة السحب:*

| # | التحدي الهندسي والبحثي (Key Challenge) | المفهوم في الذكاء الاصطناعي (AI Concept) | التحليل التفصيلي بالعربية |
| :-: | :--- | :--- | :--- |
| **1** | **عدم اكتمال المعلومات**<br/>*(Hidden Hands & Boneyard)* | `Partially Observable` (`Imperfect Information`) | لا يعرف الوكيل الذكي قطع يد الخصم ولا ترتيب كومة السحب؛ لذا لا يمكن تطبيق `Minimax` مباشرةً دون توليد عوالم محتملة (`World Sampling`). |
| **2** | **الاستنتاج المنطقي من السلوك**<br/>*(Inferring Missing Pips)* | `Constraint Satisfaction` & `Logical Deduction` | عند فشل الخصم في اللعب على الطرفين `(a, b)` واضطراره للسحب أو التمرير، يمكن استنتاج قيود رياضية صارمة على ما لا يمكن أن يحمله. |
| **3** | **عدم تناوب الأدوار عند السحب**<br/>*(Non-Alternating Turns)* | `Dynamic Turn Transitions` (`MAX → MAX`) | اللاعب الذي يسحب من كومة السحب يحتفظ بدوره حتى يجد قطعة قابلة للعب أو تنفد الكومة؛ ما يستلزم سؤال `game.player(state)` في كل عقدة. |
| **4** | **زمن الاستجابة الحقيقي**<br/>*(Real-Time PIMC Latency)* | `Alpha-Beta Pruning` + `Move Ordering` + `Time Budget` | تكرار البحث على $32$ عالماً محتملاً بعمق $10$ يجب أن يظل سريعاً وسلساً (متوسط $0.204$ ثانية للحركة بفضل التقليم وترتيب القطع الثقيلة أولاً). |

### 1.2 أهداف المشروع (Project Objectives)
- **بناء محرك قواعد دومينو دقيق (`Domino(Game)`)** يطبق جميع قواعد **Double-Six** مع حالة غير قابلة للتعديل (`Frozen State`) وضمان بقاء جميع الـ $28$ قطعة محفوظة دائماً.
- **منع الغش بالكامل (`No Peeking`)** عبر إلزام كل مستويات الذكاء الاصطناعي (حتى `Easy`) باستخدام `sample_world()` بدلاً من قراءة يد الخصم الحقيقية.
- **دمج PIMC + Deduction + Alpha-Beta** في بنية نظيفة تفصل بين خوارزمية البحث العامة (`ai/minimax.py` تعمل أيضاً على لعبة `Nim`) ودالة التقييم وتوليد العوالم (`ai/evaluation.py`).
- **توفير واجهتين متبادلتين (`Tkinter GUI` و`CLI`)** دون أي مكتبات خارجية (`No pip install required`).

---

## 🌐 2. توصيف بيئة اللعب وتمثيل الفضاء البحثي (Game Environment, PEAS & State Space Formulation)

### 2.1 خصائص بيئة الوكيل الذكي (Environment Properties)

| الخاصية البيئية (Property) | التصنيف في المشروع (Classification) | التفسير العلمي في سياق اللعبة |
| :--- | :--- | :--- |
| **Observability (قابلية الملاحظة)** | **`Partially Observable`** *(مرئية جزئياً)* | السلسلة ويد اللاعب الحالي وعدد قطع الخصم وأحداث التمرير مكشوفة، بينما قطع يد الخصم وكومة السحب مخفية. |
| **Determinism (الحتمية)** | **`Stochastic` (at deal/draw)** *(احتمالية في السحب)* | لعب قطعة معلوم حتمياً، لكن ترتيب كومة السحب ويد الخصم مجهولان قبل انكشافهما. |
| **Agents & Payoff (تعدد الوكلاء والعائد)** | **`Two-Player, Competitive, Zero-Sum`** *(تنافسية صفرية المجموع)* | مكسب الفائز (نقاط الخصم المتبقية أو فارق الإغلاق) يساوي خسارة الطرف الآخر تماماً. |
| **Dynamics & State Space (الفضاء)** | **`Turn-Based, Discrete, Finite`** *(متقطعة ومحدودة)* | $28$ قطعة ثابتة، $7$ لكل لاعب، $14$ في السحب؛ وتنتهي الجولة حتماً بتفريغ اليد أو تمريرين متتاليين. |

### 2.2 الصياغة الرياضية لمسألة البحث (Formal Search Problem Formulation)

| المكون (Component) | التمثيل البرمجي (`Code Representation`) | الشرح بالعربية |
| :--- | :--- | :--- |
| **Initial State** | `game.initial_state()` | توزيع عشوائي لـ $28$ قطعة ($7+7+14$)، ويبدأ صاحب أعلى دبل (أو أعلى قطعة نقاطاً). |
| **Immutable State** | `@dataclass(frozen=True) class State` | كائن ثابت يحتوي: `hands`, `boneyard`, `center`, `left_arm`, `right_arm`, `player`, `passes`, `drawn`, `lack_events`, `noted_lack`, `winner`, `blocked`, `points`, `moves_played`. |
| **Player Function** | `game.player(state)` | يرجع `1` أو `2`؛ ولا يُفترض التناوب الثابت بسبب قاعدة السحب المتكرر. |
| **Legal Actions** | `game.actions(state)` | `("PLAY", tile_id, side)` (مرتبة بالأثقل نقاطاً أولاً، وبدون تكرار عند تساوي الطرفين)، أو `("DRAW",)`، أو `("PASS",)`. |
| **Transition Model** | `game.result(state, action)` | يطبق الحركة ويُنشئ `State` جديداً تماماً، ويسجل `lack_events` عند العجز عن اللعب. |
| **Terminal Test** | `game.is_terminal(state)` | تفريغ إحدى اليدين (`Go Out`) أو تمريران متتاليان (`Blocked`). |
| **Utility Function** | `game.utility(state, player)` | هامش نقاط الفوز مضافاً إليه مكافأة التفريغ (`+10`) أو مكافأة الفوز بالإغلاق (`+5`). |

---

## 🏗️ 3. البنية المعمارية للنظام وهندسة البرمجيات (System Architecture, Clean Contract & Tech Stack)

يتطابق هذا المشروع مع معمارية **Dots and Boxes** و **Connect Four** بالكامل (موثقة في [`CONTRACT.md`](./CONTRACT.md)):

```mermaid
flowchart LR
    subgraph Entry["1. Entry Point"]
        MAIN["main.py<br/>UI, Mode & Difficulty Menus"]
    end

    subgraph UI["2. Dual User Interfaces (ui/)"]
        GUI["ui/gui.py<br/>Green-Felt Tkinter Table<br/>(Zero External Deps)"]
        CLI["ui/cli.py<br/>Interactive Unicode Terminal<br/>(Number or Shorthand Input)"]
    end

    subgraph CoreLoop["3. Controller & Players"]
        LOOP["controller/game_loop.py<br/>play_game() & GameRestart"]
        BASE["players/base_player.py<br/>Abstract BasePlayer"]
        HUMAN["players/human_player.py<br/>HumanPlayer"]
        AI_P["players/ai_player.py<br/>AIPlayer (No Peeking)"]
    end

    subgraph AIEngine["4. Adversarial AI Engine (ai/)"]
        MM["ai/minimax.py<br/>Minimax, Alpha-Beta<br/>& PIMC Decision Wrapper"]
        EVAL["ai/evaluation.py<br/>Heuristic, World Sampler<br/>& Logical Deduction"]
        DIFF["ai/difficulty.py<br/>DIFFICULTY_LEVELS<br/>(Easy / Medium / Hard)"]
    end

    subgraph Domain["5. Game Domain & Contract (game/)"]
        ABC["game/game_interface.py<br/>Abstract Game (6 Methods)"]
        DOM["game/domino.py<br/>Domino Rules Engine"]
        STATE["game/state.py & constants.py<br/>28-Tile Frozen State"]
    end

    MAIN --> GUI
    MAIN --> CLI
    MAIN --> LOOP
    LOOP --> GUI
    LOOP --> CLI
    BASE --> HUMAN
    BASE --> AI_P
    LOOP --> HUMAN
    LOOP --> AI_P
    HUMAN -->|"get_move()"| GUI
    HUMAN -->|"get_move()"| CLI
    AI_P --> DIFF
    AI_P --> MM
    AI_P --> EVAL
    MM -->|"Only 6 Game methods"| ABC
    LOOP -->|"Only 6 Game methods"| ABC
    ABC --> DOM
    DOM --> STATE
```

---

## 🧠 4. خوارزميات الذكاء الاصطناعي والبحث التنافسي (Adversarial Search: PIMC, Deduction, Alpha-Beta & Heuristics)

### 4.1 الاستنتاج المنطقي وتوليد العوالم (`Logical Deduction & Belief State`)
- كلما عجز الخصم عن اللعب على الطرفين `(l, r)` وسحب `d` قطعة بعدها، يسجل المحرك القيد: **"الخصم يملك على الأكثر `D` قطعة تحتوي على `l` أو `r`"**.
- إذا كان `D == 0` (تمرير مع كومة سحب فارغة)، يصبح **قيداً مؤكداً (`Hard Constraint`)**: تُستبعد كل القطع التي تحتوي على `l` أو `r` تماماً من يد الخصم عند توليد العوالم المحتملة في `sample_world()`.

### 4.2 دالة التقييم الاستدلالية (`ai/evaluation.py`)

| العامل (Feature) | الوزن (`Weight`) | الهدف الاستراتيجي |
| :--- | :---: | :--- |
| **فارق النقاط (`opp_pips - my_pips`)** | `1.0` | التخلص من القطع الثقيلة مبكراً لتقليل الخسارة عند الإغلاق. |
| **فارق عدد القطع (`opp_count - my_count`)** | `2.0` | الاقتراب من تفريغ اليد والفوز بالجولة. |
| **فارق حرية اللعب (`my_mob - opp_mob`)** | `1.5` | إبقاء قطع متوافقة مع الطرفين المفتوحين وخنق حركة الخصم. |
| **عقوبة حمل الدبلات (`opp_doubles - my_doubles`)** | `1.0` | التخلص من الدبلات العالقة التي يصعب لعبها لاحقاً. |

### 4.3 مستويات الصعوبة (`ai/difficulty.py`)

| المستوى (`Level`) | العمق (`Depth`) | العشوائية (`Random`) | عدد العوالم (`Worlds`) | الميزانية (`Budget`) | متوسط زمن الحركة |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`Easy`** | `2` | `50%` | `1` | `0.3s` | **`0.000s`** |
| **`Medium`** | `4` | `0%` | `6` | `0.6s` | **`0.006s`** |
| **`Hard`** | `10` | `0%` | `32` | `1.2s` | **`0.204s`** |

---

## 🎮 5. أنماط اللعب وواجهات المستخدم المزدوجة (Play Modes & Dual UI)

- **الأنماط:** `Human vs Human` • `Human vs AI` • `AI vs AI`

| الميزة | الواجهة الرسومية (`ui/gui.py` — `Tkinter`) | الواجهة النصية (`ui/cli.py` — `Terminal`) |
| :--- | :--- | :--- |
| **التصميم** | طاولة خضراء بإطار خشبي وقطع عاجية بنقاط سوداء ومسمار ذهبي | سلسلة نصية واضحة `[3|1]─[1|5]─[5|5]` مع عرض الطرفين المفتوحين |
| **إدخال الحركة** | النقر على القطعة (ومربعات `L`/`R` الذهبية إن ناسبت الطرفين) أو النقر على السحب/التمرير | رقم الخيار `1..k` أو اختصار مثل `6|4 l` و`draw` و`pass` |
| **إخفاء اليد** | إخفاء يد الخصم البشري أو الذكي تلقائياً وكشفها عند النهاية (أو في `AI vs AI`) | نفس منطق الإخفاء والكشف التلقائي |
| **إحصائيات الـ AI** | عرض `Worlds / Nodes / Time` في شريط الحالة أسفل الطاولة | طباعة نفس الإحصائيات بعد كل نقلة |

---

## 🧪 6. الاختبارات القياسية وتقييم أداء الذكاء الاصطناعي (Verification Suite & AI Performance Benchmarks)

### 6.1 مقارنة `Plain Minimax` مقابل `Alpha-Beta` (موقف متفرع بـ `8` حركات قانونية)

| العمق (`Depth`) | عقد `Minimax` | زمن `Minimax` | عقد `Alpha-Beta` | زمن `Alpha-Beta` | معامل التسريع (`Speed-Up`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`1`** | `9` | `0.000 s` | `9` | `0.000 s` | `1.0x` |
| **`2`** | `29` | `0.001 s` | `20` | `0.001 s` | `1.3x` |
| **`3`** | `126` | `0.003 s` | `65` | `0.003 s` | `1.1x` |
| **`4`** | `280` | `0.009 s` | `163` | `0.005 s` | `1.7x` |
| **`5`** | `745` | `0.015 s` | `338` | `0.010 s` | `1.5x` |
| **`6`** | `1,327` | `0.025 s` | `498` | `0.011 s` | `2.2x` |
| **`7`** | **`2,693`** | **`0.053 s`** | **`871`** | **`0.019 s`** | **`2.8x`** *(67.7% عقد أقل)* |
| **`8`** | — | — | `1,482` | `0.032 s` | — |
| **`9`** | — | — | `2,066` | `0.053 s` | — |

### 6.2 سرعة كل مستوى ودوري المقارنة المتكافئ (`Mirrored-Deal Tournament`)

| المستوى (`Level`) | العمق | العوالم | متوسط الزمن (`Avg Time`) | أبطأ حركة (`Slowest`) | متوسط العقد (`Avg Nodes`) | متوسط العوالم |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Easy`** | `2` | `1` | **`0.000 s`** | `0.001 s` | `3` | `0.5` |
| **`Medium`** | `4` | `6` | **`0.006 s`** | `0.015 s` | `197` | `6.0` |
| **`Hard`** | `10` | `32` | **`0.204 s`** | `1.227 s` | `9,097` | `31.9` |

**نتائج الدوري المتكافئ (`20` جولة لكل مواجهة — نفس التوزيع يُلعب مرتين مع تبديل الأيدي):**

| المواجهة (`Pairing`) | فوز الأول (النقاط) | تعادل (`Draws`) | فوز الثاني (النقاط) |
| :---: | :---: | :---: | :---: |
| **`Easy` vs `Medium`** | `6` (`108 pts`) | `0` | **`14` (`281 pts`)** |
| **`Easy` vs `Hard`** | `4` (`51 pts`) | `1` | **`15` (`181 pts`)** |
| **`Medium` vs `Hard`** | `7` (`115 pts`) | `0` | **`13` (`198 pts`)** |

### 6.3 مصفوفة الاختبارات الآلية (`Automated Test Suites`)

| ملف الاختبار | نطاق التحقق | النتيجة |
| :--- | :--- | :---: |
| **[`tests/test_rules.py`](./tests/test_rules.py)** | 11 اختباراً لقواعد الدومينو وحفظ الـ 28 قطعة والسحب والتمرير + **محاكاة 200 جولة عشوائية كاملة** | ✅ **11 / 11 Passed** |
| **[`tests/test_minimax.py`](./tests/test_minimax.py)** | 8 اختبارات لإثبات صحة `Minimax`, `Alpha-Beta`, `NimGame`, `PIMC`, والاستنتاج المنطقي | ✅ **8 / 8 Passed** |
| **[`tests/benchmark.py`](./tests/benchmark.py)** | مقارنة سرعة وعقد التقليم وسرعة كل مستوى والدوري المتكافئ بتبادل الأيدي | ✅ **Verified** |

---

## 📁 7. هيكل المستودع وتوصيف الملفات (Repository Structure & Modules Breakdown)

```text
Domino/
├── ai/
│   ├── __init__.py
│   ├── minimax.py          # WIN_SCORE, terminal_value, minimax_value, alphabeta_value, minimax_decision, pimc_decision
│   ├── evaluation.py       # evaluate(), sample_world(), compute_belief(), format_deductions()
│   └── difficulty.py       # DIFFICULTY_LEVELS (easy, medium, hard)
├── controller/
│   ├── __init__.py
│   └── game_loop.py        # GameRestart, describe_move(), play_game()
├── game/
│   ├── __init__.py
│   ├── constants.py        # Double-Six TILES (28), PIPS, HAS_PIP bitmasks, action tags & bonuses
│   ├── state.py            # Frozen immutable State dataclass
│   ├── game_interface.py   # Abstract Game contract (6 methods)
│   └── domino.py           # Domino(Game) rules engine + open_ends()
├── players/
│   ├── __init__.py
│   ├── base_player.py      # BasePlayer abstract interface
│   ├── human_player.py     # HumanPlayer forwarding to ui.get_move()
│   └── ai_player.py        # AIPlayer (no peeking, PIMC + stats tracking)
├── tests/
│   ├── mock_nim.py         # NimGame(Game) for isolated AI verification
│   ├── test_rules.py       # 11 rules tests incl. 200 random full games
│   ├── test_minimax.py     # 8 AI / Minimax / Alpha-Beta / PIMC / deduction tests
│   └── benchmark.py        # Pruning speedup, latency & mirrored-deal tournament
├── ui/
│   ├── __init__.py
│   ├── cli.py              # Unicode terminal UI + menu/shorthand parser
│   └── gui.py              # Green-felt Tkinter dominoes table (zero external deps)
├── docs/
│   ├── Domino.pdf          # ملخص فكرة المشروع والقواعد والذكاء الاصطناعي ومستويات الصعوبة (صفحتان)
│   └── شرح_Domino_سطر_سطر.pdf  # شرح الكود كامل سطر سطر بالعامية المصرية (50 صفحة)
├── CONTRACT.md             # Shared module names & golden rules
├── main.py                 # Entry point: interface, mode & difficulty menus
├── .gitignore              # Ignores __pycache__, *.pyc, IDE folders
└── README.md               # Bilingual project documentation (this file)
```

---

## 🚀 8. دليل التشغيل السريع والأوامر (Installation, Quick-Start & Execution Guide)

لا يحتاج المشروع إلى أي مكتبات خارجية (`No pip install required`) — يعمل مباشرة على **Python 3.x** القياسية (مع `tkinter` المدمجة للواجهة الرسومية).

### 8.1 استنساخ المستودع والدخول للمجلد (`Clone Repository`)
```bash
git clone https://github.com/Mohamed-Tamer-Ai/Domino-AI.git
cd Domino-AI
```

### 8.2 تشغيل اللعبة (`Run the Game`)
```powershell
cd "C:\Users\MOHAMED TAMER\Desktop\Artificial Inteligence (AI)\Final Projects\Domino_Project\Domino"

python main.py gui   # الواجهة الرسومية (الطاولة الخضراء - موصى بها)
python main.py cli   # الواجهة النصية داخل الطرفية
python main.py       # اختيار الواجهة تفاعلياً عند التشغيل
```

### 8.3 تشغيل الاختبارات وقياس الأداء (`Run Tests & Benchmarks`)
```powershell
python tests/test_rules.py      # 11 اختبار قواعد + 200 جولة عشوائية
python tests/test_minimax.py    # 8 اختبارات Minimax / Alpha-Beta / PIMC / Deduction
python tests/benchmark.py       # قياس سرعة التقليم ودوري المقارنة (10 جولات/مواجهة)
python tests/benchmark.py 20    # دوري موسع (20 جولة/مواجهة)
```

---

## 👥 9. فريق العمل والإشراف الأكاديمي (Project Team & Academic Supervision)

| # | اسم عضو الفريق (Name) | الرقم الجامعي (ID) | المهمة (Task) | الملفات (Files) |
| :-: | :--- | :---: | :--- | :--- |
| 1 | *(اسم العضو)* | *(ID)* | Contract, constants, State, Game | `CONTRACT.md`, `game/*` |
| 2 | *(اسم العضو)* | *(ID)* | AI Search (Minimax, Alpha-Beta, PIMC) | `ai/minimax.py`, `tests/test_minimax.py` |
| 3 | *(اسم العضو)* | *(ID)* | Evaluation, Belief & Difficulty | `ai/evaluation.py`, `ai/difficulty.py` |
| 4 | *(اسم العضو)* | *(ID)* | Players & Controller | `players/*`, `controller/game_loop.py` |
| 5 | *(اسم العضو)* | *(ID)* | Terminal UI & Main Entry | `ui/cli.py`, `main.py` |
| 6 | *(اسم العضو)* | *(ID)* | Tkinter GUI & Docs | `ui/gui.py`, `README.md` |
