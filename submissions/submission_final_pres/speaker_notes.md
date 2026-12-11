# Speaker notes — What do NPR interviews talk about?

## Slide 1 · Title

SAY (about 60 seconds):
Public radio is one of the places where Americans hear long-form conversation about the news, and NPR has archived thousands of these interviews as transcripts. That archive is far bigger than anyone could read, so the question “what does each program actually talk about?” has no easy answer.

That matters for society for two reasons. First, listeners and researchers deserve to know how coverage differs: whether a morning news show and a call-in show give the same attention to wars, the economy or science. Second, an automatic method has to tell real subjects apart from show format, like caller greetings or a weekly segment. Otherwise it reports format as if it were news. [Point to the dashed “hi · caller · line” tag.]

For my education, this project took me through the whole toolkit of the course: word-count models like LDA and NMF, transformer models like BERTopic, and zero-shot classification. It also taught me to judge models honestly, with held-out data, coherence scores and reading the actual text. The same workflow can be reused on any collection of interviews, from news archives to patient interviews in health research.

结构（中文）：
第 1 段：问题来源。transcript 太多，人读不完。
第 2 段：对社会的意义。(1) 公众有权知道不同节目报道重心的差异；(2) 自动方法必须分清“新闻主题”和“节目形式”，否则会把 call-in 寒暄当成新闻。讲到这里指向右边虚线标签。
第 3 段：对学习的意义。从 bag-of-words 到 transformer 的完整工具链，加上诚实的评估习惯；方法可迁移到其他访谈数据（呼应组员 Abhinav 的医疗访谈项目）。
页面信息：DATASET 的 1,350 / 100 / 50 是按 transcript 划分的 train / validation / test；一个 loop = 一次主持人提问加嘉宾回答。

## Slide 2 · BERTopic

SAY (about 60 seconds):
BERTopic groups loops by meaning instead of by word counts. Each loop is turned into a sentence embedding, UMAP squeezes it down to five dimensions, HDBSCAN finds dense groups, and c-TF-IDF picks the words that describe each group. I never set the number of topics: HDBSCAN decides it. I only set the smallest allowed cluster. At 50 loops I get 44 topics with the highest coherence of any model so far, 0.31 against 0.26 for NMF and 0.14 for LDA. Coherence matters because a topic model only gives me a list of words, and that list is useful only if a person can read it as one subject. I have no correct answer for topics, so coherence is my main quality check. I measure it with NPMI: how much more often a topic’s top words appear in the same loop than chance would predict. I use it because it scores LDA, NMF and BERTopic in exactly the same way, and it is the automatic score that agrees best with human judgments of topic quality. The topics are much finer: Syria, Libya, Egypt, Iran, Pakistan and Israel–Gaza each get their own topic. And unlike LDA and NMF, there is no call-in or introduction topic: format talk is either attached to what it is about or left out as an outlier. The program pattern is the same as before: foreign crises show up in Morning Edition, music in All Things Considered, science in Talk of the Nation.

含义（中文）：
- SBERT (all-MiniLM-L6-v2)：把每个 loop 变成一个 384 维向量，意思相近的 loop 向量也相近。和 LDA/NMF 不同，它看的是语义，不是数词。
- UMAP：把 384 维降到 5 维，同时保留“谁和谁近”的结构，方便聚类。
- HDBSCAN：基于密度的聚类，不需要事先给 K，topic 数量由数据决定；太稀疏、不属于任何簇的 loop 被标成 outlier（topic −1）。
- c-TF-IDF：把同一个 topic 的 loops 合成一篇“伪文档”，找出在这个 topic 里常见、在其他 topic 里少见的词，作为 topic 关键词。
- Min cluster size：一个 topic 至少要有多少个 loop。我们唯一调的参数。25 → 116 个 topic，50 → 44 个，100 → 22 个，200 → 只剩 3 个。选 50，因为 mean NPMI 最高（0.31），类似前面用 NPMI 曲线选 K 的逻辑。
- Outliers 38%：这些 loop 没被分进任何 topic。核对过：call-in、sign-off 等 format loops 和泛泛的对话更常被归为 outlier（约 43–45%），实质主题的 loops 约 34%。所以 BERTopic 没有单独的 format topic，但它把将近四成的数据放在一边，这是代价。
- 为什么 topic coherence 重要：
  (1) Topic model 的输出只是一串词。只有当这些词一起读起来像“同一件事”，这个 topic 才能被解释、被命名、被用来回答“节目在讲什么”。不 coherent 的 topic（例如 people·lot·say）对研究问题没有用。
  (2) Topic 没有标准答案（没有 ground truth），不能算 accuracy，所以 coherence 是我们主要的无监督质量检查。
  (3) 模型自带的目标不能代替它：Chang et al. 2009（“Reading Tea Leaves”）发现 held-out perplexity 更好的 LDA，人反而觉得 topic 更难懂。NMF 的 reconstruction error 也是一样，只说明拟合得好，不说明好读。
