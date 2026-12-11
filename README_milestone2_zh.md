# NPR Interview Project README
## 根据 Milestone 1 Feedback 修订的 Milestone 2 工作流与执行指南

本项目用 **topic discovery + human-guided multi-label categorization** 组织 NPR 访谈内容，再比较不同节目的主题。这个 README 同时回答：项目怎样修改、Milestone 2 具体交什么、实验怎样跑、怎样从结果形成有证据的答案。

**当前提交物是两份英文文件：**

| Milestone 2 要求 | 代码包内文件 | 内容 |
|---|---|---|
| 主要为图示的 PDF | `submission/NPR_Milestone2_Workflow.pdf` | 总流程图、数据处理子流程、分类评价子流程 |
| MS Word 说明 | `submission/NPR_Milestone2_Workflow_Description.docx` | 按相同的 01–12 编号逐步解释操作、评价和成功标准 |

作业要求的是 **Project Workflow, Complete Draft**。需要交代整条流程，包括尚未执行的后续步骤；题目没有明确要求本次就完成全部最终实验。README 和代码是执行辅助材料，不代替 PDF 与 Word。现成提交稿已在 `submission/` 中，阅读确认后再提交。

**推荐阅读顺序：** 第 1–4 节确定项目与提交设计；第 5–6 节跑 pilot；第 7–9 节执行完整研究；第 10–12 节将证据写进答案并检查提交物。

## 1. 修订后的项目定义

### 1.1 明确问题与任务

Milestone 1 的 Q1 选择了 “I have a specific problem I am trying to solve”，因此项目起点应写清实际问题和要完成的任务。可以直接采用：

> NPR has a large collection of interview transcripts, making it difficult to summarize and organize their substantive content through manual reading alone. This project develops a human-guided workflow to discover interpretable topics, map them to a news-category codebook, and assign one or more categories to each transcript. I will evaluate topic quality and agreement with human reference annotations, then use the resulting categories to describe differences across three NPR programs.

输入是 transcript text，主要输出是**内容类别及其证据**。Program name 是用于分组比较的 metadata。

### 1.2 最终需要回答的三个问题

1. **Topics：** 选定访谈有哪些实质性主题？哪些模型因素主要反映介绍语、主持人或固定栏目？
2. **Categorization：** 在人工定义的新闻类别下，系统能否正确标记未见过的访谈？哪些类别容易出现 false positives 和 false negatives？
3. **Program differences：** 在共同时间范围与一致抽样规则下，不同节目的类别出现比例有什么差别？这些差别是否受到分类错误影响？

对应证据分别是：关键词和原文例子、人工参考上的内容分类指标、冻结模型后的节目类别分布。

**旧结果的使用范围：** 以前的 65.7% accuracy 预测的是节目名称，不是新闻类别。它可作为历史探索记录，不能当成修订项目已经达到的 topic-classification performance。

### 1.3 采用什么方法

| 方法 | 在任务中的作用 |
|---|---|
| LDA | 用 Count matrix 表示一个 document 与多个 latent topics 的关系 |
| NMF | 用 TF-IDF 提取非负关键词因素，辅助解释和命名 |
| LSA | 用 TF-IDF 产生低维表示，检查更广泛的词汇关系 |
| K-means | 在 LSA 表示中检查相似文本群组、异常或重复内容 |

先把这些方法作为互补工具。不要预设某个方法必须在所有指标上获胜，也不要强迫 cluster 对应三个节目。

当前实现是无监督主题发现、人工 topic-to-category mapping，以及 validation threshold 选择。它没有实现带 labeled/unlabeled 联合目标的正式 semi-supervised training。报告中使用 **human-guided categorization**；若老师另外要求具体的 semi-supervised 算法，再增加相应实现和评价。

## 2. 怎样逐条落实 Milestone 1 Feedback

| Feedback | 本项目的修订 | 在 Milestone 2 中体现在哪里 |
|---|---|---|
| Problem 与 question 表述不一致 | 用具体的内容组织问题定义任务，再列研究问题 | 01 Problem Formulation |
| NPR 数据杂乱，应先做约 100 篇 | Pilot 先验证记录结构、清洗和主题解释，再扩大 | 02–05 数据处理流程与反馈回路 |
| 主题质量指标还不够 | 增加适用于各模型的内部指标，说明比较范围 | 08 Exploratory Evaluation |
| 需要 human evaluation 和 external metrics | 建立内容类别参考，报告 precision/recall/F1；条件允许时算 kappa | 09–10 分类开发与评价 |
| 成功证据要服务任务，模型可互补 | 将 topic evidence、分类可靠性和节目比较连接起来 | 07–12 模型用途与 synthesis |
| 需要与 NPR 内容有关的 framework | 建立有领域依据的新闻类别 codebook，并写清边界 | 09 标签形成过程 |
| Learning goals 要对应 syllabus | 将数据处理、表示、建模、评价和沟通目标对应课程原文 | 更新 proposal 时核对 syllabus |

