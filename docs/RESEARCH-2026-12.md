# Research for the minimum version (December 2026)

**Status:** runs A and B of the research, plus the parent's decision log (section 5). Not a decision record on its own; section 5 holds the decisions. Runs A and B were written by research subagents (Haiku 5.5, `xhigh`), one after the other.
**Date:** 9 December 2026 (planned date). Run A and run B sources were read on 10 December 2026, not 9 December; each source line gives its own read date.
**Method:** sources were found by web search, then read through WebFetch, which returns a summary from a small model rather than the page text. Claims were checked against the primary page where the fetch allowed. A claim that rests on a search snippet, an aggregator or an unconfirmed summary is marked **UNVERIFIED**. Smucker, Allan and Carterette (2007) and Sakai's topic-set-size work were named in the brief but could not be read in full (ACM returned 403; a Springer login redirect blocked Sakai; the saved Smucker PDF could not be rendered), so neither is cited. No data files or models were downloaded, and no file other than this one was changed.

**How to read it:** **UNVERIFIED** marks a claim not confirmed on its primary page. Strength ratings are defined in the shared rules: **Strong** (well evidenced by primary sources and applies directly at this scale), **Moderate** (credible and partly applies, or applies with caveats), **Weak** (plausible but thinly evidenced, or does not apply at this scale). Ratings are for the argument, not for whether this project agrees with it.

## 1. Questions the plan depends on