- NPMI 定义：NPMI(wᵢ,wⱼ) = log[P(wᵢ,wⱼ) / (P(wᵢ)P(wⱼ))] ÷ (−log P(wᵢ,wⱼ))。P 是在 12,176 个训练 loops 里，出现该词（或两个词同时出现）的 loop 比例。范围 −1 到 1：1 = 总是一起出现，0 = 和随机一样，−1 = 从不一起出现。一个 topic 的 NPMI = top-10 词 45 对的平均。
- 为什么选 NPMI 这个指标：
  (1) 和人的判断最一致：Lau et al. 2014 比较了多种自动指标，NPMI 和人对 topic 可解释性的打分相关性最高。
  (2) 模型无关：只需要 top words 和语料，不依赖模型内部的概率。LDA（概率）、NMF（矩阵分解）、BERTopic（embedding 聚类）目标完全不同，NPMI 是唯一能放在同一把尺子上比较的分数。
  (3) 归一化：普通 PMI 没有上下界，而且偏向罕见词（两个罕见词偶然一起出现一次 PMI 就很高）。NPMI 固定在 −1 到 1，不同 topic、不同模型之间可以直接比较。
  (4) 局限：NPMI 只看共现，不看 topic 是否有意义。重复内容也能抬高分数（如 Freud/cocaine 重播 topic）。所以我们同时读 topic 词和例句，不只看分数。
- 括号里的数字是该 topic 的 NPMI，和 LDA/NMF 用的是同一个计算方法，所以可以直接比。
- 柱状图：每个节目的 loops 中，属于这个 topic 的比例。Pakistan 在 ME 是 3.0%、TOTN 只有 0.3%；Music 在 ATC 是 8.7%；Space & science 在 TOTN 是 2.8%、ME 只有 0.2%。和 LDA、NMF 的结论一致：ME 偏国际硬新闻，ATC 偏文化，TOTN 偏科学与对话。
- 一个小问题：有一个 topic（Freud、cocaine）是同一期节目重播造成的重复内容，和之前发现的 near-duplicate 一致。

## Slide 3 · Zero-shot classification

SAY (about 60 seconds):
Topic models discover topics, but my project also wants each transcript labelled with news categories. Zero-shot classification does that without any training: I give a pretrained model my eight codebook categories and let it decide. I tried both approaches from class. With natural language inference, every loop is a premise and each category becomes a hypothesis, “This conversation is about science and technology”; a transcript gets a category if any loop entails it strongly. With latent embeddings, I compare each loop to a short description of each category and pick the closest one. On the same 50 test transcripts, both zero-shot methods beat the topic-model pipeline, especially on macro-F1, because they never miss a whole category. They make different mistakes: the embedding method is very precise but gives only one label, while NLI finds more labels but over-calls health and environment. These are small numbers, 50 transcripts, scored against labels written by an LLM, so I read them as a strong hint rather than a final result.

含义（中文）：
- Zero-shot classification (ZSC)：不训练，直接用预训练模型加我们事先给的标签（a priori labels，也就是 codebook 的 8 个类别）来分类。和 LDA/NMF/BERTopic 不同，它不“发现” topic，只把文档归到给定的类别。
- NLI（natural language inference）：模型判断 premise（一个 loop）是否“蕴含”hypothesis（“This conversation is about {label}.”），输出 entailment 概率。我们对每个类别各问一次，所以一篇可以有多个类别（multi-label）。一篇 transcript 取它所有 loops 中的最大 entailment，≥ 0.8 就给这个类别。“取最大值”和阈值 0.8 都只在 100 篇 validation 上选出，没有用 test 调。
- Latent embedding：用 MiniLM 把 loop 和每个类别的描述（codebook 定义）都变成向量，算 cosine 相似度，按 loop 长度加权平均到整篇，最高的那个类别胜出。完全没调参数。
- Micro-F1：把所有类别的判断放在一起算，常见类别影响大。Macro-F1：每个类别单独算 F1 再平均，小类别和大类别权重一样。
- 为什么 macro-F1 提升最多：之前 LDA/NMF 是先找 topic 再人工映射到类别，K = 8 时有些类别根本没有对应 topic（NMF 没有 HEALTH、SCI_TECH、ENVIRONMENT，LDA 没有 CULTURE、SOCIETY），这些类别 F1 = 0，把 macro 拉低。ZSC 每个类别都有，所以没有这种“覆盖空缺”。
- 两种方法的错误不同：embedding 只给一个标签，precision 0.86 很高，但 recall 只有 0.52（很多 transcript 本来有两三个类别）。NLI 可以给多个标签，recall 0.70，但会过度预测：HEALTH 预测了 19 次（真实 7 次），ENVIRONMENT 预测了 16 次（真实 3 次）。
- 需要谨慎：test 只有 50 篇；reference labels 是 Claude 生成的，不是人工标注，所以 F1 衡量的是和 LLM 应用 codebook 的一致程度；这 50 篇 test 在 v1 评估时已经用过一次，不过 ZSC 本身没有在它们上面训练或调参。
- 和课程的联系：课件说 ZSC 很依赖 label 的质量，最好先用 topic model 探索出该有哪些 label。我们的流程正是这样：LDA/NMF/BERTopic 帮我们看清数据里有什么，codebook 类别再交给 ZSC 来分类。