老师没有要求同时实现 LDA、NMF、LSA、K-means 和 BERTopic 的所有变体。基础流程先完成前四者的分工与评价闭环，BERTopic 可作为后续扩展。

Syllabus 尚未提供，因此不要编造课程 learning objective 编号。更新第一份 proposal 时，应复制 syllabus 的真实目标原文，再说明本项目如何落实；Milestone 2 的流程图和说明以本次明确列出的阶段为主。

## 3. Milestone 2 的完整工作流

PDF 与 Word 必须使用相同编号。每一阶段都应能说明：**处理什么、做什么、输出什么、如何决定下一步**。

| 编号与阶段 | 操作与输出 | 检查或迭代 |
|---|---|---|
| 01 Problem Formulation | 定义内容组织问题、研究问题和成功证据 | 输出是否确实回答任务？ |
| 02 Data Collection | 获取原始 CSV；确定三个节目、共同年份、pilot/main 和 split | 样本是否满足条件、数量与覆盖？ |
| 03 Data Cleaning | 删除重复与无关 broadcast material，保存删除记录 | 人工 audit 是否发现误删或残缺？ |
| 04 Data Segmentation | v1：一条 transcript record 一个 document；v2 选项：每篇切成 host→interviewee loops（`segment`），split 继承 parent | 是否混入其他 record 或丢掉后半段？loop 是否跨 split？ |
| 05 Data Preprocessing | Tokenization、lowercasing、stopwords；保留原始与处理版本 | 规则是否删除实质信息或留下格式噪声？ |
| 06 Embedding/Vectorization | Train-only Count / TF-IDF；保存词表并 transform 其他 split | 是否存在数据泄漏？ |
| 07 Exploratory Training | LDA/NMF 候选 K 与多个 seeds；LSA/K-means 的互补视角 | 是否生成可审查的主题与例文？ |
| 08 Exploratory Evaluation and Iteration | 主题质量、内部指标和原文解释 | 必要时回到清洗、表示或模型设置 |
| 09 Classification Development | 形成 codebook，独立标文档，人工映射 topics 到 categories | 标签边界是否清楚，混合主题如何处理？ |
| 10 Classification Evaluation and Iteration | 在 validation 调整；冻结后做 final test | 开发期可迭代；test 不回流调参 |
| 11 Synthesis Project Evaluation | 综合模型表现、覆盖率和错误，判断任务解决到什么程度 | 哪些结论有足够证据，哪些仍不可靠？ |
| 12 Synthesis Data Visualization | 数据摘要、主题证据、分类表现、节目类别比例和错误例子 | 图是否可追溯、标签是否准确、限制是否说明？ |

迭代关系如下。它说明反馈回到哪里，不能用它代替涵盖所有阶段的完整提交图。

```mermaid
flowchart TD
    A["Problem and data preparation 01-06"] --> B["Exploratory models 07"]
    B --> C["Exploratory evaluation 08"]
    C -->|"Revise development settings"| B
    C --> D["Category development 09"]
    D --> E["Validation evaluation 10"]
    E -->|"Refine labels and mapping"| D
    E -->|"Freeze settings"| F["Independent final test 10"]
    F --> G["Project evaluation and visualization 11-12"]
```

**Segmentation 的具体选择：** 归档数据先按 interview/transcript ID 分开，再按 turn order 拼接。主分析保留完整 cleaned transcript。Count/TF-IDF 不需要固定 context window，因此当前 baseline 不统一截取前 400 words，也不做固定长度 chunking。如果以后增加 chunks，应先按 parent ID 划 split，再把 chunk 结果汇总回 parent；`segment` 命令实现了这一扩展，单位是 **host→interviewee loop**：

- 一个 loop = host 的提问/引入 turn(s) + 随后 interviewee 的回答 turns，直到 host 下一次实质发言。speaker label 含 `host` 的视为 host；若一篇没有 host label，则以第一位 speaker 作为 host（`host_source=first_speaker`，在 summary 中计数）。
- host 的短 backchannel（≤ `--backchannel-words`，默认 5 词，如 "Mm-hmm."、"Right."）不开启新 loop。
- 少于 `--min-loop-words`（默认 50 词）的 loop 向后合并（最后一个向前合并），避免 "Thank you." 这类碎片单独成为 document。
- turn 清洗与 v1 完全相同（同一 `clean_turn`），并校验：每篇所有 loops 拼接后必须与 `documents.jsonl` 的 `text` 完全一致，否则报错。
- split 从 parent transcript 继承，一篇的 loops 不会跨 train/validation/test。`fit --unit loop` 只用 train parents 的 loops 训练；`freeze`/`evaluate` 把 loop 的 topic mixture 按词数加权平均回 parent，再做 transcript 级分类（参考标签仍是 transcript 级）。