- **Q1. Statistical power with 60 to 80 questions.** How to report uncertainty and compare retrievers on the same questions. Plan sections 4 (evaluation metrics), 5 (Tue 15 Dec runner and byte-identical output) and 6 (results table).
- **Q2. Synthetic versus human-written questions.** Where generated queries agree with human queries and where they bias results. Plan sections 3 (stress slice and why the owner writes the questions) and 4 (stress slice metrics).
- **Q3. LLM-as-judge pitfalls.** Why the supported-answer check is deterministic and what it cannot measure. Plan sections 1 (template answer step), 4 (supported-answer rate) and 7 (LLM answers later).
- **Q4. Abstention and the no-match decision.** How to set and report the threshold without overfitting. Plan sections 1 (answer step), 4 (no-match accuracy, owner's hand-written part) and 5 (owner chooses by 14 Dec).
- **Q5. Matryoshka truncation and the query instruction.** Expected loss at 256 dimensions, renormalisation, and what the Qwen3-Embedding material says. Plan sections 1 (open items a and b), 4 (256-dimension configuration) and 8.
- **Q6. Reproducibility of embeddings across CPU and GPU.** Whether byte-identical vectors are expected, and how this affects a byte-identical `results.json`. Plan sections 1 (hardware, CPU default) and 5 (Tue 15 Dec gate).
- **Q7. Filtered approximate nearest-neighbour search in pgvector.** Whether an HNSW index with a WHERE clause returns k rows, and whether an exact scan should be the reference. Plan sections 1 (vector retriever) and 4 (recall@k).
- **Q8. Hybrid search and reciprocal rank fusion.** Whether fusing keyword and vector lists helps, and which fusion method. Plan sections 1 (keyword retriever) and 7 (hybrid is in the full-version backlog).
- **Q9. Self-query and text-to-SQL retrievers versus rule-based parsing.** Accuracy, cost and repeatability of LLM parsers against the plan's rule parser. Plan section 1 (parsed filters, model choices).
- **Q10. How real property portals combine structured filters with natural-language search.** What portals ship beside their filters. Plan sections 1 (parsed filters) and 6 (presentability).
- **Q11. Numbers and negation in dense embeddings.** Whether vector-only retrieval can be relied on for price caps, bedroom counts and negated amenities. Plan sections 1 (parsed filters, amenity linking) and 4 (stress slice).
- **Q12. The LIMIT follow-up literature.** What the 2026 papers add to the LIMIT framing, and what LIMIT-small can show. Plan sections 1 (why exact predicates choose the result set), 4 (LIMIT-small) and 6 (LIMIT section of the README).

## 2. Evidence

Sources are one-line bullets under each item. Word caps in the shared rules cover the prose only.

### Q1. Statistical power with 60 to 80 questions

Bootstrap over questions: percentile intervals for means, paired bootstrap for comparisons. Otero et al. (2025) report Wilcoxon with Benjamini-Hochberg keeps Type I error near nominal at typical sizes; use it as a second check. Urbano, Lima and Hanjalic (2019) study Type I to III error; their findings are **UNVERIFIED**, because the abstract gives no rates. BCa, which the brief names, is not covered (gap).

*Worked calculation (not a source).* At 60 questions, the smallest paired difference detectable at 5% two-sided and 80% power is 0.36 × the SD of per-question differences. With an assumed SD of 0.3: about 11 points, or 13 at 44 answerable questions. Eighteen comparisons: Holm.

*Method.* B = 10,000, seed 20261209, indices drawn as `int(rng.random() * n)`. Only `random()` is documented as stable across Python versions, so pin the version. No-match outcomes: exact McNemar (**UNVERIFIED** citation).

*Denominator.* The plan's stale example maps to `NO_MATCH`, which changes the recall base. Fix the rule before freezing.

Sources:
- Urbano, J., Lima, H., Hanjalic, A., "Statistical Significance Testing in Information Retrieval: An Empirical Analysis of Type I, Type II and Type III Errors". SIGIR 2019; arXiv:1905.11096, submitted 27 May 2019. https://arxiv.org/abs/1905.11096 . Read 10 Dec 2026 (abstract page).
- Otero, D., Parapar, J., Barreiro, A., "Towards Reliable Testing for Multiple Information Retrieval System Comparisons". ECIR 2025; arXiv:2501.03930, submitted 7 Jan 2025. https://arxiv.org/abs/2501.03930 . Read 10 Dec 2026 (abstract page, summarised).
- Python Software Foundation, "random: Generate pseudo-random numbers", section "Notes on Reproducibility", Python 3 documentation. https://docs.python.org/3/library/random.html . Undated page. Read 10 Dec 2026.

Bearing on the plan: at 44 answerable questions, differences under about 13 points (assumed SD 0.3) cannot be called; report intervals.

### Q2. Synthetic versus human-written questions

Generated queries reproduce some relevance pools but not the variety of human phrasing. Alaofi and colleagues (2023) found that LLM query variants miss much of human variety, yet pooled similar relevant sets (up to 71.1% overlap at depth 100). Rahmani and colleagues (2024) report that synthetic collections with LLM queries and judgements can rank systems reliably; their abstract gives no numbers and says it examines bias toward LLM-based systems without stating what it found. Dai and colleagues (2024) find neural retrievers rank LLM-written documents higher; the page gives no effect size and does not discuss queries. InPars and Promptagator generate training queries, so they are not evaluation evidence (not read here; **UNVERIFIED** for this use).

*Relevance to the stress slice.* Its template-built queries and disjoint alias list are controlled, but the phrasing is the generator's. The slice can show a wording effect, not performance on human phrasing.

Sources:
- Alaofi, M., Gallagher, L., Sanderson, M., Scholer, F., Thomas, P., "Can Generative LLMs Create Query Variants for Test Collections? An Exploratory Study". SIGIR 2023, DOI 10.1145/3539618.3591960; arXiv:2501.17981, submitted 29 Jan 2025. https://arxiv.org/abs/2501.17981 . Read 10 Dec 2026 (summarised).
- Rahmani, H. A., Craswell, N., Yilmaz, E., Mitra, B., Campos, D., "Synthetic Test Collections for Retrieval Evaluation". SIGIR 2024; arXiv:2405.07767, submitted 13 May 2024. https://arxiv.org/abs/2405.07767 . Read 10 Dec 2026 (summarised).
- Dai, S., et al., "Neural Retrievers are Biased Towards LLM-Generated Content". KDD 2024; arXiv:2310.20501, submitted 31 Oct 2023. https://arxiv.org/abs/2310.20501 . Read 10 Dec 2026 (summarised).

Bearing on the plan: report the stress slice as a controlled wording test; the owner's set measures human phrasing.

### Q3. LLM-as-judge pitfalls

Zheng and colleagues (NeurIPS 2023 Datasets and Benchmarks) name position, verbosity and self-enhancement bias in LLM judges. Strong judges reached over 80% agreement with human preferences, which the authors say matches human-to-human agreement (abstract summary). Thomas and colleagues (2023) report that LLM relevance labels can match human labellers and that prompt paraphrases change accuracy; the abstract gives no agreement figure. Clarke and Dietz (December 2024) argue that LLM judgements cannot yet replace human ones: a shared LLM re-ranker can distort system rankings.

The checker compares each stated value with the stored field. No model reads the answer, so position, length and self-preference cannot enter the score, and reruns match. It cannot measure fluency, whether the cited listing is the one a buyer wanted (that is recall against owner labels), or values the template omits. Copied fields will likely put the supported rate near 100%, so the metric checks fidelity, not quality.

Sources:
- Zheng, L., et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena". NeurIPS 2023 Datasets and Benchmarks; arXiv:2306.05685, first submitted 9 Jun 2023. https://arxiv.org/abs/2306.05685 . Read 10 Dec 2026 (summarised).
- Thomas, P., Spielman, S., Craswell, N., Mitra, B., "Large language models can accurately predict searcher preferences". arXiv:2309.10621, submitted 19 Sep 2023, revised 16 May 2024; venue not on the page. https://arxiv.org/abs/2309.10621 . Read 10 Dec 2026 (summarised).
- Clarke, C. L. A., Dietz, L., "LLM-based relevance assessment still can't replace human relevance assessment". arXiv:2412.17156, submitted 22 Dec 2024, revised 19 Jan 2026; venue not on the page. https://arxiv.org/abs/2412.17156 . Read 10 Dec 2026 (summarised).

Bearing on the plan: keep the checker as the only supported-answer measure in committed numbers; any later judge needs checking against owner labels first.

### Q4. Abstention and the no-match decision

Geifman and El-Yaniv (2017) reject inputs to hold a target risk, and study the trade-off between risk and coverage. Their page does not say how a threshold is chosen. For answers over retrieved context, Joren and colleagues (2024) separate sufficient from insufficient context. Larger models often answer wrongly instead of abstaining when context is insufficient. Their selective-generation method improves the share of correct answers among responses by 2 to 10% (the page does not say whether percent or points).

Cawley and Talbot (2010) show that choosing a parameter and scoring on the same sample is optimistic, by an amount that can match differences between algorithms. Their remedy is **UNVERIFIED** (full text not read).

At 60 questions there are 16 expected no-matches, so one question moves no-match recall by 6.25 points. The stress slice is template-generated and a poor hold-out for the owner's set.

Sources:
- Geifman, Y., El-Yaniv, R., "Selective Classification for Deep Neural Networks". arXiv:1705.08500, submitted 23 May 2017; venue not on the page (NeurIPS 2017 **UNVERIFIED**). https://arxiv.org/abs/1705.08500 . Read 10 Dec 2026 (summarised).
- Joren, H., et al., "Sufficient Context: A New Lens on Retrieval Augmented Generation Systems". arXiv:2411.06037, submitted 9 Nov 2024, revised 23 Apr 2025; venue not on the page (ICLR 2025 **UNVERIFIED**). https://arxiv.org/abs/2411.06037 . Read 10 Dec 2026 (summarised).
- Cawley, G. C., Talbot, N. L. C., "On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation". JMLR 11(70): 2079–2107, 2010. https://www.jmlr.org/papers/v11/cawley10a.html . Read 10 Dec 2026 (summarised).

Bearing on the plan: write the threshold down before the frozen run; any fitting uses questions not scored afterwards. The owner's decision is not evaluated here.

### Q5. Matryoshka truncation and the query instruction

Kusupati and colleagues (arXiv 2022; NeurIPS 2022 is from the brief and not confirmed on the page) train prefixes of one representation to work as smaller embeddings. An appendix table, read through a summarising fetch, gives 76.47% top-1 at 256 dimensions against 76.76% at 1,024 for ResNet50 on ImageNet-1K, a loss of about 0.3 points. This is vision, not text retrieval. The paper says normalisation must be handled per nesting dimension, but not whether a truncated vector is renormalised before search (**UNVERIFIED** for Qwen3).

The Qwen3-Embedding card gives output dimensions from 32 to 1,024 for the 0.6B model. The technical report's Table 1 marks MRL support "Yes" with no range. The card says an instruction "typically yields an improvement of 1% to 5%". The report has no query-format ablation, so that figure has no source there. How TEI exposes truncation is **UNVERIFIED**.

Sources:
- Kusupati, A., et al., "Matryoshka Representation Learning". arXiv:2205.13147, submitted 26 May 2022, v4 8 Feb 2024; venue not on the arXiv page. https://arxiv.org/abs/2205.13147 ; HTML https://arxiv.org/html/2205.13147 . Read 10 Dec 2026 (abstract and appendix table, both through a summarising fetch).
- Qwen3-Embedding-0.6B model card, Hugging Face. https://huggingface.co/Qwen/Qwen3-Embedding-0.6B . Undated page. Read 10 Dec 2026 (summarising fetch).
- Zhang, Y., et al., "Qwen3 Embedding: Advancing Text Embedding and Reranking Through Foundation Models". arXiv:2506.05176, submitted 5 Jun 2025, v3 11 Jun 2025. https://arxiv.org/abs/2506.05176 (HTML https://arxiv.org/html/2506.05176v3). Read 10 Dec 2026 (abstract page; Table 1 and ablation search through a summarising fetch).

Bearing on the plan: choose the query format by measuring it on the owner's set; test renormalised and unrenormalised 256-dimension top-5 sets.

### Q6. Reproducibility of embeddings across CPU and GPU

Bit-identical vectors across CPU and GPU cannot be assumed. PyTorch's reproducibility note says results may differ between CPU and GPU even with identical seeds. Thread counts are not covered by any source read here (**UNVERIFIED**). NVIDIA's cuBLAS guide (section 2.1.4) gives bit-wise results across runs only on the same GPU architecture and SM count. Kasa and colleagues (arXiv, October 2026) show that batch shape can shift a text classifier's scores under bf16 but not its labels under fp32; these are classifiers, not embeddings. No TEI or ONNX Runtime determinism documentation was found (**UNVERIFIED** for those backends).

On one machine, a byte-identical `results.json` is achievable if vectors are computed once, cached by a hash of the listing text, scored from the cache, ties are broken by `listing_id`, and scores are rounded. It does not show that vectors match across machines or the GPU profile.

Sources:
- PyTorch documentation, "Reproducibility" notes, https://docs.pytorch.org/docs/2.15/notes/randomness.html (the stable path redirects here). Undated page. Read 10 Dec 2026 (summarising fetch).
- NVIDIA, "cuBLAS Library" documentation, section 2.1.4 "Results Reproducibility". https://docs.nvidia.com/cuda/cublas/index.html . Undated page. Read 10 Dec 2026 (summarising fetch).
- Kasa, S. K., Kasa, S. R., Negi, S., "Same Text, Different Prediction: Serving-Context Nondeterminism in Text Classifiers". arXiv:2610.09111, submitted 6 Oct 2026. https://arxiv.org/abs/2610.09111 . Read 10 Dec 2026 (abstract, summarised).

Bearing on the plan: the Tuesday check proves repeatability on one machine, not reproducibility. Say so in the README and report the GPU profile as a separate run.

### Q7. Filtered approximate nearest-neighbour search in pgvector

An HNSW scan visits a bounded set of candidates. Reasoning, not sourced: a WHERE clause can remove rows after that scan, so fewer than k rows can come back. The README gives the cause as limits on tuples visited (`hnsw.max_scan_tuples`, default 20,000) and on memory. `hnsw.ef_search` (default 40) sets the candidate list: more recall, more cost.

pgvector 0.8.0 (30 Oct 2024) added iterative index scans. pgvector 1.0.0 (8 Dec 2026) makes them the default for HNSW, which the README says can slow distance-filtered queries. The README summary shows `strict_order` and `off` in HNSW examples but no full list of values; `relaxed_order` appears only in the IVFFlat text, so it is UNVERIFIED for HNSW. No pgvector release after 1.0.0 was found.

The README says exact search is the default, with perfect recall. At 320 rows it is the simplest reference; whether the planner uses it at this size is UNVERIFIED.

Sources:
- pgvector project, README, GitHub, undated, https://github.com/pgvector/pgvector (blob/master/README.md). Read 10 Dec 2026 (summarising fetch).
- pgvector project, CHANGELOG, GitHub, entries 1.0.0 (2026-12-08) and 0.8.0 (2024-10-30), https://github.com/pgvector/pgvector/blob/master/CHANGELOG.md. Read 10 Dec 2026 (summarising fetch).

Bearing on the plan: score each HNSW setting against an exact scan of the same rows. Pin `hnsw.ef_search`, the iterative-scan setting and the pgvector version in the committed run.

### Q8. Hybrid search and reciprocal rank fusion

Bruch, Gai and Ingber report that a convex combination of lexical and semantic scores beats reciprocal rank fusion (RRF) in in-domain and out-of-domain settings. RRF is sensitive to its parameters; the convex combination needs a small training set for its one parameter. The venue (ACM TOIS) and the size of the gain are UNVERIFIED.

Cormack, Clarke and Büttcher introduced RRF (SIGIR 2009). Its formula, constant and results are UNVERIFIED: the author-hosted PDF's text could not be extracted.

BEIR (Thakur et al., 2021) calls BM25 "a robust baseline" zero-shot. Its abstract names re-ranking and late-interaction models as the best zero-shot performers on average.

Failure cases beyond these abstracts are reasoning: a much weaker list can dilute a stronger one under fixed weights, and rank-only fusion discards score gaps.

Sources:
- Bruch, S., Gai, S., Ingber, A., "An Analysis of Fusion Functions for Hybrid Retrieval", arXiv:2210.11934, submitted 21 Oct 2022, v2 4 May 2023; venue UNVERIFIED. https://arxiv.org/abs/2210.11934. Read 10 Dec 2026 (summarising fetch).
- Cormack, G. V., Clarke, C. L. A., Büttcher, S., "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods", SIGIR '09, pp. 758-759, DOI 10.1145/1571941.1572114. Bibliographic page: https://research.google/pubs/pub36196/. Author-hosted PDF: http://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf (text not extracted). Read 10 Dec 2026 (summarising fetch).
- Thakur, N., Reimers, N., Rücklé, A., Srivastava, A., Gurevych, I., "BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models", arXiv:2104.08663, submitted 17 Apr 2021; NeurIPS 2021 Datasets and Benchmarks Track (per arXiv comment). https://arxiv.org/abs/2104.08663. Read 10 Dec 2026 (summarising fetch).

Bearing on the plan: hybrid search is in the full-version backlog. The minimum keyword baseline is `ts_rank`, not BM25, so BEIR's BM25 result must be measured here first. If hybrid is added, Bruch et al. favour a tuned convex combination over RRF.

### Q9. Self-query and text-to-SQL retrievers versus rule-based parsing

LlamaIndex's auto-retrieval docs say the LLM infers "a set of metadata filters as well as the right query string" from one question. The only example is a string filter; no numeric example or failure rate is given. LangChain's SelfQueryRetriever could not be read, so it is UNVERIFIED and not counted.

Spider 2.0 reports that an o1-preview-based agent solves 21.3% of 632 enterprise tasks, against 91.2% on Spider 1.0 and 73.0% on BIRD (abstract, Nov 2024). The BIRD leaderboard, read through a summarising fetch, shows a top test execution accuracy of 83.40 (dated 22 Oct 2026), with entries that use oracle knowledge.

No source covers numeric phrases ("under 90k", "2-bed", "AED 1.2m"). Reasoning, not a finding: a rule parser fails visibly on unseen wording; an LLM parser handles wording but may drop or invent a filter, and needs approval and a cost per question.

Sources:
- LlamaIndex, "Auto-Retrieval from a Vector Database" (Chroma example), developers.llamaindex.ai, undated, https://developers.llamaindex.ai/python/framework/integrations/vector_stores/chroma_auto_retriever/. Read 10 Dec 2026 (summarising fetch).
- Lei, F., et al., "Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows", arXiv:2411.07763, submitted 12 Nov 2024, v2 17 Mar 2025, https://arxiv.org/abs/2411.07763. Read 10 Dec 2026 (abstract, summarised).
- BIRD benchmark team, overall leaderboard (execution accuracy), https://bird-bench.github.io/, undated page. Read 10 Dec 2026 (summarising fetch; table not read directly).

Bearing on the plan: rule-based parsed filters need no model and repeat exactly, which the Tuesday repeat-run check needs. An LLM parser would need approval (plan section 1) and a repeatability test.

### Q10. How real property portals combine structured filters with natural-language search

Zillow's launch release (26 Jan 2023) says shoppers can "skip the filters and search the same way they'd describe". It gives example phrases and no account of how a phrase becomes filters. It does not say whether filters remain, and gives no accuracy or usage figures. It launched on iOS, with Android and Zillow.com "coming soon".

Bayut's AI Search release says the feature "works alongside" existing search tools, so users move between prompts and filters. Follow-up prompts can change location, budget or features. The copy read is syndicated, and its date is UNVERIFIED (search results suggest 2026). It does not say how language becomes filters.

Property Finder: one search found no engineering or press source on natural-language search, so it is not examined. Rightmove and Redfin were not searched in this run.

Both releases are company statements about products, not evidence of accuracy.

Sources:
- Zillow Group, "Zillow's new AI-powered natural-language search is a first in real estate", press release, 26 Jan 2023, https://zillow.mediaroom.com/2023-01-26-Zillows-new-AI-powered-natural-language-search-is-a-first-in-real-estate. Read 10 Dec 2026 (summarising fetch).
- Bayut, "Bayut Introduces AI-Powered Property Search to Transform the Way Consumers Find Their Next Home", press release, undated in the copy read, syndicated by Zawya, https://www.zawya.com/en/press-release/companies-news/bayut-introduces-ai-powered-property-search-to-transform-the-way-consumers-find-their-next-home-469171. Read 10 Dec 2026 (summarising fetch).

Bearing on the plan: Bayut keeps filters beside its language box, and neither release describes the conversion. The parsed-filter design must be justified by this project's own run.

### Q11. Numbers and negation in dense embeddings

Wallace et al. probe word embeddings such as BERT and GloVe on list maximum, number decoding and addition. They report "a surprising degree of numeracy" and magnitude encoding "for numbers up to 1,000" in GloVe and word2vec. These are word-level probes, not retrieval tests.

Deng et al. (2025) test 13 text embedding models on synthetic financial text that differs mainly in a number. Their abstract says the models "generally struggle to capture numerical details accurately", with no figure. A search snippet's claim of near-chance accuracy is UNVERIFIED.

Weller, Lawrie and Van Durme (NevIR, EACL 2024) test document pairs that differ only by negation. Their abstract says most IR models "do not consider negation". Cross-encoders score best, then late-interaction models; no figures are given.

Sources:
- Wallace, E., Wang, Y., Li, S., Singh, S., Gardner, M., "Do NLP Models Know Numbers? Probing Numeracy in Embeddings", arXiv:1909.07940, submitted 17 Sep 2019, v2 18 Sep 2019; EMNLP 2019 (per arXiv comment). https://arxiv.org/abs/1909.07940. Read 10 Dec 2026 (summarising fetch).
- Deng, N., Duan, H., Tang, Y., Yang, Y., "Revealing the Numeracy Gap: An Empirical Investigation of Text Embedding Models", arXiv:2509.05691, submitted 6 Sep 2025; no venue shown. https://arxiv.org/abs/2509.05691. Read 10 Dec 2026 (summarising fetch).
- Weller, O., Lawrie, D., Van Durme, B., "NevIR: Negation in Neural Information Retrieval", arXiv:2305.07614, submitted 12 May 2023, v2 26 Feb 2024; EACL 2024 (per arXiv comment). https://arxiv.org/abs/2305.07614. Read 10 Dec 2026 (summarising fetch).

Bearing on the plan: none of these tests a price cap, bedroom count or negated amenity in property text. Filter questions should be answered by exact predicates, and the question set should include numeric and negated phrasings so any failure is measured.

### Q12. The LIMIT follow-up literature

Wang et al. (arXiv:2601.20844; comment "ICML 2026") state that the dimension for exact top-k retrieval is Θ(k), "independent of m", for inner product, Euclidean and cosine scoring. The abstract gives an m-dependent ceiling for a robust variant. It reports that embedding baselines beat a single-vector LLM baseline on LIMIT and LIMIT-small.

Archish et al. (arXiv:2603.29519; v2 19 Nov 2026) say "dimensionality alone is unlikely to account for the observed failures". Fine-tuning single-vector models on LIMIT-like data "reduces their MS MARCO Recall@10 by more than half"; multi-vector models "forget much less".

The LIMIT paper (arXiv:2508.21038, v2; parent-confirmed, Table 4) reports LIMIT-small recall@2 of 97.8 for BM25, 83.5 for GTE-ModernColBERT and 54.3 for Promptriever Llama3 8B at 4,096 dimensions. The last is the best single-vector row, not the best model.

Bangachev et al. (arXiv:2605.23556) are covered under C9.

Sources:
- Wang, Z., Yin, H., Liu, L., Tong, H., Song, Y., Wong, G., See, S., "R^{2k} is Theoretically Large Enough for Embedding-based Top-k Retrieval", arXiv:2601.20844, v1 28 Jan 2026, v3 2 Jun 2026; comment "ICML 2026". https://arxiv.org/abs/2601.20844. Read 10 Dec 2026 (summarising fetch of abstract).
- Archish S., Mihir Agarwal, Ankit Garg, Neeraj Kayal, Kirankumar Shiragur, "Beyond Dimensionality: Domain Shift and Catastrophic Forgetting in Single- vs. Multi-Vector Retrieval", arXiv:2603.29519, v1 31 Mar 2026, v2 19 Nov 2026; no venue shown. https://arxiv.org/abs/2603.29519. Read 10 Dec 2026 (summarising fetch of abstract).
- Weller, O., et al., "On the Theoretical Limitations of Embedding-Based Retrieval", arXiv:2508.21038, v2 (Mar 2026), Table 4 (parent-confirmed, 9-10 Dec 2026) and Section 5.2 (read 10 Dec 2026, summarising fetch). https://arxiv.org/html/2508.21038v2.

Bearing on the plan: the follow-ups disagree on mechanism, so the README should not name one cause. The LIMIT-small run can show how these retrievers behave on that data; it cannot show a win (see C11).

## 3. Contrarian views

Short source names refer to full entries in section 2, except the sources listed at the end of this section (Geirhos et al., Bangachev et al., and the LIMIT generator code).

### C1. "60 questions is too few to rank three retrievers."

*Steelman.* With 44 answerable questions and an assumed SD of 0.3, the smallest difference a paired test can detect is about 13 points of recall (worked calculation, Q1). Two configurations that differ only in dimension, 1,024 and 256, may differ by less, so their order would be noise. Eighteen comparisons raise the bar further. Urbano et al. (2019) name topic set size as a factor in test error, and Otero et al. (2025) show the multiple-comparison problem. Neither gives a figure for 60 questions.

*Rating: Moderate.* The arithmetic holds for small gaps. It does not hold for large gaps, and the stress slice adds about 300 generated queries.

*If right:* the README would rank nothing it cannot separate. It would give intervals and say which differences are undetectable.

*Settled by:* paired intervals from the committed run, and a check that the measured interval width matches the calculated detectable gap.

### C2. "Invented data proves nothing about real listings."

*Steelman.* The listings come from a seeded script with ranges the author chose. They have no missing fields, duplicates or noisy text. A method that wins may win only on the generator's regularities. Rahmani et al. (2024) argue that synthetic collections can rank systems reliably, but flag bias risks. Geirhos et al. (2020) describe shortcuts that score well on standard benchmarks and fail under harder conditions.

*Rating: Moderate.* Strong for absolute figures, which do not transfer. Weak for the claim that a ranking on invented data says what a ranking on real data would. The plan claims no real-world accuracy.

*If right:* no figure may be presented as property-search performance. The README must say the numbers describe invented data.

*Settled by:* a perturbation test (missing fields, spelling variants, transliterated place names) that measures how far rankings move. A real-listing sample is out of scope.

### C3. "Template answers are a toy compared with LLM answers."

*Steelman.* Buyers and tenants read answers, not lists of IDs. A template that copies stored fields reads like a database dump and cannot explain trade-offs. Judged on fidelity alone, it can score near 100% and still be unhelpful. A model answer could be read and reasoned about. Model answers have their own failure: larger models often answer wrongly instead of abstaining when context is insufficient (Joren et al., 2024). That is a reason to measure them, not to skip them.

*Rating: Moderate.* It applies to usefulness, which the plan does not claim, not to the checkable fidelity the plan does claim.

*If right:* the results say nothing about helpfulness, and the demo must not present template answers as product quality.

*Settled by:* running a model answer adapter through the same field checker for a supported rate, plus an owner readability rating of a fixed sample.

### C4. "The stress slice is rigged in favour of parsed filters."

*Steelman.* The stress slice shares the parser's closed vocabulary and conjunctive form, and its expected sets come from a generator rule of the same form as the parser's predicates. The one gap is phrase-to-name linking. A win would show predicate matching, not buyer wording. Geirhos et al. (2020) define shortcuts as rules that do well on benchmarks and fail under harder conditions.

*Rating: Moderate.* The shared vocabulary and expected-set rule are checkable in the plan's design, so the overlap is real. The general principle rests on Geirhos's abstract only, and no source read here measures it for retrieval.

*If right:* the parsed-filter advantage on the stress slice cannot be reported as a finding. Only the owner's set can support "predicates beat geometry".

*Settled by:* a blind slice of owner-written phrasings, written after the parser is frozen. Count unmapped phrases and compare systems on the same expected sets.

### C5. "Generated questions grade the system against its own writing style."

*Steelman.* A question carries its writer's word choices, whether a template or a model wrote it, and a system built by the same hand or model will match them. Dai et al. (2024) find neural retrievers rank LLM-written text higher, one mechanism for style match. Alaofi et al. (2023) find LLM variants miss much human variety. In the stress slice, the alias list is the generator's style. LLM-assisted question writing carries the same risk.

*Rating: Moderate.* The mechanism is shown for LLM-written documents, not template queries, and no source read here measures the effect size for queries.

*If right:* the owner's set stays the only headline. The stress slice reports wording robustness only.

*Settled by:* a matched check, with the same predicates phrased in owner words and in alias words, comparing scores; or about 20 owner-written questions written without seeing the alias lists.

### C6. "LLM function-calling beats a rule parser."

*Steelman.* An LLM reads any phrasing and returns filters, so it covers wording the owner never listed. A rule parser covers only the phrasings its authors anticipated. LlamaIndex's auto-retrieval does this in a few lines: the model infers filters and a query string from one question (Q9). The plan's weak point is wording, and a model addresses it directly.

*Rating: Moderate.* Sound in principle. It weakens at this scale: twelve fields and a closed vocabulary suit a rule set the owner can check, and no source here measures filter errors on property numbers.

*If right:* the parser would need a model, with its approval, a cost per question and fixed outputs for the byte-identical run.

*Settled by:* run both parsers on the owner's questions, with expected sets written first, and on paraphrases. Count wrong, dropped and invented filters for each, with the model version and three repeat runs.

### C7. "Property search is a solved filter-UI problem."

*Steelman.* Bayut keeps facet filters beside its language search, and its release says so (Q10). Zillow's release does not say whether filters remain (Q10). Facets are exact and fast, and a buyer who sets three facets gets a set with no parsing risk. Neither release gives accuracy or usage figures, so the case for natural language is not shown either.

*Rating: Moderate.* Partly applies. The filter questions in the owner's set are facet-shaped, but vague wording, which the plan counts as ten questions, is not. The releases show what portals ship, not what works.

*If right:* the parsed-filter retriever would add little beyond a facet interface on filter questions, and the README should say so.

*Settled by:* report recall@k for the owner's filter and vague questions separately. If parsed filters gain only on vague questions, the facet argument holds for filters and fails only for wording.

### C8. "Just use BM25 plus a reranker."

*Steelman.* BEIR calls BM25 "a robust baseline" zero-shot and names re-ranking models as the strongest zero-shot performers on average (Q8). NevIR finds cross-encoders score best on negation pairs (Q11). A BM25 index with a reranker needs no embedding service. The plan's keyword baseline, `ts_rank`, is not BM25, so its lexical comparison is weaker than it looks.

*Rating: Moderate.* Credible for short listings, where a reranker scores few candidates. Caveats: BEIR's BM25 result is on other corpora, and no source here tests a reranker on property text.

*If right:* the keyword baseline should be BM25, and the vector retrievers should be compared with a reranked lexical baseline.

*Settled by:* add BM25 over the same listing text as a fifth configuration. If it matches or beats 1,024-dimension vectors on the owner's set, the view holds at this scale.

### C9. "Dimension is not the bottleneck."

*Steelman.* Wang et al. show that the dimension for exact top-k retrieval is Θ(k), independent of the number of documents (Q12). Bangachev et al. give O(k log(n/k)) as necessary and sufficient for maximal-margin embeddings on k-sparse relevance (source below). Both are theoretical bounds. Together they say the LIMIT framing overstates a capacity limit, and that trained models fail for other reasons (C10).

*Rating: Moderate.* Both are primary results on the same kind of task, but they show that a suitable embedding exists, not what a trained model at 256 dimensions learns. At 320 listings, neither bound is the constraint.

*If right:* a 256 against 1,024 gap would reflect training and cost, not a limit, and the README should not present it as a capacity test.

*Settled by:* the committed run's 1,024 against 256 gap on the owner's set, with paired intervals (Q1). A gap inside the detectable size says nothing.

### C10. "The failure is task mismatch and domain shift, not geometry."

*Steelman.* Archish et al. say dimensionality alone is unlikely to explain single-vector failures, and that domain shift and misalignment dominate (Q12). Fine-tuning on LIMIT-like data more than halves single-vector MS MARCO recall@10. The LIMIT paper (Q12) reports BM25 dropping "more than 89%" on a synonym version of LIMIT-small (Section 5.2). Buyers' words ("sea view", "helper's room") differ from listing words in the same way.

*Rating: Moderate.* The abstract gives no exact figure, and the evidence is MS MARCO, not property listings. It applies to wording, which the stress slice tests, but not to numbers.

*If right:* the levers are amenity linking and query wording, and the 256-dimension configuration is the wrong thing to study.

*Settled by:* the same predicates asked in owner words and in alias words, scored at 1,024 dimensions. If the wording drop exceeds the dimension drop, the view holds for this data (C5 gives the design).

### C11. "LIMIT is solved by exact lexical match by construction."

*Steelman.* The generator code gives each query's item only to its relevant documents, and draws every document's extra items from a pool excluding all query items (source below). A lexical match on the queried item then finds the relevant set, if names appear only where assigned. BM25 reaches 97.8 recall@2 on LIMIT-small (Q12). A LIMIT-small comparison cannot show a win for any design.

*Rating: Strong for the narrow claim.* The exclusion is in primary code and governs what LIMIT-small shows. "Solved" is Weak: BM25 scores 97.8, not 100; item-name overlap was not checked.

*If right:* the LIMIT-small table is a behaviour check, not a ranking, and the README must not claim the project beats the bound.

*Settled by:* reading one raw notebook (the 46-document small setup); full LIMIT is unchecked. Our run shows only retriever behaviour on that set. The paper's prose omits it; the README should cite the code.

### C12. "HNSW is pointless at 320 rows."

*Steelman.* At 320 rows an exact scan computes 320 distances per query, which costs little. It has no approximation error, so recall measures the retriever, not the index. The pgvector README says exact search is the default with perfect recall (Q7). An HNSW index adds settings (`ef_search`, and iterative scans, whose default changed in pgvector 1.0.0) that could move the numbers.

*Rating: Strong.* The argument applies directly at this scale, and the minimum version has no latency target. It weakens only if the project aims to show index behaviour, which the plan does not claim.

*If right:* committed numbers come from exact kNN, and HNSW becomes a separate check or is left out.

*Settled by:* run HNSW and exact search on the same 320 rows, compare top-5 sets for every question, and record the plan chosen with `EXPLAIN`. Any mismatch is approximation error.

Source used only in this section:
- Geirhos, R., et al., "Shortcut Learning in Deep Neural Networks". Nature Machine Intelligence (perspective article, per the arXiv page; year not stated there); arXiv:2004.07780, submitted 16 Apr 2020, v5 21 Nov 2023. https://arxiv.org/abs/2004.07780 . Read 10 Dec 2026 (abstract, summarised). The page does not say that benchmarks can be solved by exploiting generation rules, so C4 relies on the general definition only.
- Bangachev, K., Bresler, G., Kogan, J., Polyanskiy, Y., "Is Dimensionality a Barrier for Retrieval Models?", arXiv:2605.23556, submitted 22 May 2026; no venue shown. https://arxiv.org/abs/2605.23556 . Read 10 Dec 2026 (summarising fetch of abstract). The abstract gives O(k log(n/k)) for the dimension and Θ(k^-1/2) for the maximal margin; it does not name LIMIT.
- LIMIT generator, `code/generate_limit_dataset.ipynb`, google-deepmind/limit (GitHub, undated; code in the repository, not the paper). https://raw.githubusercontent.com/google-deepmind/limit/main/code/generate_limit_dataset.ipynb (the GitHub page did not load its cells; the raw file did). Read 10 Dec 2026 (summarising fetch). Section 3 of `generate_ir_dataset` draws extra items from `unused_initial_items`; the notebook's conflict check is an empty set and never triggers.

## 4. Alternatives

| Alternative | What it buys | What it costs | Evidence (source) | Fits the 5-day minimum? |
| --- | --- | --- | --- | --- |
| LLM-as-judge answer evaluation | Scores helpfulness and wording, not only fidelity | Judge model needs approval; biases; agreement with owner labels must be measured | Zheng et al. 2023; Clarke and Dietz 2024 | no |
| LLM-generated answers instead of templates | Answers users would read | Model approval and cost; wrong answers instead of abstaining | Joren et al. 2024 | no |
| Real-listing sample | Real noise, missing fields and phrasing | Real data, which is not allowed | Rahmani et al. 2024; Geirhos et al. 2020 (C2) | no |
| Larger owner set (120+ questions) | Narrower intervals: about 9 points detectable with about 88 answerable of 120, assuming the plan's mix | Owner's writing time; the backlog already lists it | Q1 calculation; Otero et al. 2025 | partly |
| Per-query significance tests on the stress slice only | Finds which conjunct counts differ, with about 300 queries | Many comparisons, so Holm is needed; slice is built by construction (C4) | Otero et al. 2025; Q1 | yes |
| Owner-written blind stress phrasings | Tests the parser on wording it has not seen (C4) | Owner's time after the parser is frozen | Geirhos et al. 2020 (C4) | partly |
| Hold-out split of the owner's questions for the threshold | Threshold estimate not scored on the same questions | Fewer questions scored; few no-matches to fit on | Cawley and Talbot 2010 | partly |
| LLM function-calling or self-query parser (run B) | Wording the owner did not list | Model approval; cost per question; repeatable output needed | LlamaIndex auto-retrieval (Q9); C6 | partly |
| Text-to-SQL (run B) | Joins and aggregates across tables | Overkill for one table of 320 rows; BIRD entries use oracle knowledge (Q9) | Spider 2.0 abstract; BIRD leaderboard (Q9) | no |
| BM25 plus cross-encoder reranker (run B) | Stronger lexical baseline; better on negation pairs | Reranker needs approval; BM25 is not `ts_rank` (C8) | BEIR (Q8); NevIR (Q11) | partly |
| Hybrid search with reciprocal rank fusion (run B) | Combines keyword and vector lists | Two more configurations; parameter sensitivity (Q8); plan puts it in the backlog | Bruch et al. 2023; Cormack et al. 2009 (Q8) | partly |
| Multi-vector retrieval, ColBERT-style (run B) | Token-level matching; GTE-ModernColBERT 83.5 recall@2 on LIMIT-small | New model and index; not in the plan; multi-vector theory open | LIMIT paper, Table 4 (Q12); Archish et al. (Q12) | no |
| Learned sparse retrieval, SPLADE (run B) | Sparse index, learned term expansion | A model to download; no LIMIT figure in the abstract | Formal et al. 2021 (source below) | no |
| Faceted filter UI, no natural-language parsing (run B) | Exact predicates chosen by the user; no parse errors | No vague-wording support; UI work | Bayut release (Q10); C7 | partly |
| Fine-tuning the embedding model (run B) | Adapts to listing wording | Training data, compute and approval; the result is on MS MARCO | Archish et al. (Q12) | no |
| Exact kNN instead of HNSW (run B) | No approximation error; simple to re-run | Slower at scale, not at 320 rows; no index demonstration | pgvector README (Q7); C12 | yes |

Source details are in section 2 (Q1 to Q12) and section 3. The 9-point figure is a worked calculation from an assumed SD of 0.3, not a measured value. A hold-out split is a design option; the choice belongs to the owner, and this run gives no rule.

Run B rows are based on the evidence in section 2 (Q7 to Q12) and section 3 (C6 to C12), except SPLADE. Its source is Formal, Piwowarski and Clinchant, "SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking", arXiv:2107.05720, submitted 12 Jul 2021 (SIGIR 2021 short paper, per arXiv comment). https://arxiv.org/abs/2107.05720 . Read 10 Dec 2026 (summarising fetch of abstract). The abstract claims "competitive results" with dense and sparse methods, gives no numbers and does not name BM25 or LIMIT. A mailing-list report of a SPLADE LIMIT-small score exists; it is informal and UNVERIFIED, so it is not used.

## 5. Decision log

Written by the parent session on 10 December 2026, after reviewing runs A and B. The parent confirmed that all
fourteen arXiv IDs run A cites resolve to the stated titles and dates, and re-read the LIMIT figures in Table 4 and
the LIMIT-small file sizes itself. Each entry says whether the plan holds or changes, why, and which contrary
evidence is strongest. "Plan" means `docs/PLAN-2026-12.md`.

**D1. Scored vector runs use exact search, not HNSW. Change.**
- Why: at 320 rows an exact scan is cheap and has no approximation error, so recall measures the model, not the
  index (C12, rated Strong; Q7).
- Why: HNSW with a WHERE clause can return fewer than k rows (Q7), and pgvector 1.0.0 changed the HNSW iterative-scan
  default (Q7), so an index adds settings that can move the numbers.
- Plan change: no HNSW index in the minimum version. The scored query orders by cosine distance over all rows. An
  `EXPLAIN` check confirms a sequential scan. HNSW, with `ef_search` and its iterative-scan setting pinned and checked
  against exact top-5 sets, moves to the backlog.
- Strongest contrary: a reviewer may expect to see an index. It does not apply here, because the plan claims no
  latency or scale figures.

**D2. pgvector 0.8.7, not 1.0.0. Change (owner decision, 10 December 2026).**
- Why: the owner chose `pgvector/pgvector:0.8.7-pg18` (pushed 12 November 2026). 1.0.0 was two days old. With exact
  search (D1), the changed HNSW default does not affect scores.
- Contrary: none material.

**D3. The keyword baseline becomes Okapi BM25, replacing `ts_rank`. Change.**
- Why: `ts_rank` is not BM25 (C8, Q8). BEIR calls BM25 a robust zero-shot baseline (Q8). On LIMIT-small the paper's
  BM25 reaches 97.8 recall@2 (Q12). A `ts_rank` row would understate the lexical baseline and weaken every
  comparison against it.
- Plan change: BM25 runs in Python with the standard library over the same listing text, with the usual defaults
  k1 = 1.2 and b = 0.75. They are fixed before any run and never tuned on the owner's set. The `tsvector` column and
  its GIN index leave the minimum version. The configurations stay at four.
- Strongest contrary: `ts_rank` is what PostgreSQL users deploy, and BM25 adds code to test. The cost is small, and
  the comparison is the point of the project.

**D4. Uncertainty is reported, and only three comparisons are declared. Change.**
- Why: with about 44 answerable questions, only paired differences of roughly 13 points or more are detectable,
  assuming an SD of 0.3 (Q1, C1, rated Moderate).
- Plan change: every headline metric gets a 95% percentile bootstrap interval. That is 10,000 resamples of
  questions with seed 20261209, using `random.random()` only, as Q1 notes.
- Plan change: recall@5 is declared the primary metric before the run. Three paired comparisons are declared, each
  with a paired bootstrap interval and Holm adjustment: BM25 against vector at 1,024; vector at 1,024 against 256;
  parsed filters against vector at 1,024.
- Plan change: Wilcoxon is a secondary check. No ordering is claimed where an interval includes zero. The README
  states the detectable difference. The owner is asked to aim for 80 questions, not 60.
- Strongest contrary: no verified primary source says which test behaves best at about 60 questions (Q1 gap). The
  intervals are therefore described as approximate.

**D5. "Byte-identical" means repeatable on one machine. Vectors are cached and committed. Change.**
- Why: CPU and GPU vectors need not be bit-identical (Q6).
- Plan change: vectors are computed once on the CPU profile and cached by a hash of their text. The cache is
  committed with the run under `eval/cache/` (an estimated few MB), so `python -m eval.run` re-scores without
  downloading the model. Scores are rounded to six decimal places before ranking, and ties go to `listing_id`.
- Plan change: the README says "repeatable on one machine", not "reproducible everywhere". GPU-profile figures are a
  separate, labelled run.
- Strongest contrary: committing vectors adds megabytes to the repository. If the owner prefers, the cache can stay
  out and be rebuilt.

**D6. The two Monday open items are settled now, before any run. Change.**
- (a) 256-dimension vectors are the first 256 values of the 1,024 vector, compared by cosine distance. Cosine
  distance does not depend on vector length, so renormalising cannot change the ranking, and the open question in Q5
  goes away.
- (b) Queries use the model card's instruction format with one fixed task sentence, written before the run. The
  documents take no instruction.
- Why: Q5 suggested measuring the formats on the owner's set. That would tune on the test set (Q4, Cawley and
  Talbot).
