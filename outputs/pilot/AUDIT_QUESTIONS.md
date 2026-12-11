# Pilot cleaning audit — 30 份文档（README §5.2）

表格：`outputs/pilot/audit_sheet.csv`（UTF-8，Excel 可直接打开）
- `A_cleaning_audit_5_per_program`：15 篇，即 cleaning_audit.csv 里每个节目 5 篇
- `B_random_15`：从剩余 pilot 中随机抽 15 篇（seed 2026）
- 清洗后正文共约 4.5 万词。阅读 `clean_text`；判断是否误删时，对照 `raw_text` 和 `removed_examples`。

每篇回答下面 5 个问题，在对应列填 `yes` / `no` / `unsure`，必要时加一句说明。

| 列 | 问题 | 什么时候填 yes |
|---|---|---|
| Q1_news_interview_content | 这是想分析的新闻/访谈内容吗？是否是英文、内容大体完整？ | 是可用的新闻或访谈内容。填 `no` 表示残缺、非英文或无法解释 |
| Q2_promo_removed_substantive | promo 规则是否误删了包含实质讨论的整段？（看 `removed_examples` 与 `raw_text`） | 被删掉的 turn 里有听众来信、实质讨论等内容 |
| Q3_residual_format_or_names | 清洗后是否仍有节目名、电话、主持人或撰稿人介绍、固定栏目片头主导文本？（如 "Political Junkie" 片头、Kenneth Turan） | 这类内容明显影响了文本 |
| Q4_fragment_or_length_issue | 这条 record 是否只是节目片段？长度差异是否反映的是片段粒度，而不是内容？ | 存在片段或长度方面的问题 |
| Q5_near_duplicate | 是否像重播或轻微改写？（hash 只能去掉完全重复） | 在 30 篇中或凭印象见过几乎相同的内容 |

最后三列：
- `issue`：问题类型。可用值：`ok`、`promo_removed_substantive_text`、`residual_boilerplate`、`contributor_name_left`、`fragment`、`non_english`、`near_duplicate`、`other`
- `decision`：`keep_rule` / `revise_rule` / `exclude_record`
- `reason`：一句话理由，写具体证据（引用原文片段）

## 读完后需要做的决定
1. 误删（Q2=yes）有多少篇？如果频繁，就把 promo 规则改成删句子而不是删整个 turn，生成 `pilot_v2`。
2. 残留栏目或人名（Q3=yes）是否主导某些文档？如果是，就在停用短语里加入撰稿人名或片头文本。
3. 如果有任何 `revise_rule`，就要重建 `pilot_v2` → `main_v2` → 重新拟合，并新建 `locked_v2`。注意：`locked_v1` 的 test 已经用过，v2 需要一批新的、没看过的 test（README §8.4）。
4. 如果全部是 `keep_rule`，就在报告里写明：30 篇人工 audit 支持保留 v1 规则，并给出发现的局限。

这一步由你本人阅读和填写。不要把 AI 的自动筛查结果（decision_log.md D1/D3）写成人工 audit 的结论。