注意：locked_v1 的 test 已经用过；用 loop 单位训练的模型属于模型变更，正式比较需 locked_v2 与新的 untouched test。

## 4. 数据范围与领域框架

### 4.1 来源和分析单位

使用 [Kaggle INTERVIEW 数据集](https://www.kaggle.com/datasets/shuyangli94/interview-npr-media-dialog-transcripts) 的：

- `episodes.csv`：`id, program, title, episode_date`。
- `utterances.csv`：`episode, episode_order, speaker, utterance`。

将 `episode` 连接到 `id`，依照 `episode_order` 排序。一条 transcript record 是一个 document，可能是 broadcast segment，不一定是一整期节目，也不保证是严格的两人访谈。不要用 `utterances-2sp.csv` 替换完整的 `utterances.csv` 后仍沿用原样本说明。

选择 Morning Edition、All Things Considered、Talk of the Nation，使用共同覆盖的 **2010–2012 年**。原 proposal 的 2010–2019 范围需修订，因为 Talk of the Nation 在此版本中的数据止于 2013 年。

初筛保留有效 program/date、至少 300 个 raw alphabetic tokens、清洗后至少 200 个、至少两个非空 speaker labels 的记录。Raw speaker labels 尚未归一化，不能直接等同于真实人数。English 内容和明显残缺仍需人工审查。

### 4.2 样本和评价 split

| 阶段 | 数量 | 用途 |
|---|---:|---|
| Pilot | 100，三个节目 34/33/33 | 开发清洗、理解数据、制定类别规则 |
| Main train | 1,350 | 包含 pilot；拟合 vectorizer 和 topic models |
| Validation | 100 | 人工标注，开发 mapping 和 threshold |
| Final test | 50 | 冻结后进行独立内容分类评价 |
| Main 总计 | 1,500，每节目 500 | 比较选定样本中的类别分布 |

Pilot 包含在 main training 中，总数仍为 1,500。每节目 train=450；validation 为 34/33/33，test 为 16/17/17，顺序为上面列出的三个节目。每节目内采用尽量一致的 year quotas。

如无法满足规模，可采用第一份 proposal 的最低 900 篇，即每节目 300，train=750、validation=100、test=50，并解释调整。`previous_exploration_ids.csv` 用于排除旧探索样本的 1,500 个 IDs。精确重复先去除；开发中发现的 near-duplicates 应在最终划分前排除或按 parent group 处理。

### 4.3 新闻内容 codebook

领域依据来自 NPR 的新闻与文化内容。下面是**本项目自定义的初始 codebook**，不是 NPR 官方完整分类。它把自动发现的 topics 与终点任务连接起来。

| Code | 内容与边界 |
|---|---|
| POLITICS | 政府、选举、制度、政策、法律案件的实质讨论 |
| WORLD | 国际关系、外交、冲突；仅出现国外地名不够 |
| BUSINESS | 市场、公司、就业、经济政策 |
| HEALTH | 医疗、公共卫生、患者经验和医疗制度 |
| SCI_TECH | 科学研究、工程、技术及其影响 |
| CULTURE | 艺术、书籍、音乐、影视、体育和文化讨论 |
| SOCIETY | 教育、社会议题、社区和有实质内容的个人经历 |
| ENVIRONMENT | 气候、生态、保护、自然灾害及环境政策 |
| OTHER | 有实质内容但 codebook 覆盖不到，需说明原因 |

一篇文档可以有多个类别。建议人工通常标 1–3 个，以文本证据为依据；仅出现一个词或人名不够。比如关于医疗改革的讨论可以是 `POLITICS;HEALTH`。`OTHER` 必须单独使用。不确定案例先记录原因并解决，不能把它们默认为负例或无记录地删除。

脚本目前固定使用这九个 codes。Pilot 中可以完善定义；如果需要合并或更改 codes，必须同步修改 `npr_pipeline.py` 中的 `CATEGORIES`、`LABEL_DEFS`、mapping、标注表和提交文档，再开始正式评价。只改 JSON 或 CSV 不能完成这个改动。

## 5. 安装和运行准备

完整代码包包括 `npr_pipeline.py`、`requirements.txt`、旧样本 IDs、参考 pilot 输出和 `submission/`。从解压后的 `NPR_Milestone_Kit` 目录执行。

### 5.1 本地 Mac 或 Linux

建议 Python 3.12，不需要 GPU：

```bash
cd NPR_Milestone_Kit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python npr_pipeline.py --help
python npr_pipeline.py download --data data
```

若使用特定 Python 版本，把创建环境的 `python3` 改成 `python3.12`。Kaggle 若返回登录页或 403，请登录浏览器下载两个真实 CSV，放入 `data/`。不要把 HTML 登录页改名为 CSV。完整 utterances CSV 约 730 MB，第一次下载和扫描需要时间。

### 5.2 Colab

上传并解压完整代码包，将 CSV 放到 `data/`，或者让 `--data` 指向 Drive 的实际目录：

```python
%cd /content/NPR_Milestone_Kit
%pip install -r requirements.txt
!python npr_pipeline.py --help
```

后续终端命令在 Colab 中前面加 `!`。及时把 `outputs/`、人工标注和冻结设置存入 Drive。

所有下列 `--out` 假定是第一次运行。脚本会拒绝覆盖已有实验或标注文件。继续旧工作时读取现有输出；更改实验时用新版本目录，并同步修改后续路径。

## 6. 先完成 100 篇 pilot

### 6.1 抽样和清洗

```bash
python npr_pipeline.py prepare --data data --out outputs/pilot --size 100 --start 2010 --end 2012 --seed 2026 --exclude previous_exploration_ids.csv
```

| 输出 | 检查内容 |
|---|---|
| `outputs/pilot/sample_counts.csv` | 总数100，节目数量34/33/33 |
| `outputs/pilot/manifest.csv` | IDs、年份、长度等，保存以便复现 |
| `outputs/pilot/data_summary.json` | Eligibility、exact dedup 和词数摘要 |
| `outputs/pilot/cleaning_audit.csv` | 原文、清洗文本、删除的示例 |
| `outputs/pilot/documents.jsonl` | 保留完整 pilot 文本供建模与阅读 |

脚本已经实现 HTML 清理、部分 promo/contact turn 过滤、显式节目名与 host full names 的清除、指定 stage directions/URL 处理，以及 exact duplicate 检查。它没有自动完成人工语言/完整性检查、speaker identity 归一化、near-duplicate 聚类或 lemmatization。

**你需要做的 audit：** 先读导出的15篇（每节目5篇），再从其他 pilot 记录随机读15篇。逐项检查是否保留实质内容、是否误删整段讨论、是否残留固定栏目噪声、是否明显残缺或重复。把真实 IDs、问题、决定与理由记入自己创建的 `outputs/pilot/audit_notes.csv`。

发现问题后，只在 development 中改规则，输出到例如 `outputs/pilot_v2`，并记录原因。不要用最终 test 的内容来设计 stopwords 或过滤条件。主分析保留全篇，不统一删除开头/结尾若干 turns。

### 6.2 训练并生成探索性输出

```bash
python npr_pipeline.py fit --documents outputs/pilot/documents.jsonl --out outputs/pilot_models --topics 6 8 --seeds 0 1 2 3 4 --iterations 20
python npr_pipeline.py report --fit outputs/pilot_models --out outputs/pilot_report
```

可先另用 `--out outputs/pilot_quick --seeds 0 --iterations 10` 检查环境；一个 seed 的 quick run 不能支持五种初始化的 stability 结论。

| 输出文件，位于 `outputs/pilot_models/` | 用途 |
|---|---|
| `topic_keywords.csv` | 每 topic 的 top-10 words 和 NPMI |
| `topic_examples.csv` | 每 topic 三篇高权重训练例文 |
| `topic_metrics.csv` | 每模型、K、seed 的质量指标 |
| `complementary_metrics.json` | LSA 与 K-means 内部指标（含所选 k 与选择规则） |
| `kmeans_selection.csv` / `.png` | 各 k 的 silhouette、inertia、seed stability |
| `kmeans_clusters.csv` / `kmeans_examples.csv` | cluster 关键词、规模、节目分布与代表例子 |
| `topic_quality.png` | NPMI 在 seeds 上的均值和标准差 |
| `topic_category_map.template.json` | 人工 mapping 空模板 |
| `pilot_labels.template.csv` | 不含模型预测的人工标注模板 |
| `artifacts.joblib` | 自己生成的 fitted vectorizer 和 models |

`outputs/pilot_report/answers.md` 只提供已计算指标和待解释的问题，不会代替人工阅读。

### 6.3 怎样评价并迭代

| 指标 | 解释与适用范围 |
|---|---|
| Document-level NPMI | 以同一 document 中的词共现计算；不是 sliding-window `c_npmi` 的直接复现 |
| Topic diversity | Top-10 中 unique words / 全部 top words；与 coherence 一起判断 |
| Topic stability | 同K不同seeds的top-10集合经Hungarian matching后的Jaccard；不跨K直接匹配 |
| NMF reconstruction error | 在同语料、同 TF-IDF 表示的 NMF 之间解释 |
| LDA validation perplexity | 在同词表、同validation的LDA之间解释；pilot无validation时为空 |
| LSA reconstruction/variance | 检查低维表示保留的信息 |
| K-means cosine silhouette | 在该LSA表示中检查cluster分离，不用来直接评价LDA/NMF |

NPMI 在 training documents 上计算，属于内部描述。不要把不同模型的 reconstruction error、perplexity、silhouette 数值放在同一标尺上排名。

然后阅读 topic 的关键词和三篇例文，标记：实质主题、背景/格式因素、混合或难以解释的因素。结合可解释性、diversity、stability 和任务用途选择后续配置，并记下理由。优先修复数据问题，不先无限增加 K。当前脚本的 LSA 最多50维。K-means 的 cluster 数由 **cosine silhouette** 决定：`fit --kmeans-k`（默认 2–150 的 18 个候选）在 **training** LSA 表示上逐个试，行向量先 L2-normalize（近似 cosine/spherical K-means），每个 k 跑所有 `--seeds`，取平均 silhouette 最高的 k（并列取较小 k）。候选范围必须足够宽：本数据上 silhouette 一直升到 k≈40 之后才出现峰值（main train：loop 单位 k=50，0.196；document 单位 k=60，0.339，与 k=50 的 0.337 几乎并列），若最高值落在候选上限会打印 warning。可选 `--kmeans-rule stable`（只在 seed ARI ≥ `--kmeans-min-ari` 的 k 中取 silhouette 最高者）。同时输出 inertia（elbow）、ARI 与最小 cluster 大小供人工判断（`kmeans_selection.csv/png`），以及每个 cluster 的 centroid 关键词和最近的 3 个例子（`kmeans_clusters.csv`、`kmeans_examples.csv`）。高维文本的 silhouette 普遍很低（<0.2），最终是否采用该 k 要结合 cluster 内容并记入 decision log。

### 6.4 Pilot 阶段现在可以写什么

可以回答数据是否可用、清洗规则是否保留实质内容、哪些是候选主题，以及哪种方法提供了有用视角。例如：

> The pilot identified candidate themes including [actual themes]. Topic [ID] contained [keywords], and records [IDs] supported its interpretation as [subject]. Topic [ID] mainly captured [broadcast format], which led to [a documented development revision].

所有方括号必须用真实证据替换。此时尚未完成独立的内容分类测试，不能填入预测的 F1。

## 7. 人工标签与分类模型怎样形成

这里有两项不同的工作：**给文档制作 human reference labels**，以及**将模型 topics 映射到新闻类别**。不能把后者的预测直接复制成前者的 gold。

### 7.1 文档标注

在 pilot 中用少量文档试用 codebook，明确边界案例。标注表保留以下列：

| 列 | 内容 |
|---|---|
| `id` | 原始 ID，不更改 |
| `title`, `text` | 阅读材料；label 应由 transcript 支持，不仅凭 title |
| `categories` | 英文 codes 用分号分隔，例如 `POLITICS;HEALTH` |
| `status` | `pending`、`uncertain` 或完成后的 `complete` |
| `evidence` | 简短原文证据、位置或有依据的描述 |
| `notes` | 边界案例、理由和需讨论的问题 |

保存为 UTF-8 CSV，避免改动 ID。脚本要求正式评价中的每条记录完成标注并有 evidence，不能将空值当成负例。Pilot labels 只服务开发，不当作 final test。

### 7.2 Topic mapping

从实际模型的 `topic_category_map.template.json` 复制一个可编辑版本。为每个 topic 阅读关键词与训练例文后，填零个、一个或多个 category codes：

- `["POLITICS"]`：该 topic 有清楚的政治内容依据。
- `["HEALTH", "SCI_TECH"]`：存在两个可解释的内容方面。
- `[]`：明确忽略的 format-only/background factor。

保留所有实际 topic IDs。不同模型的同一编号不意味着同一主题，main refit 后也必须重新审查编号。

脚本的分类规则是：归一化文档的非负 topic weights，将映射到同一 category 的 weights 相加，超过该模型 threshold 的 categories 作为输出。没有类别超过 threshold 时返回 `OTHER`；有实质类别时不同时保留 `OTHER`。这些是模型 scores，不是校准后的概率。

**分工：** 脚本生成候选主题、例文和空表；你或其他人工评阅者决定 codebook、gold 和 mapping。若用 AI 协助解释，记录其参与；AI labels 不能被描述为独立 human annotations。

## 8. Main 数据和 validation 开发

本节是完整研究路线。本次 Milestone 2 可以把它作为清晰的后续计划描述。

### 8.1 扩大样本，保留 pilot 在 train

```bash
python npr_pipeline.py prepare --data data --out outputs/main --size 1500 --start 2010 --end 2012 --seed 2026 --exclude previous_exploration_ids.csv --include-pilot outputs/pilot/documents.jsonl
```

确认 `sample_counts.csv` 为 train=1350、validation=100、test=50，总计1500，每节目500。若用了经过审查的 `pilot_v2`，替换对应路径。若更改过 preparation 规则，必须确认所有 included pilot 仍满足新规则。

不要阅读 `documents.jsonl` 中的 test 文本。脚本的 main cleaning audit 不导出 test，但完整 JSONL 仍含 test；让 coding agent 工作时也应按 split 限制读取。

### 8.2 在 main train 上重新拟合

```bash
python npr_pipeline.py fit --documents outputs/main/documents.jsonl --out outputs/main_models --topics 8 --seeds 0 1 2 3 4 --iterations 20
```

这里的 K=8 是命令示范，应先根据 pilot 选择并记录；如最终选K=6，下文的 model key 也要同步改为 `*_k6_seed0`。Vectorizer/topic model 只 fit train；validation 只 transform，LDA 在其上计算 perplexity；test 不参与拟合。

当前每方法首个 seed（上述命令为0）是固定分类候选，其他seeds衡量stability，不根据test选择“最佳seed”。Main 输出的 `pilot_labels.template.csv` 名称沿用原脚本，但其内容是main训练记录；正式validation标注请使用下一条命令，不要误以为需要给全部train制作gold。

### 8.3 制作 validation gold，审查 main mapping

```bash
python npr_pipeline.py annotation --documents outputs/main/documents.jsonl --split validation --out outputs/main/validation_labels.csv
cp outputs/main_models/topic_category_map.template.json outputs/main_models/topic_category_map.json
```

人工完成100条 validation labels，并填写 main models 的 mapping。即使K没变，也不能直接套用pilot的topic编号。

可以根据 validation 的 FP/FN 完善类别定义或 mapping，再进行开发评价。Preprocessing/词表的探索修改应有单独版本并重新训练，所有改动在freeze之前完成。不要让 test 参与这些决定。

### 8.4 冻结设置和阈值

```bash
python npr_pipeline.py freeze --documents outputs/main/documents.jsonl --fit outputs/main_models --mapping outputs/main_models/topic_category_map.json --labels outputs/main/validation_labels.csv --models nmf_k8_seed0 lda_k8_seed0 --out outputs/locked_v1
```

如只完成一个模型的mapping，就只传那个model key，不将空模板当成已审查的分类器。

脚本在validation上从0.10、0.15、0.20、0.25、0.30、0.40、0.50选择threshold，以supported-union macro-F1为选择指标。它保存模型、文档划分、mapping、阈值和hashes。`locked_v1` 是之后评价的固定输入。

## 9. 冻结后才进行 final test

### 9.1 导出并人工标注50篇

```bash
python npr_pipeline.py annotation --documents outputs/locked_v1/documents.jsonl --split test --out outputs/main/test_gold.csv
```

依据已固定的codebook阅读并完成gold，不看预测后再决定参考答案。有两位标注者时，分别保存讨论前的 `test_raterA.csv` 和 `test_raterB.csv`，再通过讨论形成 `test_gold.csv`。

只有一位标注者时，报告single-annotator reference，kappa为N/A。不要把复制的一份表当成第二位rater，也不要用模型输出代替human gold。

### 9.2 选择下面一种评价方式，只运行一次

**一位标注者：**

```bash
python npr_pipeline.py evaluate --lock outputs/locked_v1 --labels outputs/main/test_gold.csv --out outputs/final_eval
```

**两位独立标注者：**

```bash
python npr_pipeline.py evaluate --lock outputs/locked_v1 --labels outputs/main/test_gold.csv --rater1 outputs/main/test_raterA.csv --rater2 outputs/main/test_raterB.csv --out outputs/final_eval
```

然后生成摘要：

```bash
python npr_pipeline.py report --fit outputs/main_models --evaluation outputs/final_eval/evaluation.json --out outputs/final_report
```

模型分数对adjudicated gold计算；kappa对讨论前A/B计算。Multi-label下按每category的yes/no计算kappa。若某类别在两位rater中都是同一常数，kappa记N/A。

### 9.3 指标和错误的解释

| 指标 | 回答什么 |
|---|---|
| Micro precision/recall/F1 | 汇总所有类别决策的整体表现 |
| Fixed-codebook Macro-F1 | 对九个固定类别F1等权平均；同时报告哪些类别缺少正例 |
| Supported-union Macro-F1 | 在gold或prediction出现过的类别上平均；它是validation选择指标，和固定codebook版本分开报告 |
| 每类别precision/recall/F1/support | 哪些类别可用，哪些只有很少证据 |
| 每类别FP/FN | 错误来自误加类别还是漏掉类别 |
| Inter-rater Cohen’s kappa | 人工参考本身的一致性，不替代模型F1 |

内容类别baseline预测validation中最常见的类别，不使用“三个节目所以随机33.3%”作为该任务基线。

比较节目主题时，FP会夸大类别出现率，FN会漏掉内容，因此先用F1同时考虑precision和recall，再逐类检查错误。只有50篇test，罕见类别可能没有足够正例，小幅模型分差不支持直接声称统计显著性。脚本没有自动进行显著性检验或final-F1 bootstrap。

测试结果不返回调参回路。若之后修改模型，应使用新的untouched test，或明确将已看过的测试数据重新归为development。

## 10. 怎样从输出获得研究问题的答案

### 10.1 Topics 的答案

读取 `outputs/main_models/topic_keywords.csv` 和 `topic_examples.csv`，结合人工阅读，给出有实质内容依据的主题名称、关键词与真实文档IDs。背景因素另列，不为了凑主题数量强行命名。

NPMI/diversity/stability说明模型性质，不能独自证明某topic对应真实新闻类别。每个最终报告的主题至少使用三篇审查例文解释其含义。

### 10.2 Categorization 的答案

读取：

- `outputs/final_eval/evaluation.json`：整体与逐类别指标。
- `*_category_metrics.csv`：precision、recall、F1、support、FP/FN。
- `*_predictions.csv`：每条test的gold、prediction与是否完全一致。

说明reference由谁制作、test有多少条、采用哪个macro-F1定义、相对baseline如何。选正确、false-positive和false-negative的真实文档例子解释；缺乏正例的类别明确标出。

### 10.3 Program differences 的答案

读取 `*_predicted_program_prevalence.csv` 和 `*_program_topics.png`。它们对冻结模型在整个选定main样本中的**预测类别出现率**做分组比较。

一个document可有多个类别，因此各类别比例之和可以超过100%。这些不是全部文档的人工gold prevalence，也不是全NPR内容的总体估计。图中含train记录，所以属于样本内描述；分类可靠性由独立test另行支持。解释某类别的节目差别时，同时考虑该类别的precision/recall、segment长度与抽样限制。

### 10.4 一段可填写的英文结果结构

> We analyzed [N] transcript records from [programs] during [years]. The retained themes included [human-reviewed subjects], supported by [keywords and record IDs]. On [test n] independently annotated held-out records, [method] achieved micro-F1 [value] and fixed-codebook macro-F1 [value], compared with [baseline]. Its main errors involved [categories and FP/FN evidence]. Within the selected sample, the frozen model predicted higher [category] prevalence in [program], subject to [classification and sampling limitations].

没有测得的项目保留pending；不要为了填段落编造分数。`outputs/final_report/answers.md` 只整理已有指标和解释问题，仍需要你的证据判断。

## 11. 怎样完成 Milestone 2 的两份文档

### 11.1 PDF 的制作和检查

`submission/NPR_Milestone2_Workflow.pdf` 已提供三页初稿：

1. 完整的01–12总流程，以completion evidence结束。
2. 数据处理、document边界与split子流程。
3. Codebook、validation迭代、freeze和independent test子流程。

若修改研究设计，可用PowerPoint、Slides或矢量绘图工具重画并导出PDF。保留清楚的箭头方向和步骤编号。不要把大量解释文字塞进每个box；复杂步骤在子流程中展开。

### 11.2 Word 每一步写什么

`submission/NPR_Milestone2_Workflow_Description.docx` 是对应的英文说明初稿。每步可采用：

> **Purpose.** What this stage contributes to the project.  
> **Action.** What I will do and which inputs I will use.  
> **Output and check.** What it produces and how I will decide whether to revise or proceed.

使用连贯、简洁的说明，不必机械保留这三个小标题。应写清具体选择，例如不是只写“preprocess”，而是说明tokens、stopwords和保持相同规则的原因。尚未完成的工作使用planned/future tense。

### 11.3 成功标准分两层

| 层次 | 要提供的证据 |
|---|---|
| Model outcomes/performance | 可解释主题；coherence/diversity/stability与适用的内部指标；相对内容类别baseline的held-out F1/precision/recall/support；FP/FN分析 |
| Big picture project success/completion | 以文档证据组织主要新闻内容；判断哪些节目比较可信；报告OTHER覆盖与弱类别；保存可复现流程和局限 |

没有预先规定的课程F1门槛时，不编造一个“老师要求的准确率”。可以把超过baseline作为支持自动分类有用性的证据；若未超过，项目仍应如实解释方法的局限，不能把较弱模型包装成已可靠解决问题。

### 11.4 提交前 checklist

- [ ] 两份文件从同一个problem formulation出发，使用相同的01–12编号。
- [ ] 数据来源、分析单位、节目、年份、pilot/main关系和split一致。
- [ ] Cleaning、segmentation、preprocessing和vectorization分别说明。
- [ ] 探索训练和探索评价有具体指标及反馈回路。
- [ ] Classification development解释标签怎样形成、由谁标注、怎样映射。
- [ ] 分类评价包含validation迭代、freeze和independent test。
- [ ] 结尾包含model outcomes和project-level completion evidence。
- [ ] Visualizations具体对应研究问题，并说明比例与权重的含义。
- [ ] 未完成的标注和最终评价写为计划，未把旧program accuracy当主题分类成绩。
- [ ] PDF标签、箭头、字体可读；Word解释所有阶段；最终文件分别为PDF和DOCX。

脚本不自动生成或改写PDF与Word：`submission/` 中的是已准备的workflow稿。若运行结果或设计变化，需要人工或另行编写文档生成流程更新它们，不能假设执行 `report` 就会产生课程要求的两份文件。

## 12. 下一步与复现记录

### 12.1 只完成当前 Milestone 2

1. 读第1–4节，确认范围、codebook与标注工作量可执行。
2. 对照第2节，检查第一份feedback是否已落实到workflow。
3. 检查 `submission/` 中PDF和Word，按第11节统一修改设计与文字。
4. 提交这两份文件。Pilot输出可辅助说明可行性，但不能替代完整workflow。

### 12.2 继续获得完整研究结果

依次执行第5–9节，在需要human audit/gold/mapping的地方完成真实人工工作，再用第10节生成结果解释。保留notebook、样本IDs、设置、iteration log、codebook、原始标注和adjudication记录。

包内 `reference_pilot/` 是之前实际跑过的100篇探索性输出，不含全文或fitted models，也没有human-validated final F1。要在自己的环境复现，请重新运行；不要把reference表当成你已经完成了人工审查的证明。

如果将任务交给coding assistant，应让其先检查脚本与现有outputs，只运行尚未完成的自动步骤；遇到human gold或人工mapping时提供空表和待判断材料，不自行生成后声称是human labels。不得读取final test来优化前面的流程。

### 12.3 常见问题

| 情况 | 处理 |
|---|---|
| Kaggle为HTML/403 | 浏览器登录下载真实CSV，检查列名 |
| ModuleNotFoundError | 激活环境，用相同python执行pip安装 |
| Output already exists | 读取已有输出，或为变更使用新版本目录并统一后续路径 |
| 样本不足 | 核对完整CSV、年份与eligibility；若调整范围/样本量，记录理由 |
| Stability为空 | 只跑了一个seed；正式运行用五个seeds |
| Pilot perplexity为空 | Pilot没有validation；main才有该指标 |
| NMF未收敛 | 在development检查迭代限制和拟合，不静默忽略警告 |
| Annotation incomplete | 解决pending/uncertain，补证据，不把空值当负例 |
| Map/model key不匹配 | 使用实际模型template中的完整keys，不猜topic编号 |
| 几乎全部OTHER | 先查mapping是否仍为空、类别覆盖和validation threshold；不在test上调 |
| Kappa不可用 | 核对是否真的有两位独立rater、标签是否为常数 |

### 12.4 Sources

- [INTERVIEW dataset](https://www.kaggle.com/datasets/shuyangli94/interview-npr-media-dialog-transcripts)
- [Majumder et al., EMNLP 2020](https://aclanthology.org/2020.emnlp-main.653/)
- [National Public Media program/topic descriptions](https://www.nationalpublicmedia.com/programs/)
- [scikit-learn decomposition](https://scikit-learn.org/stable/modules/decomposition.html)

本README的课程要求来自你提供的Milestone 1 feedback和Milestone 2原文。时间范围、模型设置和标注规模是本项目的设计选择，不应写成老师规定的唯一做法。