- Strongest contrary: the card claims a 1% to 5% gain from a tailored instruction. We give up any gain from tuning
  in return for an untuned test.

**D7. The no-match threshold remains the owner's part. Hold, with one plan rule.**
- Rule: the threshold is written down before the frozen run, and any fitting uses questions that are not scored
  afterwards (Q4).
- Clarification: stale-listing questions keep `NO_MATCH` as their expected value. They count in the no-match metrics
  only, and recall@k is computed over answerable questions (the Q1 flag).
- The decision itself is the owner's, and no agent designs it.
- Strongest contrary: at 16 expected no-matches, one question moves no-match recall by 6.25 points (Q4). The README
  shows the counts.

**D8. The parser stays rule-based; an LLM parser goes to the backlog. Hold.**
- Why: the rule parser needs no key and repeats exactly, which the Tuesday repeat check needs (Q9).
- Strongest contrary: C6 (rated Moderate). An LLM handles wording no rule anticipated.
- Mitigation: the unmapped-phrase log and the owner's vague questions measure that weakness.
- The backlog item compares the two parsers on the owner's questions, counting wrong, dropped and invented filters.

**D9. The stress slice is a controlled wording test, not headline evidence. Change in reporting.**
- Why: the slice shares the parser's vocabulary and form (C4, C5, rated Moderate; Q2).
- Plan change: the README's "predicates beat geometry" claim must rest on the owner's set, reported separately for
  filter questions and vague questions (C7). The stress slice supports it, labelled "generated from templates", with
  the caveat that it favours parsed filters by construction.
- Strongest contrary: C4. That is why the slice is demoted.

**D10. LIMIT-small is a behaviour check, not a contest. Change in wording.**
- Why: LIMIT's generator gives distractors only items no query uses, so exact lexical matching finds the relevant
  set by construction (C11, rated Strong for the narrow claim).
- Plan change: the README calls the LIMIT-small table a behaviour check and cites the generator code. It says "the
  best single-vector model", never "the best model", and claims no win.
- Strongest contrary: none against the reframing. It is still the first item cut if Wednesday slips.

**D11. Dimension results are not presented as a capacity test. Change in wording.**
- Why: Wang et al. and Bangachev et al. argue that dimension is not the obstruction (C9). Archish et al. point to
  task mismatch and domain shift (C10). The follow-ups disagree on mechanism (Q12).
- Plan change: the README reports the 1,024-against-256 gap with its interval and names no cause.

**D12. The parser handles negated amenities, and the question guidance covers numbers and negation. Change.**
- Why: dense models are known to struggle with negation and numeric detail (Q11). Predicates handle both exactly.
- Plan change: the parser maps "no X" and "without X" to an excluded amenity, and these are counted separately. The
  owner is asked to include numeric, negated and transliterated phrasings, such as "Jumeira" or "2-bed", in the
  question set. The owner still writes every question.
- Strongest contrary: this adds parser scope. It is a few rules with their own tests.

**D13. Template answers and invented data hold, with their limits stated. Hold.**
- Template answers (C3, rated Moderate): the supported-answer rate measures fidelity, not helpfulness, and the README
  says so. LLM answers stay in the backlog.
- Invented data (C2, rated Moderate): every figure is described as a result on invented data.

**D14. Backlog wording. Change.**
- Hybrid search compares a convex combination, with its weight set on a development split, against reciprocal rank
  fusion (Q8, Bruch et al.).
- Latency figures name the machine and the disk. Docker's data is on a SATA hard disk.
- BM25 with a cross-encoder reranker is added, with its own approval (C8).

**Findings that changed the plan most:** D1 (exact search instead of HNSW), D3 (BM25 instead of `ts_rank`) and D4
(intervals and three declared comparisons, with no ranking inside the noise).

**Effect on the schedule:**
- Friday loses the `tsvector` work and gains BM25 and the negation rules.
- Monday loses the HNSW indexes.
- Tuesday gains the bootstrap.
- Net: about neutral. No date moves.
