# Research for the minimum version (December 2026)

**Status:** runs A to F of the research, plus the parent's decision log (section 5). Not a decision record on its own; section 5 holds the decisions. Runs A and B were written by research subagents (Haiku 5.5, `xhigh`), one after the other. Run C (10 December 2026) has four rounds, Q13 to Q21 and C13 to C20, written by research subagents (Haiku 5.5, `high` or `xhigh`) and reviewed by the parent. Run D (11 December 2026, Q22, C21 and D28) was executed directly by the parent session (a non-Claude parent per `luna-subagent/SKILL.md` line 110) after checking Hugging Face and GitHub primary APIs directly for the Qwen4 release. Run E (13 December 2026, Q23 to Q26, C22 and D29 to D32) reviewed five X posts the owner supplied: Claude read the posts, their images and the three OpenAI guides itself, a research subagent (Haiku 5.5, `high`; Luna's usage was spent) traced the three model posts, and Claude re-checked the claims the decisions rest on. The parent re-checked the figures the decisions rest on, wrote the near-ceiling simulation addendum (Q13) and scored the MTEB results repository itself (Q19). Run F (13 December 2026, Q27 to Q31 and C23 to C25) answered the owner's request of 13 December 2026 to research the open owner decisions (recall definition, labelling protocol, typo and terse phrasings, embedding linking) and the no-match design that follows from the choice of hand-written part. Its three source reports were read on 13 December 2026; the parent checked the points named in section 2.
**Date:** 9 December 2026 (planned date). Run A and run B sources were read on 10 December 2026, not 9 December; run C sources were also read on 10 December 2026; run D sources were read on 11 December 2026; run E sources were read on 13 December 2026; run F sources were read on 13 December 2026. Each source line gives its own read date.
**Method:** runs A and B found sources by web search, then read them through WebFetch, which returns a summary from a small model rather than the page text. Run C read more of its sources directly: arXiv HTML pages, raw source files on GitHub, registry manifests and Hugging Face API records, read with curl or the built-in browser. Where a paper was only available as a PDF, it was fetched to a scratch folder outside the repository, converted to text with pdftotext and deleted afterwards. Each source line says how it was read: full text, raw source, abstract, summarising fetch, or a worked calculation. Claims were checked against the primary page where possible. A claim that rests on a search snippet, an aggregator or an unconfirmed summary is marked **UNVERIFIED**. In runs A and B, Smucker, Allan and Carterette (2007) and Sakai's topic-set-size work could not be read in full (ACM returned 403; a Springer login redirect blocked Sakai; the saved Smucker PDF could not be rendered). Run C read Smucker et al. (2007), Sakai and Shang (2016) and Sakai (2016, SIGIR) in full (Q13); Sakai's 2016 journal paper and Brown, Cai and DasGupta (2001) remain unread. No datasets, models or images were downloaded; registry and API reads fetched metadata, and the MTEB sweep read per-task score files (Q19). Run C also committed two simulation scripts and the MTEB sweep script under `docs/research/`, and changed the plan and `docs/README.md`. Where a statement in runs A and B differs from run C's decisions, section 5 (D15 to D27) governs; entries in sections 2 to 4 from runs A and B are kept as they were read, with a pointer where run C supersedes a method line.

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
- **Q13. Paired tests and intervals for 10 to 80 questions.** Which test should decide a comparison, and which interval should report each figure, at 10 to 80 questions? Plan sections 4 (evaluation metrics), 5 (Tuesday runner) and 6 (results table).
- **Q14. recall@k when a question has more matches than k.** Does uncapped recall distort the comparisons when k is small, and which definition should be primary? Plan sections 4 (evaluation metrics) and 6 (results table).
- **Q15. Incomplete and inconsistent labels from one assessor.** How far can one assessor's labels, or labels produced by a predicate query, change which configuration looks better? Plan sections 3 (question set) and 4 (evaluation metrics).
- **Q16. Serving Qwen3-Embedding-0.6B with TEI on this CPU.** Does the TEI CPU image return the model's vectors correctly, and which pins and checks make the run repeatable? Plan sections 1 (vector retriever), 5 (Monday gate) and 8 (versions).
- **Q17. BM25 variant and text analysis.** Which BM25 variant, tokeniser and word normaliser should the keyword baseline use, and does the choice move the comparison? Plan sections 1 (keyword retriever), 4 (evaluation metrics) and 5 (Friday).
- **Q18. Linking amenity phrases without leaking scored data.** Can an amenity phrase be linked to a canonical name by embedding similarity, with its threshold set without the owner's scored questions? Plan sections 1 (parsed filters), 3 (question set) and 5 (Monday).
- **Q19. Embedding models and serving as of December 2026.** Is there an open model, released or updated in 2026, that beats Qwen3-Embedding-0.6B on MTEB(eng, v2) retrieval within the size and serving limits? Plan sections 1 (architecture), 7 (backlog) and 8 (versions).
- **Q20. Natural-language search over structured listings, and BM25 in Postgres.** Is there a standard method or benchmark for text-to-filter search, or a BM25 extension in the pinned pgvector image? Plan sections 1 (parsed filters and keyword baseline), 7 (backlog) and 8 (versions).
- **Q21. Evaluation methods as of December 2026: tests, LLM labels, abstention and citation.** Do 2025 to 2026 sources change the test, the label route, the no-match reporting or the citation check? Plan sections 3 (question set), 4 (evaluation metrics) and 6 (results table).
- **Q22. Qwen4 release (December 2026) and applicability to embeddings, reranking, parsing, or generation.** Did Qwen4 release an embedding/reranker model or an on-device text/VLM checkpoint usable within this laptop's hardware and TEI serving limits? Plan sections 1 (architecture, model choices), 7 (backlog) and 8 (versions).

Run E (13 December 2026) adds four questions from five X posts the owner supplied. A fifth question, from a post about directing a launch video with GPT-6.3 Astra in Codex, was dropped because no answer could change the plan: the minimum version uses no hosted model, `codex debug models` on this machine does not offer GPT-6.3 Astra (13 December 2026), and the subagent route is the owner's.

- **Q23. Qwen4-derived models and inference-time MoE changes.** Does a fine-tune of Qwen4-35B-A3B, or a change to how many experts it activates, give the project an embedding or reranking model, or a parser or answerer that fits this laptop? Plan sections 1 (model choices) and 7 (backlog). Changes the plan if either serves embeddings or reranking, or fits 8 GB of VRAM and 23.4 GB of RAM; otherwise D28 stands.
- **Q24. Training on quantised weights, and fine-tuning the embedding model.** Does Unsloth's GGUF training make fine-tuning feasible on this laptop, and does it change the run B verdict that fine-tuning the embedding model does not fit? Plan section 7 (backlog). Changes the backlog if it fits this laptop and can be trained without any scored question or label.
- **Q25. Vendor evaluation guidance against the question set and the evaluation rules.** Do OpenAI's evaluation guides name a failure class that the question guidance (section 3, D12) omits and that could affect the compared retrievers differently, or a rule that conflicts with the `eval-results` skill? Plan sections 3 (question set) and 4 (evaluation). Changes the owner's question guidance, as a proposal, if so.
- **Q26. Trace-based evaluation of agent tools.** Do the guides name checks that the full version's "30 agent tasks with expected tool calls" lacks? Plan section 7 (MCP tools and agent tasks). Changes the backlog item if so.

Run F (13 December 2026) adds five questions, Q27 to Q31, from the owner's request of 13 December 2026 to research the open owner decisions and decide them in the project's interest. Each condition below is quoted from the run F research brief, where it was written before any source was read.

- **Q27. Which recall@k is primary: capped or uncapped.** Plan section 4 (recall@k). "The project's current recommendation (capped primary, uncapped secondary) CHANGES to uncapped primary if (a) the tools a reviewer would recognise today (MTEB leaderboard code, ir_measures, ranx, TREC 2024/2025 tracks) report uncapped recall@k as their standard recall AND (b) a source argues that capped recall misleads at small k. It HOLDS if the standard tools split, or if product or e-commerce search evaluation treats the displayed result depth as the natural cap."
- **Q28. Deciding "no match" without a fitted threshold.** Plan sections 1 (answer step) and 4 (no-match accuracy), and the hand-written part. "ADOPT a parameter-free predicate-verification rule (answer only with retrieved listings that satisfy every parsed predicate and are available; answer 'no match' when none does; with no parsed predicate, answer with the top available listings) if (a) sources show score-threshold abstention needs calibration data drawn from the same distribution as the test, which this project cannot have without leakage, and (b) structured or faceted search practice decides an empty result by filter satisfaction rather than by a relevance-score cut-off. CHANGE to a score threshold if a source gives a defensible label-free way to set an abstention threshold for a dense or BM25 retriever."
- **Q29. The labelling protocol: re-label gap, pooling and model-drafted labels.** Plan section 3 (label protocol). (a) "SHORTEN the blind re-label gap from 'at least a day' to 'the next morning, at least 12 hours later' if sources show self-agreement is not materially inflated at gaps of hours to one day compared with longer gaps, or if no source gives an interval rule at all. KEEP 'at least a day' if a source shows short gaps inflate self-agreement through memory." (b) "ADD pooled candidates to the label route (top-k from all four configurations, merged, shuffled, system names hidden, judged by reading; the owner also searches by reading) if depth-k pooling from all compared systems is standard practice and is shown not to favour one pooled system; RECORD the pool-bias evidence either way." (c) "KEEP 'no model-drafted labels' if sources show anchoring or over-acceptance when people review model suggestions in relevance judging; RELAX it if human-plus-LLM hybrid judging is shown to match human-only labels without anchoring."
- **Q30. Typo and terse phrasings.** Plan sections 3 (question set) and 9 (open decisions). "Option 1 HOLDS if the effect of query variations is system-dependent (so mixing them into the primary set changes what the paired comparison measures) and a handful of rows cannot show an effect. CHANGE to option 2 if a source shows realistic query streams have a known, substantial misspelling or terse-query share that a primary test set is expected to mirror (report the share and its denominator). CHANGE to option 3 if sources show typos have negligible effect on modern decoder-based embedders AND exact-match systems."
- **Q31. Embedding amenity linking without labelled development data.** Plan sections 1 (parsed filters) and 7 (backlog). "D23 HOLDS unless a 2023 to 2026 source gives a calibration-free method for linking short phrases to a small closed vocabulary with embeddings (for example top-1 with a margin, or a model-independent threshold) that is validated on short-phrase closed-set linking."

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

*Run C note (10 December 2026):* the method lines above (percentile and paired bootstrap, Wilcoxon with Benjamini-Hochberg as a second check, seed 20261209, eighteen comparisons with Holm) are superseded by D15 and D17; Q13 gives the evidence.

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

### Q13. Paired tests and intervals for 10 to 80 questions

The plan needs one test for paired comparisons and one interval for single-system figures, at 44 to 80 answerable questions. It also reports subsets near 10 and 14 (the vague and filter question types). The evidence comes from run C, rounds 1 to 3, and the parent's addendum. Simulations are worked calculations on generated data. They describe a model, not a measurement of any retriever.

**Q13a, which paired test.** Urbano, Lima and Hanjalic (2019, full text) is the only full-text study here that controls the null for IR measures. At 50 topics and alpha 0.05, the t-test and the permutation test give 0.05. The bootstrap-shift gives 0.059 (two-tailed) and 0.054 (one-tailed), and 0.014 at alpha 0.01. They recommend the t-test first and say Wilcoxon and the sign test should be discontinued (checked by the parent on the ar5iv full text). Parapar and colleagues (2020, preprint, full text) disagree on direction. Their score-distribution models find the t-test, sign test and bootstrap conservative, most at small query sets, and Wilcoxon and permutation near nominal. Smucker, Allan and Carterette (2007, full text) compare tests on real TREC run pairs at 50 topics. Randomisation, bootstrap and t agree closely (RMSE about 0.01), while Wilcoxon and sign disagree. That measures agreement with a reference, not Type I error. Otero and colleagues (2025, full text) study error across many comparisons, not one pair (see Q13c). Sakai (2014, full text) asserts without figures that the t-test is highly consistent with the bootstrap and randomisation tests. Urbano attributes the t-test's good behaviour to symmetric per-topic differences. Recall@5 differences have a spike at zero and few distinct values, and no source tests that case. Barreiro co-authors both Parapar et al. (2020) and Otero et al. (2025), so the two are not independent checks.

**Round 1 pre-registered verdicts.** Condition 1 (the bootstrap's Type I error clearly above nominal at about 50 topics, while randomisation or t stays near nominal) was contested. Urbano's bootstrap value of 0.059 fits that pattern, but Parapar's results run the other way. Condition 2 (Wilcoxon unreliable for IR metrics) was contested for the same reason. Condition 3 (percentile under-coverage at about 44) was not determinable for bounded discrete data. Condition 4 (binomial intervals for proportions near 0 or 1) was met on arithmetic. The round 3 simulation (Q13h) covers conditions 1 and 3 directly on this project's score scale.

**Q13b, interval for a bounded discrete mean.** No source read gives coverage for bounded discrete per-question scores at these sizes. The closest full-text study is Carpenter and Bithell (2000). For a skewed continuous mean at n = 20, over 10,000 replications, percentile intervals lay entirely below the true mean 530 times and above it 0 times, against about 50 expected each side. BCa lay above it 48 times and below it 47 times. Carpenter and Bithell tie percentile error to a statistic that is not nearly symmetric. Their data are not bounded or discrete, so they show the pattern but not the size at 44 questions. For all-ones data the arithmetic decides the matter (worked calculation, not a source). A percentile bootstrap gives the zero-width interval [1, 1], which covers no true rate below 1. BCa is undefined, because no replicate falls below the estimate. The single-mean interval is settled by the addendum below.

**Q13c, Holm with resampling tests.** Holm acts on p-values, and a percentile interval supplies none. Otero and colleagues (2025, full text) give the step-down rule. Order the p-values. Reject the smallest if it is at most alpha/k, then test each next one against alpha/(k-j+1), and stop at the first that fails. Holm (1979) was not read; the rule is taken from Otero and colleagues. Urbano and colleagues define a bootstrap-shift p-value as the share of shifted mean differences at least as large as the observed one. A randomisation test gives p-values of the form (b+1)/(m+1), which cannot be zero (Phipson and Smyth 2010, full text). At 10,000 draws the smallest p is 0.0001, and the standard error at p = 0.05 is about 0.0022 (worked calculation). Interval-based Holm procedures exist. Strassburger and Bretz's bounds for rejected hypotheses are informative only when all are rejected (secondhand, via Brannath and colleagues 2024; neither original was read). A Bonferroni-width interval is compatible with Bonferroni, not Holm. "Interval excludes zero" and "Holm-adjusted p below 0.05" are different rules, and Holm can reject where a Bonferroni-width interval includes zero. Otero and colleagues report Holm and Bonferroni variants well below nominal at smaller topic sets (values are in figures, not extracted).

**Q13d, paired no-match outcomes.** An exact McNemar test (McNemar 1947, not read: Springer returned a login page) treats the discordant pairs as Binomial(b + c, 0.5). Worked calculation (not a source): at 16 expected no-matches, the two-sided exact test reaches 0.05 only with a 6 to 0 split (p = 0.031). A 5 to 0 split does not reach it. If the pairs are every question's decline outcome (about 60, including answerable questions), the test compares overall decline rates, not no-match accuracy. Fagerland, Lydersen and Laake (2013) are cited in a search snippet (UNVERIFIED) as favouring the mid-p and asymptotic forms over the exact conditional test. The PMC page returned a CAPTCHA and was not bypassed.

**Q13e, binomial intervals near 0 or 1.** Brown, Cai and DasGupta (2001) would settle the choice, but the full text was not read. The publisher's site blocked automated access and the Penn copy returned 403. A search snippet (UNVERIFIED) says Wilson or Jeffreys for small n and Agresti-Coull for larger n. The 2002 companion is also snippet only. Agresti and Coull (1998) has a scanned body and no OCR tool is installed. Newcombe (1998) is snippet only. The table gives the minimum exact coverage of nominal 95% two-sided intervals over true rates from 0.0001 to 0.10 and from 0.90 to 0.9999 (worked calculation, not a source; the Wilson and Clopper-Pearson minima were checked by the parent).

| n | Wilson | Jeffreys | Clopper-Pearson |
| --- | --- | --- | --- |
| 16 | 0.836 | 0.896 | 0.975 |
| 44 | 0.838 | 0.885 | 0.952 |
| 59 | 0.838 | 0.883 | 0.957 |
| 80 | 0.838 | 0.881 | 0.953 |

Clopper-Pearson stays at or above 0.95 at all four n. Wilson falls to about 0.84 near the boundary, with its minimum near p of 0.002 to 0.011, mirrored near 1. Clopper-Pearson is conservative on average (mean coverage over the interior grid: 0.970 at n = 44, against 0.952 for Wilson; over the boundary grids: 0.983 against 0.955; worked calculations). When every answer is correct, the lower bound at n = 44 is 0.920 for both Wilson and Clopper-Pearson. At n = 16 it is 0.806 for Wilson and 0.794 for Clopper-Pearson. Round 2's first condition (use Wilson or Jeffreys if sources show Clopper-Pearson markedly conservative and Wilson or Jeffreys near nominal at the boundary) is not determinable from the sources read. The worked calculation falls on the Clopper-Pearson side, but no source confirms the Wilson coverage.

**Q13f, intervals for a mean and a paired difference.** Sakai (2014, full text) gives the paired t interval: the mean difference plus or minus t(n-1) times the square root of V/n. He recommends reporting intervals and effect sizes beside p-values. He cites Hull (1993) and Carterette (2012), not read, for the t-test tolerating non-normality except heavy skew or large outliers. He gives no coverage result and does not treat ties or a spike at zero. Sakai (2016, SIGIR, full text from a third-party mirror) makes no interval recommendation for per-topic scores. No source read gives coverage for t, bootstrap or BCa intervals on bounded discrete per-question scores at 44 to 80. Round 2's second condition therefore found no t-interval evidence. Round 2 held the bootstrap interval as descriptive. Round 3 and the parent's addendum (Q13h) replaced that holding position. The paired t interval is used for differences, and the beta-on-sum interval for single means, because t, percentile and BCa under-cover near the ceiling.

**Q13g, topic-set size.** Sakai and Shang (2016, EVIA, full text) describe a topic-set-size design that estimates variances from a topic-by-run matrix. Sakai (2016, SIGIR, full text from a mirror) gives the two-system paired t case. It says a paired t-test needs about 300 topics to detect a 0.05 MAP difference at 80% power, citing the IRJ paper, which was not read. Webber, Moffat and Zobel (2008) warn, in an abstract summary, that variance estimates for score differences can have wide margins of error. The full text was not read (ACM returned 403), so the claim is UNVERIFIED. Worked calculation (not a source): the smallest paired difference with 80% power at alpha 0.05, using the non-central t with n-1 degrees of freedom, for SD values of 0.2, 0.3 and 0.4 per-question differences. Cells show points.

| Answerable questions | SD 0.2 | SD 0.3 | SD 0.4 |
| --- | --- | --- | --- |
| 44 | 8.6 | 13.0 | 17.3 |
| 59 | 7.4 | 11.1 | 14.8 |
| 80 | 6.3 | 9.5 | 12.7 |

Moving from 60 to 80 questions in total, about 44 to 59 answerable, buys 1.2 to 2.5 points at SD 0.2 to 0.4. Read as answerable counts, 60 to 80 buys 1.0 to 2.0 points (round 2). Round 2's rule needed a fall of 3 points or more from 60 to 80 questions. Neither reading reaches it, so the rule was not met. The 80 row is a reference only, because 80 questions give about 59 answerable ones. With the two-comparison Holm family (D17), the detectable difference at 44 answerable questions and SD 0.3 is 14.4 points at alpha 0.025 and 13.0 points at alpha 0.05 (parent's worked calculation, D18 table). The figure of 15.1 points belongs to the superseded three-comparison design. The SD of 0.3 is not measured for recall@5.

**Q13h, simulation of paired-test error and coverage.** Round 3 simulated recall@5 for two systems answering the same questions (`docs/research/sim_q13h.py`, seed 20261210). The parent reproduced the output and ran a separate seed that agreed within Monte Carlo error (checked by the parent). Expected set sizes follow the stress slice (300 rows), and c = min(5, |E|). Question difficulty follows Beta(a, b): U (0.5, 0.5), M (2, 2), EASY (4, 1) and HARD (1, 4). Cells use n = 44 and 59, with R = 2000 replications and B = 1999 resamples. Under the null at alpha 0.05, the rejection rates over eight cells were as follows. Paired t was 0.0455 to 0.0560. Sign-flip was 0.0460 to 0.0555. Bootstrap-shift was 0.0495 to 0.0650, above 0.05 in seven of eight cells. Wilcoxon was 0.0435 to 0.0545. Coverage of one system's mean was BCa 0.943 to 0.959, t 0.9295 to 0.956 and percentile 0.9295 to 0.9535. Coverage of the paired difference was t 0.942 to 0.9545 in every cell, percentile 0.930 to 0.941 and BCa 0.9165 to 0.9335.

Round 3's pre-registered conditions. Condition 1 (paired t and randomisation between 0.035 and 0.065 in every cell, and the paired t interval at least 0.93) is met. Condition 2 (bootstrap-shift above 0.065 in any cell) is not met strictly: the highest value, 0.0650, is 130 of 2,000. Condition 3 (percentile below 0.93 where BCa or t is at least 0.93) is met only for single means at HARD, n = 44 (0.9295, within one standard error). It is not met for differences. Condition 4 (Wilcoxon more than 0.015 from 0.05 in any cell) is not met; Wilcoxon's largest departure is 0.0065. The parent's review drops Wilcoxon on Urbano's recommendation, not for size. The BCa under-coverage for differences (0.9165 at U, n = 44) is outside these conditions. The parent should weigh it if BCa is considered for differences.

**Q13h addendum (parent).** Worked calculation (not a source), in `docs/research/sim_q13h_ceiling.py` (seed 20261212; R = 2000 for parts A and B, R = 4000 for parts C and D). Two near-ceiling models are CEIL12 and CEIL30. Each has |E| of 1, 2 or 3 with probabilities 0.5, 0.3 and 0.2, and difficulty Beta(12, 1) or Beta(30, 1). Mean recall is 0.923 and 0.968.

Part A, one mean, 95% coverage. The t column is clipped to [0, 1]. BCa counts degenerate replications as misses. The superseded "t plus degenerate rule" column is not shown.

| Model | n | Share all-ones | t (clipped) | Percentile | BCa |
| --- | --- | --- | --- | --- | --- |
| CEIL12 | 10 | 0.280 | 0.7200 | 0.7110 | 0.6980 |
| CEIL12 | 14 | 0.151 | 0.7460 | 0.7425 | 0.8365 |
| CEIL12 | 44 | 0.005 | 0.8985 | 0.8995 | 0.9170 |
| CEIL30 | 10 | 0.589 | 0.4115 | 0.4045 | 0.3930 |
| CEIL30 | 14 | 0.466 | 0.5340 | 0.5300 | 0.5175 |
| CEIL30 | 44 | 0.099 | 0.8315 | 0.8275 | 0.8785 |

Single means under-cover near the ceiling. At n = 44, t, percentile and BCa cover 0.83 to 0.92 (0.8275 to 0.9170). At n = 10 and 14 they cover 0.39 to 0.84 (0.3930 to 0.8365).

Part C, the beta-on-sum interval. With s the sum of per-question recall over n questions, lower = Beta^-1(0.025; s, n - s + 1), or 0 when s = 0, and upper = Beta^-1(0.975; s + 1, n - s), or 1 when s = n. For 0/1 data it is exactly Clopper-Pearson. Its coverage was at least 0.9878 in all 24 cells (four mid-range scenarios and two near-ceiling models, at n = 10, 14, 44 and 59). Its mean width against Student t was as follows. In mid-range cells it was 1.02 to 1.37 times t at n = 10 and 14, and 1.20 to 1.40 times at n = 44 and 59. In near-ceiling cells it was 1.78 to 3.73 times at n = 10 and 14, and 1.30 to 1.79 times at n = 44 and 59 (worked from Part C's width column). The method is not a textbook one for non-binary scores, and its coverage rests on this simulation, not on a proof.

Part B, paired tests at the ceiling. The paired t-test's Type I rate was 0.0005 to 0.0425 (conservative, with all-zero differences giving p = 1). The sign-flip test's was 0.0000 to 0.0315.

Part D, the paired t interval with one arm near the ceiling (A at CEIL12, B a degraded copy on the same questions; R = 4000). Coverage was 0.9487 to 0.9495 at n = 44 in all three cases, and 0.905 to 0.947 at n = 10 and 14.

Sources:
- Urbano, J., Lima, H., Hanjalic, A., "Statistical Significance Testing in Information Retrieval: An Empirical Analysis of Type I, Type II and Type III Errors". SIGIR 2019, DOI 10.1145/3331184.3331259; arXiv:1905.11096. https://arxiv.org/pdf/1905.11096 . Read 10 Dec 2026, full text (extracted); figures checked by the parent on the ar5iv HTML.
- Parapar, J., Losada, D. E., Presedo-Quindimil, M. A., Barreiro, A., "Using score distributions to compare statistical significance tests for information retrieval evaluation". JASIST 71(1): 98-113, DOI 10.1002/asi.24203. Preprint: https://ruc.udc.es/bitstreams/5695e972-a63c-4ca8-9035-3cc9b2c70d3f/download . Read 10 Dec 2026, full text of the preprint; the published version was not compared (UNVERIFIED).
- Smucker, M. D., Allan, J., Carterette, B., "A comparison of statistical significance tests for information retrieval evaluation". CIKM 2007, DOI 10.1145/1321440.1321528. https://ciir-publications.cs.umass.edu/getpdf.php?id=744 . Read 10 Dec 2026, full text.
- Otero, D., Parapar, J., Barreiro, A., "Towards Reliable Testing for Multiple Information Retrieval System Comparisons". ECIR 2025; arXiv:2501.03930. https://arxiv.org/pdf/2501.03930 . Read 10 Dec 2026, full text.
- Sakai, T., "Statistical reform in information retrieval?". SIGIR Forum 48(1): 3-12, 2014, DOI 10.1145/2641383.2641385. https://sigir.org/files/forum/2014J/2014J_sigirforum_Article_TetsuyaSakai.pdf . Read 10 Dec 2026, full text.
- Sakai, T., Shang, L., "On estimating variances for topic set size design". EVIA 2016, Tokyo. https://research.nii.ac.jp/ntcir/workshop/OnlineProceedings12/pdf/evia/02-EVIA2016-SakaiT.pdf . Read 10 Dec 2026, full text.
- Sakai, T., "Statistical significance, power, and sample sizes: a systematic review of SIGIR and TOIS, 2006-2015". SIGIR 2016, pp. 5-14, DOI 10.1145/2911451.2911492. Third-party mirror: https://static.aminer.org/pdf/20170130/pdfs/sigir/wsby64dh28ioeolu9rzgt5dvmsjmahi3.pdf . Read 10 Dec 2026, full text of the mirror; not checked against ACM.
- Sakai, T., "Topic set size design". Information Retrieval Journal 19(3): 256-283, 2016, DOI 10.1007/s10791-015-9273-z. GAP: not read (Springer returned a login page); described only through the two Sakai 2016 papers.
- Carpenter, J., Bithell, J., "Bootstrap confidence intervals: when, which, what? A practical guide for medical statisticians". Statistics in Medicine 19(9): 1141-1164, 2000, DOI 10.1002/(SICI)1097-0258(20000515)19:9<1141::AID-SIM479>3.0.CO;2-F. Copy: https://www.tau.ac.il/~saharon/Boot/10.1.1.133.8405.pdf (provenance not verified). Read 10 Dec 2026, full text.
- Brown, L. D., Cai, T. T., DasGupta, A., "Interval estimation for a binomial proportion". Statistical Science 16(2): 101-133, 2001, DOI 10.1214/ss/1009213286. GAP: not read in full. The publisher blocked automated access and the Penn copy returned 403. Search snippet only (UNVERIFIED).
- Brown, L. D., Cai, T. T., DasGupta, A., "Confidence intervals for a binomial proportion and asymptotic expansions". Annals of Statistics 30(1): 160-201, 2002, DOI 10.1214/aos/1015362189. Search snippet only (UNVERIFIED); the PDF returned empty.
- Webber, W., Moffat, A., Zobel, J., "Statistical power in retrieval experimentation". CIKM 2008, pp. 571-580, DOI 10.1145/1458082.1458158. Abstract page: https://people.eng.unimelb.edu.au/ammoffat/abstracts/wmz08cikm.html . Read 10 Dec 2026, summarising fetch; full text not read (ACM returned 403).
- DiCiccio, T. J., Efron, B., "Bootstrap confidence intervals". Statistical Science 11(3), 1996, DOI 10.1214/ss/1032280214. GAP: PDF empty; search snippet only (UNVERIFIED).
- Phipson, B., Smyth, G. K., "Permutation P-values should never be zero". Statistical Applications in Genetics and Molecular Biology 9(1), art. 39, 2010, DOI 10.2202/1544-6115.1585; arXiv:1603.05766. https://arxiv.org/pdf/1603.05766 . Read 10 Dec 2026, full text.
- Holm, S., "A simple sequentially rejective multiple test procedure". Scandinavian Journal of Statistics 6(2): 65-70, 1979. GAP: not read; the rule is taken from Otero and colleagues.
- Brannath, W., Kluge, L., Scharpenberg, M., "Informative simultaneous confidence intervals for graphical test procedures". arXiv:2402.13719v3, 2024. https://arxiv.org/pdf/2402.13719 . Read 10 Dec 2026, full text; the Strassburger and Bretz (2008) bounds are secondhand.
- McNemar, Q., "Note on the sampling error of the difference between correlated proportions or percentages". Psychometrika 12(2): 153-157, 1947, DOI 10.1007/BF02295996. GAP: not read (Springer returned a login page).
- Fagerland, M. W., Lydersen, S., Laake, P., "The McNemar test for binary matched-pairs data". BMC Medical Research Methodology 13: 91, 2013, DOI 10.1186/1471-2288-13-91. Search snippet only (UNVERIFIED); PMC returned a CAPTCHA and was not bypassed.
- Agresti, A., Coull, B. A., "Approximate is better than 'exact' for interval estimation of binomial proportions". The American Statistician 52(2): 119-126, 1998. Cover page only; the body is a scanned image. Newcombe, R. G., Statistics in Medicine 17: 857-872, 1998: search snippet only (UNVERIFIED).
- Committed simulations (worked calculations, not sources): `docs/research/sim_q13h.py` (seed 20261210) and `docs/research/sim_q13h_ceiling.py` (seed 20261212).

Bearing on the plan: D15 (paired t-test with Holm; paired t intervals for differences; beta-on-sum intervals for single means; percentile, Wilcoxon and bootstrap-shift dropped), D16 (Clopper-Pearson for proportions, with minimum coverage as the criterion), D17 (Holm family of two), and D18 (60 answerable questions minimum, 80 welcome; 14.4 and 13.0 points at SD 0.3 for 44 answerable).

### Q14. recall@k when a question has more matches than k

When a question has more matches (|E|) than k, recall@k has a ceiling below 1 under uncapped recall. The standard tools do not agree on the fix. This entry records the conventions and the size of the ceiling on the stress slice.

**Q14a, what standard tools do.** trec_eval's recall divides the hits in the top k by |E|, so the best attainable value is min(k, |E|)/|E|. Its source says recall "does not average well" (raw source `m_recall.c`, checked by the parent). pytrec_eval is a Python interface to trec_eval (README, summarising fetch). BEIR defines R_cap@k, which divides by min(k, |E|), so a perfect retriever reaches 1 (raw source `custom_metrics.py`, checked by the parent). BEIR's main score is nDCG@10 (Table 2: "All scores denote nDCG@10", checked by the parent). Recall is secondary: Table 9 gives Recall@100, capped on the datasets it marks, and Appendix G defines R_cap@k. The BEIR paper gives the reason for the cap: with 500 relevant documents, uncapped R@100 is at most 0.2 (full text). MTEB's `retrieval_metrics.py` defines the same capped function but does not call it in that module. Whether MTEB reports it was not checked (summarising fetch, branch main). R-precision and nDCG@k have a ceiling of 1 by construction (trec_eval source, summarising fetch). LIMIT (two relevant documents per query) and QUEST (K at or above the largest |E|) avoid the ceiling by design (summarising fetch of arXiv HTML). TREC has large expected sets: Buckley and Voorhees (2004, full text) report an average of 94.6, 67.3 and 60.7 relevant documents per topic for TREC-8, -10 and -12.

**Q14b, the stress slice (worked calculation, not a source).** The generator keeps a draw only if its expected set has 1 to 10 listings, so each |E| is complete over the 320 listings. Over the 300 queries, |E| is distributed 1: 88; 2: 54; 3: 35; 4: 43; 5: 22; 6: 15; 7: 12; 8: 14; 9: 12; 10: 5 (mean 3.42). The mean ceiling, the mean of min(k, |E|)/|E|, is 0.499 at k = 1 (212 of 300 queries below 1), 0.819 at k = 3 (123 of 300) and 0.937 at k = 5 (58 of 300). All three were checked by the parent against `data/stress/stress_slice.csv`. By conjunct count (100 queries each), the ceiling at k = 1, 3 and 5 is 0.339, 0.796 and 0.958 for one conjunct; 0.529, 0.733 and 0.860 for two; and 0.628, 0.929 and 0.992 for three (checked by the parent). Conjunct count and community presence both change |E|. At two conjuncts and k = 1, the ceiling is 0.865 with a community (n = 53, mean |E| 1.34) and 0.151 without (n = 47, mean |E| 7.38). The two groups average to 0.529 (round 1 worked figures, not checked by the parent). A stress table by conjunct count alone is therefore confounded with the ceiling. The owner's set does not yet exist, so its ceilings are unknown.

**Q14c, does a paired design remove the ceiling?** Uncapped recall for each question equals its capped recall times min(k, |E|)/|E|. The ceiling therefore sets each question's weight in a mean. It does not change which system leads within that question, but it can change the sign of the mean. Worked example (arithmetic, checked by the parent): at k = 3, query s has |E| = 4 and system A has one more hit than B. Query b has |E| = 10 and B has two more hits than A. The uncapped mean difference, A minus B, is +0.025, so A leads. The capped mean difference is -0.1667, so B leads. The sign flips. A paired design therefore does not make ceilings irrelevant in general. Whether it flips on the stress slice needs a run, which round 1 did not do.

**Pre-registered outcome.** The round 1 condition was this. If standard tools cap, and the ceilings are well below 1 and vary by question type, the plan adds a capped recall or changes its primary metric before the run and flags the change to the owner. The plan holds if a paired design makes ceilings irrelevant to the declared comparisons. Result: met at k = 1 and 3, and weakly met at the declared primary, k = 5 (mean ceiling 0.937, with 58 of 300 queries below 1). The standard tools split, with BEIR capping and trec_eval not. The hold condition, that a paired design makes ceilings irrelevant, fails by the worked example in Q14c.

Sources:
- Thakur, N., Reimers, N., Rücklé, A., Srivastava, A., Gurevych, I., "BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models". arXiv:2104.08663; NeurIPS 2021 Datasets and Benchmarks Track. https://arxiv.org/pdf/2104.08663 . Read 10 Dec 2026, full text (extracted); Table 2 statement checked by the parent.
- BEIR code, `beir/retrieval/custom_metrics.py`, branch main. https://raw.githubusercontent.com/beir-cellar/beir/main/beir/retrieval/custom_metrics.py . Read 10 Dec 2026, raw source (checked by the parent).
- trec_eval (NIST), `m_recall.c`, branch master. https://raw.githubusercontent.com/usnistgov/trec_eval/master/m_recall.c . Read 10 Dec 2026, raw source (checked by the parent).
- pytrec_eval README. https://raw.githubusercontent.com/cvangysel/pytrec_eval/master/README.md . Read 10 Dec 2026, summarising fetch.
- MTEB, `mteb/_evaluators/retrieval_metrics.py`, branch main (version not recorded). Read 10 Dec 2026, summarising fetch.
- Buckley, C., Voorhees, E. M., "Retrieval evaluation with incomplete information". SIGIR 2004, pp. 25-32, DOI 10.1145/1008992.1009000. NIST copy: https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=150469 . Read 10 Dec 2026, full text (extracted).
- Malaviya et al., "QUEST", arXiv:2305.11694, 2023. https://arxiv.org/html/2305.11694 . Read 10 Dec 2026, summarising fetch of HTML.
- Weller et al., "On the Theoretical Limitations of Embedding-Based Retrieval" (LIMIT), arXiv:2508.21038 v2. https://arxiv.org/html/2508.21038v2 . Read 10 Dec 2026, summarising fetch of HTML.

Bearing on the plan: D19. The owner names the recall definition before the run, either uncapped (trec_eval) or capped (BEIR's R_cap@k). The runner reports the mean ceiling beside every recall figure, including each stress-slice cell, and the plan drops any claim that ceilings do not matter to paired comparisons.

### Q15. Incomplete and inconsistent labels from one assessor

The owner labels alone, so two questions matter. Do the labels miss relevant listings (incompleteness)? Do they change when re-labelled (inconsistency)? The sources below are TREC-scale, with many systems and topics. They show direction, not size, for this project.

**Q15a, incomplete labels.** Zobel (1998, full text from a third-party course copy) studies TREC-5: 61 runs, 50 queries, pool depth 100. Pooled judgements give reliable system comparisons, but recall is overestimated, because many relevant documents are never pooled. Buckley, Dimmick, Soboroff and Voorhees (2007, full text of the NIST author copy) report that the pool run sab05ror1 contributed 2,750 documents, 405 of them uniquely relevant. Removing its pooled contributions lowered its MAP from 0.266 to 0.202, a 23% drop. The next largest drop was 12%, and the others were 8% or less. A relevant listing that nobody pooled counts as a miss, so a system that finds it is penalised. Contrary evidence from the same paper: for TREC 2004 and 2005, MAP and bpref ranked systems almost identically. The stress slice's labels are complete by rule, so the slice cannot test incompleteness. Worked calculation (not a source): judging all 320 listings for each question costs 19,200 judgements at 60 questions and 25,600 at 80. Scoped to the 18 vague and comparison questions, it costs 5,760. The plan has no measure of how often vague-question labels miss a relevant listing.

**Q15b, inconsistent labels.** Voorhees (2000, IP&M 36(5): 697-716) reports, in the NIST abstract, very high correlations between system rankings under alternative judgements. The record gives no coefficient, topic count or assessor count. The full text was not reached (GAP). Bailey and colleagues (2008, SIGIR, DOI 10.1145/1390334.1390447) report, in an abstract summary, low agreement between gold, silver and bronze judges, with system scores and rankings differing only slightly. They say bronze judges may not substitute for topic experts. The NIST copy's wording differs, so the final version is UNVERIFIED, and no counts are given (GAP for full text). Buckley and Voorhees (2004, Table 2, MAP row, layout-extracted and confirmed on one line) give the MAP difference needed for 95% confidence as 9.7% of the best score on TREC-8 (50 topics), 18.2% on TREC-10 (50 topics) and 7.7% on TREC-12 (100 topics). The other rows' alignment is UNVERIFIED. Worked calculation (not a source, accepted by the parent's review): each question's paired difference lies between -1 and 1. One listing's label flip moves a question's difference by at most 1, so the mean moves by at most 1/44 = 2.3 points at 44 answerable questions. A whole-question relabel moves the difference by at most 2, so the mean moves by at most 4.5 points. Reversing a gap of g points in the worst case needs ceil(g/2.3) single-listing changes or ceil(g/4.5) whole-question relabels. For a 13-point gap that is six changes or three relabels. For a 5-point gap it is three changes or two relabels. The bound ignores changes that move a question into or out of the answerable set, because those change the denominator.

**Q15c, label reliability for one assessor.** Two pre-registered conditions were written before reading. Condition A: single-assessor self-agreement well below perfect (for example under 85% on repeated items), or written instructions measurably raise agreement. If met, the owner writes criteria for each vague and comparison question and re-labels a blind sample of 15 to 20 questions. Condition B: assessor errors at realistic rates rarely change which of two systems wins. If met, the plan holds with a label-sensitivity count only.

Self-consistency. Scholer, Turpin and Sanderson (2011, full text) tested near-duplicate document pairs (similarity 0.9 or higher) in TREC qrels. Table 1 counts pairs in which at least one document was judged relevant. The consistent shares are 85.2% (T123), 83.5% (T6), 81.3% (T78), 82.8% (wt10g binary), 81.2% (gov2 binary), 80.5% (wt10g trinary) and 76.1% (gov2 trinary), and the parent recomputed them from the counts. Six of the seven rows are below 85%. The TREC-6 interactive search-and-judge qrels show 92.3% consistent (the paper prints 8% inconsistent). The denominator counts only pairs with a relevant document. The pairs are near-duplicates judged at different times. Whether one assessor judged both members is UNVERIFIED. The same paper reports an inertia effect: P(relevant | previous relevant) was 42% (gov2) and 29% (wt10g), against 20% and 4% unconditionally (full text; not separately checked by the parent).

Instructions. Webber, Toth and Desamito (2012, SIGIR poster, DOI 10.1145/2348283.2348465) report, in summaries, that detailed guidelines "lead to no significant increase" in agreement. The poster itself was not opened (ACM gated). Webber's talk slides (University of North Carolina, 23 March 2012, full text, checked by the parent) say "No significant increase (or even clear positive trend)". Two assessors judged under general or detailed instructions. The trial on one topic (about 80 documents per treatment) showed agreement falling with detailed instructions, not significantly. The slides say the full sample was powered for a difference of 0.23 in agreement (215 documents per treatment at power 0.8), so smaller effects would not be detected. The result is for one topic, these instructions and these assessors. Scholer and colleagues' abstract says topic-specification detail does not appear to influence assessor errors. Sormunen (2002, abstract via summarising fetch; full text not read) argues that the threshold for "matches" matters more than the detail. Grossman and Cormack (2011), not read, argue that most appealed Legal Track errors were guideline failures, in an appeal-biased sample.

Assessor error and rankings. Parry and colleagues (2025, arXiv:2502.20937v2, full text, Table 5 row labels checked by the parent) had two secondary annotators re-judge each TREC DL'19 topic. Kendall's tau is 0.879 for the combination of annotator permutations and 0.897 in-sample. RBO is 0.888 and 0.902. They say system order "is not fully stable", with LLM-based or distilled systems as outliers. Two example topics had Fleiss' kappa of 0.06 and 0.08. Topic and run counts were not extracted. Voorhees's talk "Philosophy of IR Evaluation" (undated slides, full text) describes three independent judgement sets for each of 48 TREC-4 topics. It reports run rankings as highly correlated across sets, with no figures on the slides. Scholer's Table 6 (full text) splits each topic's relevant documents into early and late halves. Kendall's tau between system orders ranged from 0.396 (TREC 8) to 0.702 (TREC 9), and top-10 overlap fell as low as 0.176 (TREC 8). The paper attributes part of the effect to DocID sorting, a confound. Carterette and Soboroff (2010) and Bailey and colleagues (2008) are GAP for full text.

**Pre-registered outcome (parent's review).** Condition A is met on its first limb: six of the seven Scholer rows fall below 85%, with the caveats above. Its instruction limb is not met: there was no significant increase, the trial's direction was negative, and the design was powered only for large effects. Condition B is undetermined. Primary sources show ranking stability in some settings and large order effects in others. None measures pairwise swap rates at four systems. The pre-registered action is therefore for the owner to write match criteria, with an explicit threshold for "matches", for each vague and comparison question. The owner also re-labels a blind sample of 15 to 20 questions, at least a day later, and reports agreement with its denominator. Both are the owner's time, estimated at 1 to 3 hours. The runner adds compute only: a fragility count for each declared comparison, and listing order randomised per question with the order logged, because of the inertia effect.

Sources:
- Zobel, J., "How reliable are the results of large-scale information retrieval experiments?". SIGIR 1998, pp. 307-314, DOI 10.1145/290941.291014. Third-party course copy: https://www.cs.cornell.edu/courses/cs574/2002fa/assignments.org/zobel-sigir98.pdf (not checked against ACM). Read 10 Dec 2026, full text (extracted).
- Buckley, C., Dimmick, D., Soboroff, I., Voorhees, E. M., "Bias and the limits of pooling for large collections". Information Retrieval 10(6): 491-508, DOI 10.1007/s10791-007-9032-x. NIST author copy: https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=51236 . Read 10 Dec 2026, full text (the Springer copy returned a login page).
- Buckley and Voorhees (2004), as in Q14.
- Voorhees, E. M., "Variations in relevance judgments and the measurement of retrieval effectiveness". IP&M 36(5): 697-716, 2000. NIST record: https://www.nist.gov/publications/variations-relevance-judgments-and-measurement-retrieval-effectiveness . Read 10 Dec 2026, summarising fetch of the abstract. GAP for full text.
- Voorhees, E. M., "Philosophy of IR Evaluation" (slides, undated). https://www.ercim.eu/publication/ws-proceedings/CLEF2/vorhees.pdf . Read 10 Dec 2026, full text (extracted).
- Bailey, P., Craswell, N., Soboroff, I., Thomas, P., de Vries, A. P., Yilmaz, E., "Relevance assessment: are judges exchangeable and does it matter?". SIGIR 2008, DOI 10.1145/1390334.1390447. Abstract page: https://www.microsoft.com/en-us/research/publication/relevance-assessment-are-judges-exchangeable-and-does-it-matter/ . Read 10 Dec 2026, summarising fetch; author lists differ between sources. GAP for full text.
- Scholer, F., Turpin, A., Sanderson, M., "Quantifying test collection quality based on the consistency of relevance judgements". SIGIR 2011, pp. 1063-1072, DOI 10.1145/2009916.2010057. https://marksanderson.org/files/papers/sigir2011-scholer.pdf . Read 10 Dec 2026, full text (extracted: sections 1 to 4.4, Tables 1, 5 and 6).
- Webber, W., Toth, B., Desamito, M., "Effect of written instructions on assessor agreement". SIGIR 2012, pp. 1053-1054, DOI 10.1145/2348283.2348465. Read 10 Dec 2026, summaries only; the poster was not opened (ACM gated). GAP.
- Webber, W., "Do detailed instructions improve assessor agreement?" (talk slides, University of North Carolina, 23 March 2012). https://ediscovery.umiacs.umd.edu/talks/unc12.pdf . Read 10 Dec 2026, full text (extracted; checked by the parent).
- Sormunen, E., "Liberal relevance criteria of TREC: counting on negligible documents?". SIGIR 2002, pp. 324-330, DOI 10.1145/564376.564433. Read 10 Dec 2026, summarising fetch of the abstract. GAP for full text.
- Parry, M., Fröbe, M., Scells, H., Schlatt, F., Faggioli, G., Zerhoudi, S., MacAvaney, S., Yang, E., "Variations in Relevance Judgments and the Shelf Life of Test Collections". SIGIR 2025; arXiv:2502.20937v2. https://arxiv.org/pdf/2502.20937 . Read 10 Dec 2026, full text (extracted; Table 5 row labels checked by the parent on the arXiv HTML).
- Carterette, B., Soboroff, I., 2010, NIST record: https://www.nist.gov/publications/effect-assessor-errors-ir-system-evaluation . Read 10 Dec 2026, summarising fetch of the abstract. GAP for full text.

Bearing on the plan: D20. The owner's labelling protocol stays with the owner: a recorded route for how expected IDs were found, written match criteria, and a blind re-label of 15 to 20 questions. The runner adds a fragility count for each declared comparison and logs the listing order. Label-driven rankings are not claimed stable.

### Q16. Serving Qwen3-Embedding-0.6B with TEI on this CPU

The plan serves the model with Text Embeddings Inference (TEI) on the owner's AMD Ryzen 7 5800H. This CPU has AVX2 and FMA3 and no AVX-512 flags (checked by the parent on this machine). The question is whether TEI's CPU path returns the model's own vectors, and what the Monday gate must check. Round 1 set four change conditions before reading. None is met on the evidence read, but condition 2 (TEI output matches the model's reference on the real weights) is not closed, because no source compares the two on this model. Round 2 set four more. Condition 1 (the official CPU image fails on AMD) is partly met. Conditions 2 to 4 are not met: an ONNX route exists, a batch control exists, and the Python wheels exist.

Release and image. TEI first supported Qwen3 in v1.7.2, with CPU support added in PR #632 (merged 12 June 2025; the year is inferred from the linked PR dates). The latest release is v1.10.1 (2 December 2026), and v1.10.0 came on 25 November 2026. The tag `cpu-1.10` is a moving alias: it resolves to the same manifest as `cpu-1.10.1`, digest sha256:65757d88b73e0a897d63716e4069116e90789b3dd7524dab420133f175e3718f. The registry manifests were read with curl, with no blobs pulled, and the parent confirmed the digests. The GPU tag `86-1.10` (Ampere) has digest sha256:097109eeac801e1ddc330d555261715a504517b2b8a9f3c7e30c0a5262d0c0c6. It serves only the optional GPU profile.

*Worked calculation (not a source).* The linux/amd64 manifest of `cpu-1.10` lists 13 layers totalling 240,019,868 bytes, plus a 5,288-byte config: 240,025,156 bytes, about 240 MB compressed. The linux/amd64 manifest of `86-1.10` gives 3,146,112,252 bytes, about 3.15 GB. These are sums of manifest layers, not registry size pages.

Pooling, prompt and dimensions. The model's `1_Pooling/config.json` selects last-token pooling, with 1,024 dimensions. TEI reads that file when no `--pooling` flag is given (router source, summarising fetch). The Qwen3 model file, which sets padding, was not read. PR #975 says TEI pads Qwen3 inputs on the left (summarising fetch). The query prompt in `config_sentence_transformers.json` is "Instruct: Given a web search query, retrieve relevant passages that answer the query" followed by a newline and "Query:", with no space after the colon. The plan's format matches that file. TEI adds the prompt only when a `prompt_name` is sent. `/embed` accepts `prompt_name`, but `/v1/embeddings` does not, so the plan adds the prefix on the client. The card's TEI example writes "Query: " with a space. It also swaps the GPU and CPU image tags: it pairs `cpu-1.7.2` with `--gpus all`, which the parent records as a card error. `/embed` normalises by default. Its `dimensions` field keeps the first N values and then normalises. Omitting the field returns all 1,024 values. The plan's client-side cut to 256 values (D6(a)) therefore works, and TEI's own cut would give the same first 256 values, renormalised, with the same cosine ranking.

Batch dependence. Before v1.10.0, batching changed Qwen3 output on CPU. Issue #882 reports that the official `cpu-1.9` image (TEI 1.9.3) gave cosine 0.142477 between an equal-length `[A, A]` batch and a single call. That figure is in a comment on the issue. The issue body gives 0.613198 as the negative-control figure (parent check, browser full text). PR #883 fixed the problem, and the v1.10.0 release notes list it (parent confirmed). The real-weight checks in #883 ran on CUDA only, not on CPU (summarising fetch). Issue #974 (Candle on CPU, v1.9.4) returned padding states for shorter batched inputs, and PR #975 fixed it. Both concern `/embed_all`, which returns token-level states, not the pooled `/embed` route the plan uses (parent correction). Repeat-call and batch differences also appeared in 2025 releases (#649, #704; summarising fetch).

Reference agreement. Issue #642 (June 2025, closed 18 June 2025) reported that TEI's Qwen3-Embedding cosines against sentence-transformers were "often <0.2" (parent confirmed). Issue #1008 (open, 28 November 2026) reports that `do_lower_case` was not applied, giving cosine 0.57 against sentence-transformers for a different model (parent confirmed). So the same class of error has recurred after 1.10.0. A self-consistency check cannot see it. The plan has no sentence-transformers comparison, and round 4a's statement that it does is wrong. D21 adds a check against the model card's published matrix, which needs no download beyond the model itself. A full comparison on CPU needs PyTorch and sentence-transformers, and is an owner option.

Model and sizes. Revision 97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3 (last modified 20 April 2026), Apache-2.0, not gated. Exact sizes from the Hugging Face tree, checked by the parent: `model.safetensors` 1,191,586,416 bytes; `tokenizer.json` 11,423,705; `vocab.json` 2,776,833; `merges.txt` 1,671,853; `tokenizer_config.json` 9,706. The four tokenizer and configuration files total 15,882,097 bytes, and the five files total 1,207,468,513 bytes, about 1.21 GB (worked calculations). The model card's usage example gives a 2 x 2 query and document cosine matrix of [[0.7646, 0.1414], [0.1355, 0.6000]] with sentence-transformers and transformers in fp32, and [[0.7620, 0.1408], [0.1358, 0.6014]] with vLLM. The two implementations differ by up to 0.0026 (raw model card at the pinned revision, read by the parent with curl). The card's example uses the task "Given a web search query, retrieve relevant passages that answer the query", the queries "What is the capital of China?" and "Explain gravity" in the form "Instruct: {task}\nQuery:{query}", and two documents with no instruction: "The capital of China is Beijing." and a sentence on gravity. The gate copies the exact strings from the card at the pinned revision.

Python 3.15. FastAPI 0.166.0, pydantic 2.14.4, pydantic-core 2.50.5 (cp315 wheels for manylinux and win_amd64), uvicorn 0.56.0, pgvector 0.5.1 and httpx 0.29.0 all have wheels for Python 3.15 (summarising fetch of PyPI JSON). psycopg-binary 3.3.10 has a cp315 manylinux x86_64 wheel, 3,927,921 bytes (parent confirmed). Starlette, anyio, typing-extensions, typing-inspection, annotated-types, h11, click and sniffio have pure-Python wheels at their latest versions (summarising fetch). Not checked: annotated-doc, opentelemetry-api and the compiled extras of `uvicorn[standard]`.

MKL and AMD. The v1.10.1 Dockerfile builds the runtime with the `mkl` feature. Its base stage sets `MKL_ENABLE_INSTRUCTIONS=AVX512_E4` and `LD_PRELOAD=/usr/local/libfakeintel.so`. The preloaded shim returns 1 from `mkl_serv_intel_cpu_true`, so MKL skips its Intel CPU check (Dockerfile, parent confirmed). The `http` stage is probably the source of the `cpu-*` tags; this is inferred, because `matrix.json` was not read. Intel documents the setting as a request with a fallback: on an Intel processor, an unsupported instruction set falls back to a supported path, and the feature "is not available on non-Intel processors". On this AMD CPU, with the shim, the image's behaviour is undocumented. The setting requests an instruction set and does not force AVX-512. Two 2025 reports describe failures on AMD. Issue #636 (June 2025, an AMD cloud instance) reported MKL SGEMM errors with Qwen3-Embedding-0.6B and was closed on 9 September 2025 with no linked fix. Issue #728 (September 2025) was mainly an MKL compile and link failure when building from source on AMD and Intel. Its one runtime report came from the official `cpu-latest` image on AMD with Qwen3-Embedding-4B, logging "Intel MKL ERROR" during warm-up. The maintainer advised against MKL on AMD and suggested ONNX. The risk on `cpu-1.10.1` is not established either way. Round 4a sampled the 200 most recent TEI items, 61 of them since 1 November 2026, and found no MKL or AMD bug report. It did not re-read #636 or #728 for later comments. A search snippet calls `MKL_DEBUG_CPU_TYPE` undocumented. That is UNVERIFIED on a primary page, and the plan does not use it.

ONNX fallback. TEI's backend order tries ORT first when it is compiled in, then Candle, then Python. The official repo has no ONNX file, so the image uses Candle (issue #728, comment 4). The ORT backend takes only float32 weights. Its maximum batch size is 8 (source, summarising fetch). The candidate is `onnx-community/Qwen3-Embedding-0.6B-ONNX`. Its fp32 files are `onnx/model.onnx` at 307,161,415 bytes and `onnx/model.onnx_data` at 2,093,436,928 bytes, which total 2,400,598,343 bytes, or 2.40 GB (parent confirmed the sizes). The repo states no licence. Issue #714 (TEI 1.8.1, September 2025) failed in ORT on external tensor offsets for a Qwen3 ONNX file, with no visible fix. Issue #1011 (30 November 2026, open) reports that INT8 ONNX weights need renaming and run 2.5 times slower than FP32 on CPU (round 4a, summarising fetch). That is the ONNX backend, not the Candle path the plan uses. ORT's output was never compared with the reference.

Determinism controls. The router flag `--max-batch-requests` has an environment variable `MAX_BATCH_REQUESTS`. The queue (`core/src/queue.rs`) holds one encoded input per entry, and a batch stops when it reaches that cap (router and queue source at v1.10.1, parent confirmed). With `MAX_BATCH_REQUESTS=1`, each batch holds one input, so padding cannot differ between batches. This control is read from source and not yet tested on CPU. Corrected by the run F addendum below: on the CPU backend TEI overrides the setting with a batch size of 4, so one input per batch rests on the client sending requests one at a time. One edge case appears in `next_batch`: an entry longer than `max_batch_tokens` (default 16384) returns nothing, and no validation for it was found in that file. The listings are far shorter than that, so the case matters only for long inputs.

Fallbacks. D21's first fallback is `MKL_ENABLE_INSTRUCTIONS=AVX2`. It needs no download and is untested. The other fallbacks each need the owner's approval, with the name, source and size stated: the GPU image (about 3.15 GB), a source-built image without MKL (a heavy Docker build with no published image), or the ONNX export (2.40 GB, no licence). Each is a different route with its own test.

Options costed in round 2, kept for the owner's approval request (none is chosen here):

| Option | What it changes | Cost and approval |
| --- | --- | --- |
| A. Keep cpu-1.10 with Candle, plus a gate | Add `MAX_BATCH_REQUESTS=1` and an AMD gate that compares vectors with a sentence-transformers reference on a sample | Image about 240 MB; the reference needs PyTorch, whose install size was not measured, and its own approval |
| B. ORT route on the same image, with fp32 ONNX | Serves from the `onnx-community` repo, so the plan must name that repo and revision | 2.40 GB download with name, source and size for approval; no licence stated; vectors must be checked; ORT batch cap is 8 |
| C. Source-built TEI at v1.10.1 without `mkl` | Candle or ORT on CPU with no MKL path | No published image; heavy Docker build; the only evidence is one comment in #728 |
| D. TEI Python backend or sentence-transformers in the API image | PyTorch path | Torch install, size not measured; last-token pooling not confirmed in the Python backend; own approval |
| E. GPU profile (`86-1.10`) | Not a CPU fallback; does not address the Zen 3 CPU | About 3.15 GB; separate approval |

Sources:
- TEI releases page, v1.10.0 and v1.10.1 release notes, https://github.com/huggingface/text-embeddings-inference/releases . Summarising fetch; the release list and PR numbers were confirmed by the parent in browser full text. Read 10 Dec 2026.
- PRs #627 (merged 10 June 2025) and #632 (merged 12 June 2025), https://github.com/huggingface/text-embeddings-inference/pull/632 . Summarising fetch. Read 10 Dec 2026.
- Container registry manifests, `ghcr.io/huggingface/text-embeddings-inference`, tags `cpu-1.10`, `cpu-1.10.1` and `86-1.10`, with their linux/amd64 children. Manifest JSON read with curl and an anonymous pull token; no blobs pulled. Read 10 Dec 2026 (full text; digests confirmed by the parent).
- Issues #882, #642, #649, #704, #714, #728, #636, #974, #1008 and #1011, and PRs #883, #975 and #638, https://github.com/huggingface/text-embeddings-inference/issues/882 and the same path for the others. Summarising fetch, except #882 (comment and body), #642, #728, #974, #975 and #1008, which the parent confirmed in browser full text or by title. Read 10 Dec 2026.
- Qwen/Qwen3-Embedding-0.6B at revision 97b0c614: `1_Pooling/config.json`, `config_sentence_transformers.json`, `tokenizer_config.json` and the model card, https://huggingface.co/Qwen/Qwen3-Embedding-0.6B . JSON and config files by summarising fetch; the model card read raw by the parent with curl. Read 10 Dec 2026.
- Hugging Face API, model tree for the same revision, https://huggingface.co/api/models/Qwen/Qwen3-Embedding-0.6B/tree/main?recursive=true . Sizes confirmed by the parent. Read 10 Dec 2026.
- TEI source at tag v1.10.1: `Dockerfile`, `router/src/main.rs`, `core/src/queue.rs` (raw GitHub; parent confirmed), and `core/src/infer.rs`, `core/src/tokenization.rs`, `backends/src/lib.rs`, `backends/ort/src/lib.rs` (summarising fetch). Read 10 Dec 2026.
- Intel, Developer Guide for oneMKL (Linux), "Instruction Set-Specific Dispatching", current version, https://www.intel.com/content/www/us/en/docs/onemkl/developer-guide-linux/current/instruction-set-specific-dispatch-on-intel-archs.html . Browser full text, read by the parent. Read 10 Dec 2026.
- `onnx-community/Qwen3-Embedding-0.6B-ONNX`, Hugging Face API tree and model metadata, https://huggingface.co/api/models/onnx-community/Qwen3-Embedding-0.6B-ONNX . Summarising fetch; sizes confirmed by the parent. Read 10 Dec 2026.
- PyPI JSON for FastAPI, pydantic, pydantic-core, uvicorn, pgvector, httpx, psycopg-binary, starlette, anyio and others, for example https://pypi.org/pypi/fastapi/0.166.0/json . Summarising fetch; the psycopg-binary wheel was confirmed by the parent. Read 10 Dec 2026.
- AMD Ryzen 7 5800H CPU flags on this machine, read with numpy on the system Python. Direct check by the parent, 10 Dec 2026.

Run F addendum (13 December 2026, measured on this machine, not a source): the TEI log at v1.10.1 printed `forcing max_batch_requests=4` because the Candle CPU backend reports a maximum batch size of 4, and `router/src/lib.rs` (tag v1.10.1, read raw by the parent) replaces the configured value with the backend's. `MAX_BATCH_REQUESTS=1` is therefore not what keeps one input per batch; the client's sequential requests are. Warm-up at the default `max_batch_tokens` of 16,384 was killed for memory (exit 137, OOMKilled) in the 8 GB Docker VM; `MAX_BATCH_TOKENS=2048` started in 2.7 to 3.1 GiB.

Bearing on the plan: feeds D21 (image pins by digest, `MAX_BATCH_REQUESTS=1` with one text per request, the model-card matrix check, and the gate checks) and D5 (the vector cache, which batching would otherwise make depend on how the loader batched listings). The Python 3.15 package list stands; no decision number depends on it. D21's first fallback is `MKL_ENABLE_INSTRUCTIONS=AVX2`, which is untested on this CPU.

### Q17. BM25 variant and text analysis

The keyword baseline is Okapi BM25, written in project code. It uses Lucene-style IDF, ln(1 + (N - n + 0.5) / (n + 0.5)), with k1 1.2 and b 0.75, exact document lengths, the tokenizer `[a-z0-9]+`, no stemming and no stop words (`src/retrieval/bm25.py` and `src/documents.py`, read directly on 10 December 2026). Lucene's `BM25Similarity` uses the same IDF, with the added one that keeps the weight positive. Lucene's `StandardAnalyzer` with its default constructor has an empty stop-word set and no stemmer (raw source, Lucene main branch). Lucene stores document length in one byte, which is exact up to 40 tokens and rounded above that (round 2 reading of the source; not re-run by the parent). The built code uses exact lengths, which Kamphuis et al. show differ from Lucene's encoded default by at most 0.0007 AP.

*Worked calculation (not a source; checked by the parent).* Nine tokens appear in all 320 listings: aed, and, features, for, ft, in, include, sq and status. At N = 320 and n = 320, the built IDF is ln(1.00156), which is 0.00156. The classic form without the added one, ln((N - n + 0.5) / (n + 0.5)), gives -6.46. The built form keeps these template words near weightless. Listing lengths run from 26 to 56 tokens, with a median of 40 (checked by the parent). Under Lucene's one-byte encoding, 83 of the 320 listings (26%) would be stored one token short, all at lengths 41 to 55 (worked calculation, not re-run by the parent).

Pre-registered outcome. Before reading, the rule was: if a primary source shows that stemming or stop words move BM25 more than formula variants do, and that Lucene and Anserini both stem and drop stop words by default, the plan adopts that analysis or names the deviation. The first clause holds for stemming only. BM25S (Lu 2024) runs one implementation over BEIR datasets and scores NDCG@10. Its Table 2 is at k1 1.5, b 0.75, and there Snowball stemming adds 1.3 points on average (38.4 to 39.7, with stop words). Stop words add 0.1 on average, but 1.5 on ArguAna when stemming is off (48.3 against 46.8). Table 3 is at k1 1.2, b 0.75. Its five formula variants span 0.4 points on average. The Lucene variant at k1 0.9 and b 0.4 (the Anserini setting, not Lucene's default) adds 1.2 points on average (41.1 against 39.9), but the sign changes by dataset: +13.5 on FEVER, +11.0 on Touche and -7.9 on ArguAna. This is one implementation, with averages and no significance test. The second clause fails. Anserini stems and drops stop words by default, and Lucene's default analyzer does neither. So the README-deviation branch applies.

Kamphuis et al. (ECIR 2020) tested eight BM25 variants on three TREC newswire collections, with AP as the measure. ANOVA and Tukey's HSD found no significant differences between any variants on any collection. The AP spreads were 0.0055 on Robust04, 0.0181 on Core17 and 0.0054 on Core18. Their shared parameters are Anserini's defaults. Their paper says that people who write BM25 most likely mean Lucene's implementation. Their claim that stop-word choice often matters more than formula variants is an assertion, not a measurement in that paper. The reference defaults also differ. Elasticsearch uses k1 1.2 and b 0.75. The rank_bm25 source uses k1 1.5, b 0.75 and an epsilon floor of 0.25. Anserini uses Porter stemming, English stop words, k1 0.9 and b 0.4.

Contrary evidence. Stop-word choice moved ArguAna by 1.5 points and TREC-COVID by 0.7 to 1.2 points, so it is not always negligible. The newswire evidence uses long documents, and listings are 26 to 56 tokens. A reviewer who checks Anserini will see both the stemming and the k1 and b differences. No measured stemmed-against-unstemmed comparison on TREC English was read. Trotman, Puurula and Burgess (2014) was not read. The fetch failed, and the copy on the Wayback Machine was not downloaded, because downloads need the owner's approval. Robertson and Zaragoza (2009) were read from a saved copy, and their equations are partly garbled.

Options costed in round 2 (the parent chooses; D22 holds the primary arm):

| Option | What it buys | What it costs |
| --- | --- | --- |
| Keep the built form and name it (Lucene IDF with the added one, exact lengths, no stemming, no stop words, k1 1.2, b 0.75) | No change; matches Lucene's default analyzer | An Anserini-minded reviewer will see the stemming and k1, b differences; the README must say so |
| Monograph IDF without the added one | Matches the classic RSJ form | Template words get about -6.5 each; not recommended by this evidence |
| Porter stemming with Lucene's English stop list, before freezing | Matches Anserini; the one choice with a measured average effect | A stemmer dependency (approval); changes every listing's tokens, so it must precede the freeze |
| Pre-frozen Anserini-style arm (stemmed, k1 0.9, b 0.4), as a sensitivity arm | Shows the effect without changing the primary method | One more configuration; the plan already has four |
| Keep the regex tokenizer | No change; no listing contains a digit group (0 of 320, round 2 count) | A query such as "1,250,000" is split and will not match a bare-integer price |

Sources:
- Lu, X. H., "BM25S: Orders of magnitude faster lexical search via eager sparse scoring", arXiv:2407.03618, https://arxiv.org/abs/2407.03618 . Full HTML text; Tables 2 and 3 read from a PDF copy with pdftotext. Values confirmed by the parent. Read 10 Dec 2026.
- Kamphuis, C., de Vries, A. P., Boytsov, L., Lin, J., "Which BM25 Do You Mean? A Large-Scale Reproducibility Study of Scoring Variants", ECIR 2020, DOI 10.1007/978-3-030-45442-5_4, https://pmc.ncbi.nlm.nih.gov/articles/PMC7148026/ . Full text by extraction of the PMC HTML; Tables 1 and 2 confirmed by the parent. Read 10 Dec 2026.
- Apache Lucene, `BM25Similarity.java` and `StandardAnalyzer.java`, main branch, https://raw.githubusercontent.com/apache/lucene/main/lucene/core/src/java/org/apache/lucene/search/similarities/BM25Similarity.java . Raw source; the `StandardAnalyzer` default was confirmed by the parent. Not a release tag. Read 10 Dec 2026.
- Anserini, `DefaultEnglishAnalyzer.java` and `SearchCollection.java`, master, https://raw.githubusercontent.com/castorini/anserini/master/src/main/java/io/anserini/search/SearchCollection.java . Raw source; defaults confirmed by the parent. Read 10 Dec 2026.
- Thakur, N., et al., "BEIR", arXiv:2104.08663, https://arxiv.org/abs/2104.08663 . Full HTML text, setup section only. It names "default Lucene parameters (k=0.9 and b=0.4)". Read 10 Dec 2026.
- Elasticsearch reference, BM25 similarity, https://www.elastic.co/guide/en/elasticsearch/reference/current/index-modules-similarity.html . Full text via curl. Read 10 Dec 2026.
- rank_bm25, `rank_bm25.py`, master, https://raw.githubusercontent.com/dorianbrown/rank_bm25/master/rank_bm25.py . Raw source. Read 10 Dec 2026.
- Robertson, S., Zaragoza, H., "The Probabilistic Relevance Framework: BM25 and Beyond", Foundations and Trends in IR 3(4), 2009, DOI 10.1561/1500000019. Saved author copy read with pdftotext; sections 3.2 and 3.5.1; equations partly garbled. Read 10 Dec 2026.

Bearing on the plan: the README names the variant (Okapi BM25, Lucene IDF with the added one, exact lengths, the regex tokenizer, no stemming, no stop words, k1 1.2, b 0.75). It states the Anserini defaults (Porter stemming, English stop words, k1 0.9, b 0.4) as the deviation. Parameters stay fixed and are never tuned on the owner's set. Feeds D3 (BM25 kept) and D22 (variant named). A stemmed arm needs a stemmer dependency or a hand-written Porter stemmer, so it is not adopted for the primary arm. The plural-only row that D22 adds rests on evidence outside this entry.

### Q18. Linking amenity phrases without leaking scored data

The parsed-filter arm maps buyer phrases to a closed list of about 40 canonical amenity names (the round report's count; the plan was not re-read here). An embedding linker would match a phrase to a name by cosine similarity, and it needs a threshold for "no match". A threshold set on text that is later scored leaks. The question is whether a defensible threshold source exists.

Entity-linking papers tune NIL thresholds on labelled validation data, and the values are dataset-specific. Wiatrak et al. (2023) choose a NIL score threshold on a validation set that contains NIL mentions, to maximise NIL F1, and then apply it to test. BLINKout (Dong et al. 2023) reports a threshold baseline tuned on validation, at 0.85. Its threshold-based BLINK cross-encoder cutoffs are 0.95, 0.80 and 0.45 on three datasets, and the text read does not say how they were set. Zhu et al. (2023) use 0.5 on a combined similarity, with no stated provenance. Wu et al. (2020) evaluate only in-knowledge-base mentions and give no NIL threshold. The round 2 contrary note says these papers concern large knowledge bases, not a closed list of about 40 names. The parent did not re-read them.

Cosine values are not on one scale across inputs for BERT-family encoders. Ethayarajh (2019) finds contextual representations are not isotropic in any layer. Li et al. (2020) describe BERT sentence embeddings as anisotropic and propose a mapping to an isotropic space. Su et al. (2021) report that whitening improves isotropy. These are abstract-level findings for BERT-family encoders, and none measures a shift in cosine scale across queries. They are an analogy for Qwen3-Embedding, not evidence about it. No score distribution was measured for this model, so whether its cosines are comparable across phrases is UNVERIFIED. A cutoff is specific to its model, and a value such as 0.5 taken from another model says nothing here. A 2026 abstract (arXiv:2611.21519, abstract only, read in round 4a) reports that mean-pooled encoder cosine tracks text length. Qwen3 uses last-token pooling, so the finding does not transfer directly. Short phrases are the case that matters here.

The Qwen3-Embedding card gives the query format "Instruct: {task}\nQuery:{query}". It says that an instruction typically improves results by 1% to 5%, and that dropping it costs about 1% to 5% in most retrieval settings. The card's advice covers retrieval queries and gives no guidance for symmetric or short-text similarity. Phrase-to-name linking is closer to symmetric matching, so the format is untested for it. The technical report (arXiv:2506.05176) has no ablation with and without the query instruction (parent check, full text), so the card's 1% to 5% figure has no source there. The card's claim is therefore unverified in the report, and a development check is needed before any run.

Routes that need no leak. The threshold must not be set on the stress slice's query aliases (scored, and they share the parser's vocabulary; research C4), on the generator's description alias table (the listing text being retrieved, which the round report says the plan bars the parser from reading), or on the owner's questions (scored). The evidence supports these routes:
1. A development phrase list, written and committed before the first scored run, disjoint from the stress aliases, the description aliases and the owner's questions, with an overlap check committed beside it. It supplies the labelled data that the validation practice needs. Someone must write or approve it, under the owner's rule on test questions, and it must be fixed before the run.
2. Top-1 with a margin over top-2, and no global threshold. This is less exposed to a global shift in scores. The margin is a second constant, set on the list in route 1.
3. Exact matching only, with every unmapped phrase logged. There is no threshold and no leak, and the result is repeatable. Paraphrases are not linked. The stress slice still favours exact matching (C4), and the log measures the gap.
4. A public short-text similarity dataset, to set a threshold for the same model and query format. It touches no project data. It needs an approved download (name, source and size), and its domain differs. Not read in this round.
5. Drop embedding linking from the minimum version, which the plan already names as a fallback.

Contrary evidence. The BLINK and NIL papers concern large knowledge bases, not a closed list of about 40 names. Threshold tuning on validation data is standard, so a leak-free development list may be enough. The anisotropy evidence covers BERT-family encoders only. No score distribution was measured for Qwen3-Embedding. The card is silent on symmetric tasks. No counterexample to a leak-free fixed development list was found, and none to a single global threshold was measured for Qwen3.

Gap. Text-to-SQL value linking (RAT-SQL, BRIDGE, CodeS) is covered in C18, from the contrarian pass.

Sources:
- Wiatrak, M., et al., "Proxy-based Zero-Shot Entity Linking by Effective Candidate Retrieval", arXiv:2301.13318, https://arxiv.org/abs/2301.13318 . Full HTML text. Read 10 Dec 2026 (not re-read by the parent).
- Dong, H., et al., "Reveal the Unknown: Out-of-Knowledge-Base Mention Discovery with Entity Linking" (BLINKout), arXiv:2302.07189, https://arxiv.org/abs/2302.07189 . Full HTML text. Read 10 Dec 2026 (not re-read by the parent).
- Zhu, F., et al., "Learn to Not Link: Exploring NIL Prediction in Entity Linking", arXiv:2305.15725, https://arxiv.org/abs/2305.15725 . Full HTML text. Read 10 Dec 2026 (not re-read by the parent).
- Wu, L., et al., "Scalable Zero-shot Entity Linking with Dense Entity Retrieval", EMNLP 2020, arXiv:1911.03814, https://arxiv.org/abs/1911.03814 . Full HTML text, evaluation setup. Read 10 Dec 2026.
- Ethayarajh, K., "How Contextual are Contextualized Word Representations?", EMNLP 2019, arXiv:1909.00512, https://arxiv.org/abs/1909.00512 . Abstract. Read 10 Dec 2026.
- Li, B., et al., "On the Sentence Embeddings from Pre-trained Language Models", EMNLP 2020, arXiv:2011.05864, https://arxiv.org/abs/2011.05864 . Abstract. Read 10 Dec 2026.
- Su, J., et al., "Whitening Sentence Representations for Better Semantics and Faster Retrieval", arXiv:2103.15316, https://arxiv.org/abs/2103.15316 . Abstract. Read 10 Dec 2026.
- Liu, F., Shu, M., "Embedding Cosine Measures Text Length Before It Measures Homogenization", arXiv:2611.21519, first submitted 16 November 2026, v2 18 November 2026, https://arxiv.org/abs/2611.21519 . Abstract only, via the arXiv export API. Read 10 Dec 2026. - Qwen Team, Qwen/Qwen3-Embedding-0.6B model card, https://huggingface.co/Qwen/Qwen3-Embedding-0.6B . Summarising fetch for the instruction text. Read 10 Dec 2026.
- Zhang, Y., et al., "Qwen3 Embedding", arXiv:2506.05176, https://arxiv.org/abs/2506.05176 . Full text read by the parent; no instruction ablation. Read 10 Dec 2026.

Bearing on the plan: feeds D23. The primary parsed-filter arm matches canonical names exactly and logs every unmapped phrase (route 3). Embedding linking enters only as a separate, labelled descriptive row, and only if a development phrase list (route 1) is committed before the frozen run and the threshold is set on that list alone. Otherwise it goes to the backlog. Route 2 needs a second constant, and route 4 needs an approved download that was not read here.

### Q19. Embedding models and serving as of December 2026

The owner asked for the latest advances as of December 2026. The condition, set before reading (round 4a brief):

> Changes the plan (as an owner option) if an open-licence embedding model released or updated in 2026, with at most about 1.2 GB of weights, served by TEI on CPU, beats Qwen3-Embedding-0.6B on MTEB(eng, v2) retrieval by 3 points or more, verified on the leaderboard or the model's own report. Changes the plan's Monday TEI gate if a TEI release after 1.10.1, or a 2026 issue, changes the CPU / MKL / Qwen3 picture. Backlog if only larger models win. Report met / not met / not determinable, with evidence.

*Worked calculation (not a source).* Qwen3-Embedding-0.6B scores 61.828 unrounded on the ten MTEB(eng, v2) retrieval tasks (61.83 rounded). The bar is 64.83. Each candidate's score is the unweighted mean of its ten main scores (nDCG@10), read from the MTEB results repository. That mean reproduces the baseline figure, and the leaderboard's own formula was not read.

Baseline. The results repository scores the model at commit b22da495. The pinned revision 97b0c614 has the same `model.safetensors` LFS hash, so the 61.83 figure applies to the pinned weights (checked by the parent: `model.safetensors` has the same LFS object id, 0437e45c...e23fd, at both revisions).

Verdict. The model clause is not met. The TEI clause is not met as a change to the gate. The backlog clause is met. The round 4a verdict rested on 23 scored candidates, and that table is replaced as the basis for the verdict. The parent then scored every folder in the MTEB results repository, on the same ten tasks.

Sweep (parent, 10 December 2026). The sweep covered 809 model folders and 1,041 revision folders. It found 151 complete ten-task records, 172 partial records and 718 folders with none. One folder (`intfloat__e5-base`) could not be listed in the first sweep. The method was the github.com folder listing and raw per-task JSON, because the API quota had run out. The script is committed as `docs/research/mteb_sweep.py` (standard library, Python 3.14 or later). Its counts depend on the repository's state on the day it runs. A re-run of the committed script the same day, with retries, listed every folder: 1,043 revision folders, `intfloat__e5-base` included, with no fetch errors. It gave the same 151 complete records and the same ten at or above the bar, with 173 partial and 719 with none. The first sweep's unlisted folder was a transient failure. The partial records were screened on their own tasks against Qwen3-Embedding-0.6B on the same tasks (parent, from the re-run's output). Nine beat it by 3 points or more. None meets the clause. gte-Qwen2-7B-instruct, SFR-Embedding-2_R, stella_en_1.5B_v5, stella_en_400M_v5, NV-Embed-v2 and bge-en-icl were last modified in 2025 or earlier. Conan-embedding-v2 was created and last modified in April 2025. No Hugging Face repository was found for voyage-3-m-exp. Octen-Embedding-8B has 7.57 billion parameters (Hugging Face API, read by the parent). A third run, which counts parse failures, gave the same counts and 80 parse failures in 14 records. All 14 use MTEB's older 1.x file format, and none has files for more than six of the ten tasks, so none could be complete. The empty folders were not judged. A model with no MTEB record cannot be judged here.

Ten complete records are at or above 64.83. Two are small enough to matter, and they are covered below the table. The other eight fall outside the limit, for the reasons the table gives.

| Model | Ten-task mean | Size or licence (as recorded) | Why it is outside, or the small-model note |
| --- | --- | --- | --- |
| Yuan-embedding-2.0-en | 70.69 | 595,776,512 parameters, Apache-2.0 | Inside the size limit; see below |
| jcorners ingot-8b-r3 | 70.00 | 8B by name | At or above 4 billion parameters |
| Qwen3-Embedding-8B | 69.44 | 7.57B (TEI README) | At or above 4 billion parameters |
| geevec-embeddings-1.0 | 68.76 | Hugging Face repo has no weights | No open weights |
| Qwen3-Embedding-4B | 68.46 | 4.02B (TEI README) | At or above 4 billion parameters |
| ByteDance Seed1.5 | 67.45 | API | No open weights |
| QZhou-Embedding | 67.12 | 7.07B | At or above 4 billion parameters |
| Jasper-Token-Compression-600M | 66.19 | 607,312,896 parameters, MIT | Inside the size limit; see below |
| LGAI-Embedding-Preview | 66.18 | 7.11B | At or above 4 billion parameters |
| ByteDance Seed1.6 | 64.90 | API | No open weights |

Sizes are as recorded in the parent's sweep notes and the TEI README. The weights were not read.

Yuan-embedding-2.0-en. Created 27 November 2025 and last modified 28 November 2025, so it is outside the 2026 date clause. Apache-2.0, 595,776,512 parameters, `model.safetensors` 1,191,588,280 bytes, Qwen3ForCausalLM with last-token pooling. Its card says it is fine-tuned from Qwen3-Embedding-0.6B. Its MTEB metadata lists training datasets including NQ, MS MARCO and HotpotQA, and the public training-data field is empty. Per task, it scores SCIDOCS 59.9 against 24.4 for its base model and 32.7 for the next best of the 151 complete records. It scores TRECCOVID 98.3 (next best 95.0), CQADupstack Gaming 81.6 (next 76.2) and ClimateFEVER-HardNegatives 59.1 (next 49.0). It scores FEVERHardNegatives 77.2 against 88.9 for the base model. The run's arguments name a dataset file, but the data is not published. The mean is not taken as evidence of general retrieval quality.

Jasper-Token-Compression-600M. Created 14 November 2025, last modified 19 November 2025, MIT, 607,312,896 parameters, `model.safetensors` 1,214,661,536 bytes (about 1.21 GB). It uses custom model code through `auto_map` (`modeling_qwen3_jasper.py`), and TEI does not serve that architecture. It is not TEI-served, so it fails the serving condition.

TEI clause. No TEI release follows v1.10.1, published 2 December 2026 (releases list, read by curl and confirmed by the parent in browser full text). Among the 200 most recent TEI items, 61 since 1 November 2026, round 4a found no issue or PR that changes the CPU, MKL or Qwen3 picture on the plan's path. The Qwen3 padding fixes #974 and #975 concern `/embed_all`, which is token-level output, and not the pooled route the plan uses (parent correction). PR #959 (EmbeddingGemma-2, open) contains a CPU MKL test on a Ryzen 5 5600X with a minimum cosine of 1.000000 against sentence-transformers. That test is on a different model, and its throughput claim is the author's, unverified.

Backlog clause. Only larger models clear the bar. Qwen3-Embedding-4B (68.46) and 8B (69.44) are TEI-listed and exceed the size limit. They belong in the backlog, and the backlog's 8B row covers them.

Round 4a material, kept as its own report and not part of the verdict above:
- 2026 Hugging Face sample. A keyword search returned 8,105 repositories created in 2026. Of these, 644 looked like base embedding or ranking models and 214 fit the size window. Only one of the 214 had eng-v2 results at its current commit: `hotchpotch/bekko-static-embedding-v1`, at 39.5, a static model. The sample is not a census. Other 2026 models fall outside the size limit: embeddinggemma-2 (1.49 GB), pplx-embed-v1-0.6b and litil-embed-0.6b (2.38 GB fp32 each), and topk-embed-v1-small (2.2 billion parameters).
- 2026 arXiv abstracts, abstract level only. arXiv:2608.21494 (21 August 2026) separates single-vector from multi-vector retrieval exponentially. It is theoretical, cites LIMIT, and supports exact predicates choosing the result set. arXiv:2610.17742 (13 October 2026) reports that truncation loss under PCA varies by item and is hidden by averages. arXiv:2608.30130 (E-SENS, a training-free reranker for negation-sensitive retrieval) is a backlog option; its evaluation was not read. Other 2026 items from the search (2610.26824, 2610.41785, 2610.03651 and 2611.33668) were not read beyond their abstracts and have low bearing here.
- Small rerankers, backlog only. `christianengel/rerank-mini-68m` and `-17m` (Apache-2.0, created 6 December 2026) use a ModernBERT sequence-classification head. The TEI README lists ModernBERT re-rankers as an example family, but these models are not listed, so the TEI status is not determinable. No English quality result was read. Qwen3-Reranker-0.6B (2025, causal) and jina-reranker-v3 (2025, non-commercial) are not TEI-listed.

Sources:
- MTEB results repository (`embeddings-benchmark/results`), per-task JSON for the ten eng-v2 retrieval tasks, https://github.com/embeddings-benchmark/results/tree/main/results . Folder listing by github.com HTML and per-task JSON by raw read, for all 809 folders. Parent sweep, 10 Dec 2026.
- MTEB benchmark definitions, `mteb/benchmarks/benchmarks/benchmarks.py`, main branch, https://raw.githubusercontent.com/embeddings-benchmark/mteb/main/mteb/benchmarks/benchmarks/benchmarks.py . Raw file, full text by curl. Ten task names confirmed by the parent. Read 10 Dec 2026.
- Hugging Face model API and raw `config.json` and `README.md` for the named candidates, for example https://huggingface.co/api/models/Qwen/Qwen3-Embedding-0.6B . JSON and raw files by curl. Read 10 Dec 2026.
- Yuan and Jasper: Hugging Face model API JSON, the model tree API, raw `config.json`, `modules.json`, `1_Pooling/config.json` and `README.md`, Yuan's `args.json`, all read by the parent with curl. Read 10 Dec 2026.
- MTEB model metadata, embeddings-benchmark/mteb main, https://raw.githubusercontent.com/embeddings-benchmark/mteb/main/mteb/models/model_implementations/yuan_models_en.py (raw source), with `jasper_models.py` in the same folder. Read 10 Dec 2026.
- TEI releases API and v1.10.1 release notes, https://api.github.com/repos/huggingface/text-embeddings-inference/releases . Read by curl; confirmed by the parent in browser full text. Read 10 Dec 2026.
- TEI issues and PRs, 200 most recent, https://api.github.com/repos/huggingface/text-embeddings-inference/issues?state=all&sort=created&direction=desc&per_page=100 . Read by curl with bodies (round 4a). The parent checked the titles of #974 and #975 only. Read 10 Dec 2026.
- arXiv export API, abstracts of 2608.21494 and 2610.17742 (round 4a), https://export.arxiv.org/api/query . Atom abstracts, read by curl. Read 10 Dec 2026.
- Hugging Face keyword and filter search, 2026-created repositories, https://huggingface.co/api/models?search=<term>&sort=createdAt&direction=-1 . Round 4a, read by curl before the rate limit. Read 10 Dec 2026.

Bearing on the plan: feeds D27 (the model holds, with per-question counts of losses, gains and ties at 256 dimensions, beside the paired interval of D17) and D21 (the TEI gate is unchanged, and the image stays pinned by digest). The round 4a statement that the plan already has a sentence-transformers check is wrong (parent correction). The plan has no such check. D21 adds the model-card matrix check, and a full comparison stays an owner option. Nothing in the 2026 record changes the minimum version's model.

### Q20. Natural-language search over structured listings, and BM25 in Postgres, as of December 2026

Pre-registered condition (copied verbatim from the parent): "Changes the plan if a 2025-2026 primary source shows a standard method or benchmark for natural-language queries over structured listings (self-query, text-to-filter, query understanding into facets) that the plan's parsed-filters arm should be measured against, or if a Postgres BM25 extension is bundled in the pinned pgvector image. Backlog for hybrid or reranking advances. Holds otherwise. Report met / not met / not determinable, with evidence."

*Result: not met on either prong, so the plan holds (D24).* The image prong is not met: the pinned image bundles no BM25 extension. The parsed-filters prong is not met as written: no standard method or benchmark was found. Advances on hybrid search and reranking go to the backlog.

*Text-to-filter.* The only 2026 primary source found that measures filter extraction against a rule-based baseline is arXiv 2601.16492 (Siddiqui, Terikuti and Lu, submitted 23 January 2026). It turns conversational product queries into filters (price minimum and maximum, review count, rating, subcategory), applied before a FAISS search over product embeddings. The test catalogue has about 22,000 Amazon products from ESCI (Apache-2.0 licence field). Its 151 test queries are ESCI exact-match pairs rewritten with added constraints. Table 4 gives an overall exact match of 24.40% for the NER-plus-rules baseline, against 99.4% for the fine-tuned model, and price_max of 59.10% against 99.8% (checked by the parent). The abstract calls the queries manually crafted, while the body says they were sampled and rewritten; the text read does not resolve this. The rule-driven baseline wraps bert-base-NER in keyword and heuristic rules, so it is not a pure rule parser. Its benchmark release location was not found.

STaRK (arXiv 2404.13207, NeurIPS 2024 Datasets and Benchmarks) is the nearest benchmark over semi-structured records. It is dated 2024, so it cannot meet the condition alone. A scan of its baseline names (BM25, DPR, ColBERT, QAGNN and LLM retrievers) found no exact-filter parser; the result tables were not read cell by cell.

*Other 2026 papers, at the depth read.* arXiv 2603.09704 (10 March 2026) compares four LLMs on turning questions into Chroma metadata filters over a food-composition database. It reports high accuracy on easy and moderate questions, and failure when a constraint cannot be expressed in the metadata format. Read: abstract page and an HTML scan for baseline terms; no rule or exact-filter baseline was found, and this is not an exhaustive read. arXiv 2601.05513 (LEAPS, Taobao; 9 January 2026) reports larger retrieval gains with more constraints. Read: abstract page and HTML baseline list; three of its five baselines were read, and none is a structured-filter baseline. arXiv 2607.02387 (2 July 2026) is a geoscience dataset-discovery system that fuses a fine-tuned neural score with BM25 by convex combination, with the weight computed analytically. Read: abstract page and HTML method lines. Its data are 21,272 queries about datasets, not listings. LACONIC (arXiv 2601.01684, 4 January 2026) is a learned sparse retriever whose 8B model reaches 60.2 nDCG@10 on MTEB Retrieval. These are the authors' abstract claims, measured on a server node, and query encoding needs a multi-billion-parameter model.

*pgvector.* The v0.8.7 Dockerfile starts from the official postgres image and installs only pgvector, so no BM25 extension is bundled (raw source). Whether the published tag pgvector/pgvector:0.8.7-pg18 was built from that Dockerfile is an inference (UNVERIFIED); the image contents were not inspected. The plan pins the image by digest in section 8 and in `docker-compose.yml`, so the round 4b statement that it pins a tag only is wrong (parent correction). pgvector 1.0.0 (8 December 2026) makes HNSW iterative scans the default and sets IVFFlat probes to sqrt(lists). It adds no BM25, full-text or hybrid feature (CHANGELOG, checked by the parent). Its README warns that the HNSW default can slow distance-filtered queries (round 4b read; not checked by the parent). Its own hybrid guidance is reciprocal rank fusion or a cross-encoder, not a convex combination.

*Postgres BM25 extensions.* The search found four, with limited coverage. None is in the pinned image.
- pg_textsearch (Tiger Data, timescale/pg_textsearch): PostgreSQL License (licence field; LICENSE file not read). BM25 with k1 default 1.2 and b default 0.75 (checked by the parent from the README). README lists PostgreSQL 17, 18 and 19. Latest release v1.6.1 (5 December 2026) comes from the report's API read only.
- pgx-bm25 (pgexperts/pgx-bm25; installs as `bm25_native`): PostgreSQL License (LICENSE copyright PGX Inc., 2026). Okapi BM25 with k1 1.2 and b 0.75 defaults; Snowball stemming and stop words through `ts_lexize`, language English, fixed at index build. PostgreSQL 17 to 19. Release v1.0.0 dated 6 October 2026 (GitHub release); the announcement archive is dated 7 October 2026. Checked by the parent from the README and LICENSE.
- pg_search (ParadeDB, paradedb/paradedb): AGPL-3.0 (licence field; Enterprise commercial tier). Release v0.28.0 (8 December 2026). Scoring uses tantivy, whose source hard-codes k1 1.2 and b 0.75; whether pg_search uses those values is UNVERIFIED. PG 18 release artefacts were not checked.
- VectorChord-BM25 (supervc-stack/VectorChord-bm25): dual AGPLv3 or Elastic License v2 (LICENSE on main). Latest release 0.3.0 (dated 15 December 2025 in the API read). Its k1 and b defaults were not found (UNVERIFIED). It ships as a separate suite image.

*Hybrid fusion.* Bruch, Gai and Ingber (arXiv 2210.11934) report that a convex combination beats reciprocal rank fusion in and out of domain, that RRF is sensitive to its parameters, and that the convex combination needs only a handful of labelled queries (parent check of the ar5iv full text in round 2; venue UNVERIFIED). arXiv 2607.02387 has no RRF comparison in its own experiments. No 2025 to 2026 source was found that compares a development-split convex combination with RRF on held-out data.

*Negation and numbers.* NevIR (arXiv 2305.07614) was checked by the parent in round 2 on its HTML. The test split has 1,383 pairs. Pairwise accuracy has a random baseline of 25%; no bi-encoder exceeds 12% (most score 5 to 10%); TF-IDF scores 2.0%, ColBERTv1 19.7%, ColBERTv2 13.0%, MonoT5 base 34.9%, and the largest MonoT5 50.6%. Reproducing NevIR (arXiv 2502.13506, February 2025) extends the tests to LLM retrievers. Its findings come from the snippet and are UNVERIFIED on the primary page. ExcluIR (arXiv 2404.17288) tests query-side exclusion, such as "no pets", with 3,452 annotated evaluation queries and 70,293 training queries. It is a 2024 preprint with a 2025 venue (snippet), so it sits outside the window. Deng et al. (arXiv 2509.05691, 6 September 2025), checked by the parent in round 2 on its HTML, ask whether a question is closer to one of two candidate answers (chance 50%). Table 2 "Orig" accuracy is 50.6 to 53.7 for 13 models, averaging 51.9; Qwen3-Embedding-8B scores 53.7. The title matches an EACL 2026 Findings paper on the anthology page; the venue line was not read. NumConQ (Big Data Mining and Analytics, DOI 10.26599/BDMA.2025.9020047) reports that the best dense retrievers reach 16.3% accuracy on numerical constraints across more than 6,500 queries. This is from the journal abstract as read in round 4b, not re-checked by the parent; the publication year is not confirmed, and the data are not property listings.

Sources:
- Siddiqui, E., Terikuti, V., Lu, X., arXiv 2601.16492, "LLM-based Semantic Search for Conversational Queries in E-commerce". https://arxiv.org/abs/2601.16492 ; https://arxiv.org/html/2601.16492 . Read: abstract page (raw) and tag-stripped HTML, Sections 4 to 5 and Table 4; Table 4 checked by the parent. 10 Dec 2026.
- Požarnik Vavken, M., Ogrinc, M., Eftimov, T., Koroušić Seljak, B., "Evaluation of LLMs in retrieving food and nutritional context for RAG systems", arXiv 2603.09704. https://arxiv.org/abs/2603.09704 . Read: abstract page and HTML scan for baseline terms, as described above. 10 Dec 2026.
- Wang, L., Wu, J., Wang, Z., Li, B., "LEAPS: An LLM-Empowered Adaptive Plugin in Taobao AI Search", arXiv 2601.05513. https://arxiv.org/html/2601.05513 . Read: abstract page and HTML baseline list, as described above. 10 Dec 2026.
- Yu, M., Sun, Y., Yi, C., Wen, Y., Yang, H., "Bringing Agentic Search to Earth Observation Data Discovery", arXiv 2607.02387. https://arxiv.org/abs/2607.02387 . Read: abstract page and HTML method lines, as described above. 10 Dec 2026.
- Xu, Z., Zhuang, S., Zhang, C., Ma, X., Tian, Y., Mehta, M., et al., "LACONIC: Dense-Level Effectiveness for Scalable Sparse Retrieval via a Two-Phase Training Curriculum", arXiv 2601.01684. https://arxiv.org/abs/2601.01684 . Read: abstract page (raw), as described above. 10 Dec 2026.
- pgvector Dockerfile, CHANGELOG and README (v0.8.7 and master), https://github.com/pgvector/pgvector . Read: raw. 10 Dec 2026. CHANGELOG 1.0.0 checked by the parent.
- Docker Hub tag metadata, pgvector/pgvector:0.8.7-pg18. Read: metadata only; no image pulled. 10 Dec 2026.
- pg_textsearch (https://github.com/timescale/pg_textsearch), pgx-bm25 (https://github.com/pgexperts/pgx-bm25), pg_search (https://github.com/paradedb/paradedb) and VectorChord-BM25 (https://github.com/supervc-stack/VectorChord-bm25). Read: READMEs and LICENSE files (raw) and release metadata; defaults for the first two checked by the parent.
- NevIR, arXiv 2305.07614 (HTML checked by the parent in round 2). Reproducing NevIR, arXiv 2502.13506 (snippet). ExcluIR, arXiv 2404.17288 (abstract page). Deng et al., arXiv 2509.05691 (HTML checked by the parent in round 2). NumConQ (journal page, raw abstract text). 10 Dec 2026.

Bearing on the plan: Holds: the rule parser, which needs no model and repeats exactly; the Python BM25; and the pinned image, pinned by digest in section 8. The dense-model evidence on numbers and exclusion supports exact predicates, and the stress slice keeps its numeric and "no X" cases. Backlog (D24): a Postgres-native BM25 row (pg_textsearch or pgx-bm25; needs an image or extension install and owner approval), an analytic-weight convex combination (2607.02387) as a third fusion arm, and a check of the pgvector 1.0 HNSW default before any HNSW work. Owner option: per-field parse accuracy in the 2601.16492 design. The owner writes the expected filters, and they must not become the expected listing IDs (D20). Strongest contrary: search coverage. A later benchmark may exist that these searches missed.

### Q21. Evaluation methods as of December 2026: tests, LLM labels, abstention and citation

Pre-registered conditions (copied verbatim from the parent):
1. "Changes the comparison and interval design if a 2025-2026 primary IR-evaluation source recommends a different test or interval for small topic sets (tens of queries), or shows that single-assessor owner labels, or LLM judges, invalidate system comparisons at this scale."
2. "Changes the no-match reporting if a 2025-2026 abstention or unanswerable-question benchmark defines a metric the plan should report beside no-match precision and recall."
3. "Changes the supported-answer check if a 2025-2026 citation or attribution evaluation standard shows that a deterministic field checker misses a failure class the plan's answers can have."
4. "Holds otherwise. Report met / not met / not determinable for each, with evidence."

*Result.* Condition 1, limb A (a different test or interval): not triggered. Limb B for LLM labels: met for LLM-labelled comparisons, not triggered for the design, which has no LLM labels. Limb B for single-assessor labels: not determinable; Parry et al. (2025) was weighed in round 3. Condition 2: met; AbstentionBench and DeclineCraft define rates the plan does not report. Condition 3: met on the wording; the checker cannot see wrong or omitted citations. Condition 4 does not apply.

*Testing and intervals.* Urbano (2026), "Stop Using the Wilcoxon Test" (arXiv 2604.25349, 28 April 2026). The abstract says "the continued use of Wilcoxon in IR evaluation is unjustified"; the parent checked this and the SIGIR 2026 header. Section 4.3, "On Moving from Testing to Modeling", advocates explicit models such as bootstrap ANOVA and GLMMs, which is contrary evidence to the design (checked by the parent). The 0.49 Wilcoxon rejection rate in the summarising fetch was not found in the text and is not used. Otero et al. (ECIR 2025; source as Q1): in the round 1 full text, Wilcoxon with Benjamini-Hochberg is near nominal at 50 topics, and Holm and Bonferroni variants fall well below nominal at smaller topic sets. No 2025 to 2026 source gave an interval design for 16 to 60 proportions or a topic-set rule for RAG-era evaluation.

*LLM labels.* Otero, Parapar and Barreiro (SIGIR 2025; arXiv 2411.13212, first posted 20 November 2024). The SynDL collection uses TREC DL 2019 to 2023 topics with GPT-4 labels; the test is a two-sided Wilcoxon signed-rank at alpha 0.05 (summarising fetch; not re-checked). The false-positive share, meaning pairs that human labels call not significant and LLM labels call significant, is 54 to 94% with all topics and 36 to 72% at equal topic counts. False negatives are 2 to 32% (Tables 3 and 4, checked by the parent). Matching topic counts lowers the false-positive share without removing it. The systems number 35 to 100 per year, against four configurations here.

McKechnie, McDonald and Macdonald (SIGIR 2025; arXiv 2507.07924, 10 July 2025). A zero-shot Llama 3 labeller on TREC DL 2019 (32 runs) and DL 2020 (59 runs) produced no spurious significant pairs on DL 2019 and missed about half of the ground-truth significant pairs. The "about half" is the report's derivation from Table 1, which gives precision and recall-style metrics, not this rate. One LLM and one prompt were tested. Balog, Metzler and Qin (SIGIR 2025; arXiv 2503.19092v2) find LLM judges more lenient than human assessors, with Cohen's kappa of 0.19 to 0.46 for the v1.5 judges. Yu et al. (SIGIR '26; arXiv 2602.17170v3) find four small open judges (3 to 8 billion parameters) overrate 18.6 to 44.8% of passages in the binary setting. Transfer to frontier judges is unknown.

Clarke and Dietz (arXiv 2412.17156 v2, 6 June 2025; source as Q3). When UMBRELA re-ranks systems and is then used to score them, scores inflate: one system scores 0.81 by LLM and 0.63 manually, and twelve systems above 0.95 by LLM score 0.68 to 0.72 manually. The authors call this invalid circular evaluation. Circularity needs the judge inside the system, which the plan's configurations do not have. The later version was not read. UMBRELA (arXiv 2411.08275) reports run-level Kendall tau of 0.87 to 0.89 against manual labels on 27 to 30 topics. TREC 2025 RAG (Upadhyay et al., arXiv 2603.09891, March 2026) reports participant LLM judges at 0.30 to 0.34 agreement, with kappa up to 0.21. Both are summarising fetches, not checked by the parent. Dietz et al. (arXiv 2504.19076, a perspective) name circularity and a rubber-stamp effect, and suggest seeding flawed labels and recording which labels came from a model.

*Abstention.* AbstentionBench (Kirichenko et al., arXiv 2506.09038, June 2025) defines abstention recall (its primary metric), abstention precision, F1 and accuracy on non-abstained responses. Its judge matched a manual sample 88% of the time (Section 3.4; summarising fetch). DeclineCraft (Thakur, Saparov and Ribeiro, arXiv 2610.28340, 20 October 2026) defines a Correct Abstention Rate on unanswerable questions and an Answerable Attempt Rate on answerable ones, with answer accuracy scoring abstentions as zero, across 27 LLMs (checked by the parent). The part read defines no precision. Zhang and Wang (arXiv 2610.16318, 26 October 2026) frame abstention as selective prediction with coverage, risk and AURC. Their experiments are closed-book and use no unanswerable-question benchmark.

*Citation.* Buchmann and Gurevych (arXiv 2510.20303 v2, 4 March 2026; title "Citation Failure: Definition, Analysis and Efficient Mitigation", corrected from the report). The two main failure modes are generating too few citations and generating wrong citations (checked by the parent). Wrong citations are scored by precision at k against gold evidence, and under-generation by the count gap; no LLM judge is used. The TACL 2026 venue is UNVERIFIED. CiteEval (Xu et al., arXiv 2506.01829v1, 2 June 2025; venue not confirmed) names overestimated recall, where an entailed statement earns full credit even when a better uncited source exists, and criticises NLI metrics that judge only cited passages. Its statement-level human correlation is 0.731, with sample size not reported (summarising fetch).

*Application (inference).* The checker's three rules pass a cited listing that exists and whose stored values match, even when the owner did not expect it. That is the wrong-citation class. An answer that leaves out expected listings is the under-generation class, and the checker does not test it. The plan has no metric for the cited set, because recall@k is computed on the retrieved top-k set (plan section 4). The gap sits beside the checker, so the fix is new counts (D26), not a change to the checker.

Read depth: every round 4c read was a summarising fetch, except where the parent checked. The parent checked, by curl, arXiv abstract pages and tag-stripped HTML: the titles and dates of 2604.25349, 2411.13212, 2507.07924, 2506.09038, 2610.28340 and 2610.16318; Urbano's SIGIR 2026 header and quoted sentence; Otero's Tables 3 and 4; DeclineCraft's three rates across 27 LLMs; Buchmann and Gurevych's two failure modes and title; and the repository fact that the plan, before run C's changes, never said which listings the answer template cites (sections 1 and 4).

Sources:
- Urbano, J. (2026), "Stop Using the Wilcoxon Test: Myth, Misconception and Misuse in IR Research", arXiv 2604.25349. https://arxiv.org/html/2604.25349 ; https://arxiv.org/abs/2604.25349 . Read: summarising fetch of the body through Appendix A; abstract, header and Section 4.3 checked by the parent. Venue UNVERIFIED beyond the header. 10 Dec 2026.
- Otero, Parapar and Barreiro (2025), ECIR 2025 (arXiv 2501.03930): source as Q1. Round 1 full text.
- Otero, Parapar and Barreiro (2025), "Limitations of Automatic Relevance Assessments with Large Language Models for Fair and Reliable Retrieval Evaluation", SIGIR 2025; arXiv 2411.13212 v3. https://arxiv.org/html/2411.13212v3 . Read: summarising fetch; Tables 3 and 4 checked by the parent. 10 Dec 2026.
- McKechnie, McDonald and Macdonald (2025), "Measuring Hypothesis Testing Errors in the Evaluation of Retrieval Systems", SIGIR 2025; arXiv 2507.07924 v1. https://arxiv.org/html/2507.07924v1 . Read: summarising fetch; date checked by the parent. 10 Dec 2026.
- Balog, Metzler and Qin (2025), "Rankers, Judges, and Assistants", SIGIR 2025; arXiv 2503.19092v2. https://arxiv.org/html/2503.19092v2 . Read: summarising fetch. 10 Dec 2026.
- Yu, C. et al. (2026), "When LLM Judges Inflate Scores: Exploring Overrating in Relevance Assessment", SIGIR '26; arXiv 2602.17170v3. https://arxiv.org/html/2602.17170v3 . Read: summarising fetch. 10 Dec 2026.
- Clarke and Dietz, arXiv 2412.17156 v2: source as Q3. Read: summarising fetch. 10 Dec 2026.
- Upadhyay, S. et al. (2026), "Overview of the TREC 2025 Retrieval Augmented Generation (RAG) Track", arXiv 2603.09891v1. https://arxiv.org/html/2603.09891v1 . Read: summarising fetch of 100,000 of 100,401 characters. 10 Dec 2026.
- Upadhyay, S. et al. (2024), "A Large-Scale Study of Relevance Assessments with Large Language Models: An Initial Look", arXiv 2411.08275v1. https://arxiv.org/html/2411.08275v1 . Read: summarising fetch. Venue UNVERIFIED. 10 Dec 2026.
- Dietz, L. et al. (2025), "LLM-Evaluation Tropes", arXiv 2504.19076. https://arxiv.org/html/2504.19076v1 . Read: summarising fetch. Venue not confirmed. 10 Dec 2026.
- Kirichenko et al. (2025), "AbstentionBench: Reasoning LLMs Fail on Unanswerable Questions", arXiv 2506.09038. https://arxiv.org/html/2506.09038 . Read: summarising fetch of 100,000 of 157,421 characters; date checked by the parent; Appendix D not read. 10 Dec 2026.
- Thakur, Saparov and Ribeiro (2026), "DeclineCraft: A RAG Abstention Benchmark", arXiv 2610.28340v1. https://arxiv.org/html/2610.28340 . Read: summarising fetch of 100,000 of 217,701 characters; rates checked by the parent. 10 Dec 2026.
- Zhang, J., Wang, Y. et al. (2026), "Strong yet Controllable LLM Abstention without Learning to Abstain", arXiv 2610.16318 v2. https://arxiv.org/html/2610.16318 . Read: summarising fetch. 10 Dec 2026.
- Buchmann and Gurevych (2026), "Citation Failure: Definition, Analysis and Efficient Mitigation", arXiv 2510.20303 v2. https://arxiv.org/html/2510.20303v2 . Read: summarising fetch of 100,000 of 170,753 characters; the two failure modes checked by the parent. 10 Dec 2026.
- Xu, Y., Qi, P., Chen, J., Liu, K., Han, R., Liu, L., et al., CiteEval, arXiv 2506.01829v1. https://arxiv.org/html/2506.01829v1 . Read: summarising fetch of 100,000 of 100,484 characters. Venue not confirmed. 10 Dec 2026.

Bearing on the plan: Holds: the paired t-test with Holm (D15), the Clopper-Pearson proportions (D16), and the owner's labels as the reference set. Model-drafted labels are not used in the reference; if any are used, the owner checks each one and the route is recorded (D25). Changes (D26): the cited-set rule, which the owner chooses before the frozen run, with the answerable attempt rate, the answered-set hit rate, and the counts of wrong citations and omitted listings. The checker is unchanged and stays the only supported-answer measure. Contrary evidence to weigh: Urbano's Section 4.3 (explicit models), and Otero et al.'s finding that Holm and Bonferroni procedures fall well below nominal at small topic counts, which is the power cost that D17 and D18 already state.

### Q22. Qwen4 release (December 2026) and applicability to embeddings, reranking, parsing, or generation

Pre-registered condition: replaces `Qwen/Qwen3-Embedding-0.6B` if Qwen4 released an Apache-2.0 or MIT embedding model within the laptop weight/TEI serving bounds, or adds a local Qwen4 LLM parser/answerer if it fits inside 8 GB VRAM / 23.4 GB RAM cleanly without paid API calls. Moves to the full-version backlog if Qwen4 has no embedding/reranker model and exceeds local minimum-version hardware or API rules.

*What Qwen4 released (primary APIs checked 11 Dec 2026).* The official `Qwen/qwen4` Hugging Face collection holds exactly two checkpoints (`createdAt` 3 December 2026, `lastModified` 8 December 2026, Apache-2.0): `Qwen/Qwen4-35B-A3B` and `Qwen/Qwen4-35B-A3B-FP8`. Both carry `pipeline_tag: image-text-to-text` and `architectures: ["Qwen4MoeForConditionalGeneration"]` (`model_type: qwen4_moe`), with a hybrid Gated DeltaNet + Qwen Sparse Attention (QSA) backbone and a 1,048,576-token context window. No `Qwen4-Embedding`, `Qwen4-Reranker`, or sub-35B dense Qwen4 checkpoint exists on Hugging Face (`author=Qwen&search=Embedding` lists only `Qwen3-Embedding-{0.6B, 4B, 8B}` from June 2025 and `Qwen3-VL-Embedding-{2B, 8B}` from January 2026; `author=Qwen&search=Reranker` lists only `Qwen3-Reranker-{0.6B, 4B, 8B}` and `Qwen3-VL-Reranker-{2B, 8B}`). Alibaba's cloud flagship `Qwen4-Max` is API-only.

*Size, memory and serving incompatibility.* Although `Qwen4-35B-A3B` activates only ~3.8B parameters per token, it includes ~35B MoE parameters plus a 20.5B Per-Layer N-gram Embedding (PLE) table and a 2B MTP layer: `56,823,261,843` total parameters in `config.json`/HF metadata, requiring `113,651,836,704` bytes (`113.65 GB`) across 33 BF16 safetensors files. Even Unsloth's quantized GGUFs (`unsloth/Qwen4-35B-A3B-GGUF`) total `35.18 GB` at `UD-Q4_K_M` (`23.66 GB + 11.52 GB`) and `21.27 GB` even at extreme 1-bit `UD-IQ1_S` (`9.75 GB + 11.52 GB`), leaving almost no headroom on a laptop with `8 GB` GPU VRAM and `23.4 GB` system RAM (`30.3 GB` virtual memory measured free) once OS, Docker, PostgreSQL, and KV cache run. Furthermore, `text-embeddings-inference` (`v1.10.1`, still the latest GitHub release on 11 December 2026) supports `Qwen3` (`0.6B`, `4B`, `8B`) and `MongoDB/voyage-4-nano` (`346M`, `qwen3` arch, `custom_code`), not `qwen4_moe` causal VLMs.

Sources:
- Hugging Face API, official Qwen recent models, Qwen embedding search, Qwen reranker search, and `collections/Qwen/qwen4`, read directly via curl on 11 Dec 2026. https://huggingface.co/api/models?author=Qwen&sort=createdAt&direction=-1&limit=40 , https://huggingface.co/api/collections/Qwen/qwen4 .
- `Qwen/Qwen4-35B-A3B` raw `README.md`, raw `config.json`, model API metadata and `tree/main`, read directly via curl on 11 Dec 2026 (`56,823,261,843` params, `113,651,836,704` bytes). https://huggingface.co/Qwen/Qwen4-35B-A3B .
- `unsloth/Qwen4-35B-A3B-GGUF` `tree/main` file sizes and Hugging Face blog "Welcome Qwen 4: Cutting-edge intelligence on-device" (4 Dec 2026), read directly via curl on 11 Dec 2026. https://huggingface.co/blog/qwen4 , https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF .
- Hugging Face `text-embeddings-inference` GitHub releases API and `v1.10.1` raw `README.md`, read directly via curl on 11 Dec 2026. https://github.com/huggingface/text-embeddings-inference/releases/tag/v1.10.1 .

Bearing on the plan: feeds D28. `Qwen/Qwen3-Embedding-0.6B` holds as the minimum version's embedding model. `Qwen4-35B-A3B` cannot be used for embeddings or local minimum-version inference on this laptop, and instead enters the full-version backlog as a hosted LLM candidate (`qwen4-35b-a3b` / `qwen4-max` via Qwen Cloud) for the LLM filter-parser and answer-generation comparisons.

### Q23. Qwen4-derived models and inference-time MoE changes

Pre-registered condition: see section 1. Leads: X posts by jovan_kis (11 December 2026) and lxd87257936
(12 December 2026), read through api.fxtwitter.com on 13 December 2026, including the second post's two images.

*Swift-Qwen4-35B-A3B.* A fine-tune of `Qwen/Qwen4-35B-A3B` by the Hugging Face organisation `ukisai`, Apache-2.0 on its
card. Its two-file `Q4_K_M` GGUF totals 35,184,586,912 bytes, within 128 bytes of the base's `UD-Q4_K_M`
(35,184,587,040 bytes, D28's 35.18 GB), and its `IQ2_XXS` is 23.40 GB, as is the base's (checked by Claude from the
Hugging Face API; the base repository's separate 240 MB MTP draft file is not part of either quant). It is generative, with no embedding or reranking use, so D28's size and serving limits apply
unchanged. Per the subagent's read of the card (UNVERIFIED by Claude), the card reports token reductions, not the
post's "2.5x faster", and its architecture equals the base's (`qwen4_moe`, 256 experts, 8 active). Claude
recounted the base model's published Terminal-Bench 2.1 per-trial file: 354 of 445 trials passed (79.55%), and 312
of them used at most 200,000 output tokens, which matches the card's base score of 70.11%. The other 42 passes used
more tokens than that. The Swift model's own per-trial file is not published (subagent; UNVERIFIED), so Claude could
not check that both scores follow the same rule.

*Raising the number of active experts.* The post's images cite SGLang issue 57122 and arXiv 2612.13386. The issue
(by namastex888, 10 December 2026) was open with no comments on 13 December, and its pull request 57197 (993 added
lines, 8 files) was open and not merged. The paper, Ebing and Glavaš, "Watch Your Norms: On Test-Time Expert
Reduction in Multilingual MoEs" (arXiv comment: accepted to EMNLP 2026), studies reducing the experts used at test
time in Qwen3-30B-A3B, Qwen3.5-35B-A3B and Gemma4-26B-A4B. Its Eq. 4 rescales the retained gate weights per token,
and the paper reports that this per-token form "does not yield a performance advantage" over one global scalar. No
experiment that raises the number of experts was found in it (subagent's read; Claude's search of the HTML found
none). The issue's figures are single runs of a 210-item battery on one 96 GB GPU, except two stock runs (144 and
139 of 210), with no paired test (subagent; matches the post's images). `Qwen/Qwen3-Embedding-0.6B` is dense
(`model_type` `qwen3`, `Qwen3ForCausalLM`, no expert fields in `config.json`, checked by Claude), so the technique
cannot apply to it.

Sources:
- `ukisai/Swift-Qwen4-35B-A3B` and `ukisai/Swift-Qwen4-35B-A3B-GGUF`, Hugging Face API (`?blobs=true`), raw
  `README.md` and `config.json`, discussions API. https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B . Read 13 Dec
  2026 with curl: GGUF sizes by Claude; card, config and discussions by the subagent.
- UkisAI, `Swift-Qwen4-35B-A3B-evals`, `07-terminal-bench-2.1/base/trials_summary.jsonl` (445 rows).
  https://github.com/UkisAI/Swift-Qwen4-35B-A3B-evals . Read 13 Dec 2026: raw file, recounted by Claude.
- Ebing, B., Glavaš, G. (2026), "Watch Your Norms: On Test-Time Expert Reduction in Multilingual MoEs", arXiv
  2612.13386, submitted 8 Dec 2026. https://arxiv.org/abs/2612.13386 . Read 13 Dec 2026: abstract page and HTML
  text with curl; Eq. 4 and the tables by the subagent; the quoted sentence and the comment field by Claude. The
  EMNLP listing in the ACL Anthology was not checked.
- SGLang issue 57122 and pull request 57197, GitHub API. https://github.com/sgl-project/sglang/issues/57122 . Read
  13 Dec 2026 with curl: status, author and counts by Claude; the issue's table by the subagent.
- `Qwen/Qwen3-Embedding-0.6B` raw `config.json`. Read 13 Dec 2026 with curl by Claude.

Bearing on the plan: feeds D29. D28 stands: nothing here gives an embedding or reranking model or fits this laptop.

### Q24. Training on quantised weights, and fine-tuning the embedding model

Pre-registered condition: see section 1. Lead: X post by UnslothAI (11 December 2026), read through api.fxtwitter.com
on 13 December 2026, including its image.

*GGUF training.* Unsloth trains LoRA adapters on a frozen GGUF base that stays quantised (the post's image and the
guide, per the subagent). The image says the Qwen4-35B-A3B example fits an 8 GB GPU only with at least 32 GB of RAM;
this laptop has 23.4 GB. Per the subagent (UNVERIFIED), the guide's 5 to 6 GB VRAM figure is an estimate, and no
measured 8 GB run was found. It trains generative models, which the minimum version does not use.

*Embedding fine-tuning.* Unsloth's embedding page says it uses SentenceTransformers to support models such as
Qwen3-Embedding, and that it trains rerankers too. Its Qwen3-Embedding-0.6B notebook trains on anchor and positive
pairs from the `electroglyph/technical` dataset with `MultipleNegativesRankingLoss` (2 epochs, batch 256) and has no
evaluation split (checked by Claude). Whether that recipe, at batch 256, fits this laptop's GPU is not shown, and the GPU's vendor is not
recorded. The run B reason remains in any case: this project has no training pairs except the owner's scored questions or text generated from the same
listings and aliases, and Archish et al. found that fine-tuning on LIMIT-like data more than halves MS MARCO
recall@10 (Q12).

Sources:
- Unsloth, "GGUF training" guide. https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/gguf-training . Read 13
  Dec 2026 by the subagent with curl, by term search (partial). The post's image was read by Claude.
- Unsloth, "Embedding fine-tuning". https://unsloth.ai/docs/new/embedding-finetuning . Read 13 Dec 2026 with curl, by
  term search (partial), by Claude.
- Unsloth notebooks, `nb/Qwen3_Embedding_(0_6B).ipynb`, last committed 7 Oct 2026 (subagent).
  https://github.com/unslothai/notebooks . Read 13 Dec 2026: raw notebook code cells, by Claude.

Bearing on the plan: feeds D29. Fine-tuning stays out of scope, chiefly for want of clean training pairs.

### Q25. Vendor evaluation guidance against the question set and the evaluation rules

Pre-registered condition: see section 1. The source was an X post (akhileshutup, 12 December 2026) linking three
OpenAI pages, read in full below.

*What the guides say.* OpenAI's "Evaluation best practices" lists edge cases under "contextual complexity": typos
and misspellings, several questions or intents in one request, and short requests with minimal context. Under
"input variability" it lists non-English or multilingual inputs. Its anti-patterns include "biased design", meaning
evaluation sets that do not reproduce production traffic. It recommends human expert labellers, calibrating any
automated grader against human labels, and continuous evaluation: rerun on every change and grow the set over time.
It also suggests using `gpt-6.3-astra` to generate evaluation examples and as an LLM judge. The guide is vendor
guidance, not evidence of an effect.

*What the question guidance already covers.* Section 3 and D12 ask the owner for numeric, negated and transliterated
phrasings, such as "Jumeira" or "2-bed". Comparison questions already carry two targets. Nothing asks for typos or
terse queries, and no question is in Arabic script. The listings, the parser's vocabulary and the BM25 index are
English.

*Evidence that typos matter to retrievers.* Zhuang and Zuccon (2021) report that typos in queries cause "a
significant drop" in the effectiveness of a BERT-based dense retriever and re-ranker on MS MARCO passage ranking,
and propose typos-aware training. The models are 2021 BERT-based ones, so the size of any effect on
Qwen3-Embedding-0.6B is unknown. In this repository, BM25 matches whole regex tokens without stemming or fuzzy
matching, so a misspelled term adds nothing to a listing's score. The rule parser has no fuzzy matching either: an
unrecognised phrase after a trigger word is logged as unmapped and not used (`src/retrieval/parser.py`). Worked
reasoning from the code, not a source: a typo can therefore hurt all three configurations, by different amounts,
which is what would make a typo subgroup informative.

*Conflicts with this project's rules.* Generating questions with a model conflicts with AGENTS.md (the owner writes
or checks every question) and with C5 and D25. An LLM judge is not used (Q3). "Grow the set over time" conflicts
with a frozen set only if the frozen file is edited: the `eval-results` skill allows a new set, committed with its
own hash and a reason, beside the frozen one.

Sources:
- OpenAI, "Evaluation best practices", https://developers.openai.com/api/docs/guides/evaluation-best-practices .
  Read 13 Dec 2026: full text of the page's markdown version (`.md`), fetched with curl.
- Zhuang, S., Zuccon, G. (2021), "Dealing with Typos for BERT-based Passage Retrieval and Ranking", arXiv
  2108.12139, submitted 27 Aug 2021. https://arxiv.org/abs/2108.12139 . Read 13 Dec 2026: abstract and page
  metadata, fetched with curl. The venue and the tables were not read.
- Lead only: X post by akhileshutup, 12 Dec 2026, read through api.fxtwitter.com on 13 Dec 2026.

Bearing on the plan: feeds D30 and D31. An owner proposal for typo and terse phrasings in the question set, and a
generated typo slice in the backlog. The owner-written questions, the frozen set and the absence of an LLM judge are
unchanged (C5, D25, Q3).

### Q26. Trace-based evaluation of agent tools

Pre-registered condition: see section 1.

*What the guides say.* "Evaluate agent workflows" says to record model calls, tool calls and handoffs as traces,
and to check whether the agent called the right tool, passed the right arguments, and requested approval before
taking an action. It says to choose representative inputs, include cases where failures were observed, check the
final response and the important intermediate actions, and rerun the same cases before and after a change.
"Evaluation best practices" names the same checks as tool selection and data precision (the arguments passed),
plus handoff accuracy for several agents. It lists several tool calls leading to wrong arguments as an edge case.
The blog post "Testing Agent Skills Systematically with Evals" treats an evaluation as a prompt, a captured run
(trace and files), a small set of checks and a score. It recommends 10 to 20 prompts, including negative controls
that must not trigger the behaviour, and deterministic checks on the trace events before any rubric grading. It
also suggests checking for leftover files and recording token use.

*What the backlog already says.* Plan section 7 lists MCP tools (search, check availability, draft a reply, request
a viewing), a pending approval for every write, the target "zero unapproved writes" (a target I set), and "30 agent
tasks with expected tool calls". It does not say that the arguments are checked, that the trace is kept with the
run, or that some tasks must end with no write.

*Fit with this project.* Checking arguments is the same measurement as the backlog's LLM-parser comparison, which
counts wrong, dropped and invented filters. A natural negative control here is the stale-listing case: a request
to view a sold or let listing must not create a viewing request.

Sources:
- OpenAI, "Evaluate agent workflows", https://developers.openai.com/api/docs/guides/agent-evals . Read 13 Dec 2026:
  full text of the page's markdown version (`.md`), fetched with curl.
- OpenAI, "Evaluation best practices" (as in Q25), sections on single-agent and multi-agent architectures.
- OpenAI, "Testing Agent Skills Systematically with Evals", https://developers.openai.com/blog/eval-skills .
  Read 13 Dec 2026: full text of the page's markdown version (`.md`), fetched with curl.

Bearing on the plan: feeds D32. The backlog's agent tasks gain argument checks, kept traces and negative controls.
The method could also test this repository's own skills, but those live outside the project, so that is a
recommendation to the owner, not a plan change.

### Q27. Which recall@k is primary: capped or uncapped

Uncapped recall divides the relevant listings in the top k by all relevant listings, R. Capped recall divides by the smaller of R and k, so a perfect top k scores 1.0 whatever R is. Worked calculation (not a source): with R = 8 and k = 5, a perfect top 5 scores 0.625 uncapped and 1.0 capped.

The standard tools report uncapped recall. Checked by the parent on 13 December 2026: ranx `ranx/metrics/recall.py` at 7363db0c returns hits over the full relevant count, and its docstring defines Recall@k = r_k / R (raw source). ir_measures `measures/r.py` at cbd73f5d defines R@k as "the fraction of relevant documents for a query that have been retrieved by rank k" (raw source). The Elasticsearch 8.17 Ranking Evaluation API defines recall as "the fraction of relevant documents in those first k results relative to all possible relevant results" (full text). MTEB `retrieval_metrics.py` at 46446fd2 passes `recall.<k>` to `pytrec_eval` in `calculate_retrieval_scores`, and its `recall_cap` divides by `min(len(query_relevant_docs), k)` (raw source).

Other figures: subagent read, not re-checked by the parent. `recall_cap` has no caller in the seven MTEB files read; a repo-wide search was blocked (HTTP 401). In a sample of 51 of 510 retrieval task files (every tenth, 10%), `main_score` is `ndcg_at_10` in 42, and no sampled file uses `recall_cap`, `R_cap` or `cv_recall`. The TREC 2025 Product Search overview (arXiv 2608.17138v1) defines Essential Product Recall@K over all essential products, at cutoffs 10 and 100 only. The TREC RAG 2025 overview (arXiv 2603.09891v1) reports k = 100 only, and its formula was not extracted. No source read argues that capped recall misleads at small k. BEIR Appendix G argues the opposite: uncapped recall can be counterintuitive when R exceeds k.

Condition: not met on the CHANGE clause. Part (a) is met, because the standard tools report uncapped recall; part (b) is not met. The HOLDS clause is not met as stated: the TREC 2025 Product track uses an uncapped denominator, and TREC 2024 Product is unread. The rules do not cover "(a) met, (b) not met", so the parent must decide how to treat it.

Strongest objection, capped primary: at k = 5 a system returning 5 relevant of 40 scores 1.0, the same as one that finds all 5 of 5, and a reviewer will call it non-standard. Strongest objection, uncapped primary: a good answer scores 0.625 when 8 listings match, so the metric depends on depth. Which objection bites depends on whether the owner's relevant set is every matching listing or a sample.

Gaps: MTEB repo-wide caller search (HTTP 401); TREC 2024 Product recall definition; TREC RAG 2025 recall formula; Mult-VAE Recall@R denominator (Liang et al., arXiv 1802.05814, abstract only).

Sources:
- embeddings-benchmark/mteb, `mteb/_evaluators/retrieval_metrics.py` at 46446fd2c0059e4e60f9e86b8b065f3445416677 (lines 67 to 90, 606 to 656), with `mteb/abstasks/abstask.py` (lines 713 and 714) and `mteb/leaderboard/app.py` (lines 141 and 161). Raw source; the `calculate_retrieval_scores` and `recall_cap` lines checked by the parent; the rest by subagent grep excerpt. Read 13 Dec 2026.
- ranx, `ranx/metrics/recall.py` at 7363db0c35e92e90d6fa6fe73907b760678f765e. https://github.com/AmenRa/ranx/blob/7363db0c35e92e90d6fa6fe73907b760678f765e/ranx/metrics/recall.py . Raw source, checked by the parent, 13 Dec 2026.
- ir_measures, `measures/r.py`, `measures/__init__.py` and `measures/set_measures.py` at cbd73f5dd8013f30deb41581e2c66596cd0db84f. https://github.com/terrierteam/ir_measures . Raw source; `r.py` checked by the parent, 13 Dec 2026.
- Elasticsearch 8.17 Ranking Evaluation API, Recall at K. https://www.elastic.co/guide/en/elasticsearch/reference/8.17/search-rank-eval.html . Full text, checked by the parent, 13 Dec 2026.
- TREC 2025 Product Search and Recommendation overview, arXiv 2608.17138v1. https://arxiv.org/html/2608.17138v1 . Grep excerpts, 13 Dec 2026.
- TREC RAG 2025 overview, arXiv 2603.09891v1. https://arxiv.org/html/2603.09891v1 . Grep excerpts, 13 Dec 2026.
- Liang et al., arXiv 1802.05814 (Mult-VAE). https://arxiv.org/abs/1802.05814 . Abstract page only, 13 Dec 2026.

Bearing on the plan: Feeds D34 (run F decisions).

### Q28. Deciding "no match" without a fitted threshold

No source read gives a verified label-free abstention threshold for a dense or BM25 retriever. The closest sources calibrate on labelled data or assume exchangeability.

arXiv 2402.12997, on reranker abstention (grep excerpts), says "we have access to a labeled reference dataset S". Its calibration check reports mAP on that set at a target abstention rate of 50%, and its Section 5.3 calls choosing the threshold "a major challenge". C-RAG, arXiv 2402.03181v4 (grep excerpts), gives a high-confidence risk guarantee "assuming data exchangeability"; a search snippet says the guarantee can break under shift (UNVERIFIED). Section 5.5 of 2402.12997 was not read.

MTEB's confidence scores (`retrieval_metrics.py` line 272) use no labels, but they are scored against labelled metrics (lines 656 to 684) and set no threshold. Surprise (arXiv 2010.09797; abstract via curl) is a Generalized Pareto truncation method for dense retrieval; its body was not readable, so whether it is label-free and whether it can return an empty list are UNVERIFIED. arXiv 2404.18185 (grep excerpts) calls a Surprise-style truncation threshold "not a tunable hyperparameter" and says supervised truncation generally beats a fixed cut-off, with no counts.

Elasticsearch is the only vendor read on filtering (grep excerpts): filter clauses "are executed in filter context meaning that scoring is ignored", and the bool query returns "only documents that match all the specified queries". Algolia, OpenSearch, Typesense and Vespa were not read. Score comparability across queries is unsourced (UNVERIFIED).

Failure modes are reasoning, not sourced: a retrieval or parser miss becomes a false no-match; an unparsed requirement that is dropped gives a false match; a question with no parsed predicate can never produce no-match; a parser shared across arms confounds the retriever comparison.

Condition: ADOPT clauses met for (a), because C-RAG assumes exchangeability and arXiv 2402.12997 calibrates on a labelled, in-domain reference set; met for (b) for one vendor only (Elasticsearch), so thin. CHANGE clause not determinable: no source read gives a verified label-free threshold for a dense or BM25 retriever.

Strongest objection, predicate verification: the parser becomes the ceiling. A satisfied set has no order, so recall@5 depends on a tie-break the rule does not specify, and the owner's hand-written questions are the only labelled set, so a false no-match rate on them is measured on the data the rule was built against. Strongest objection, score threshold: calibration needs a labelled in-domain set, and the owner's questions would serve as both calibration and test. A score cannot see a price cap or furnishing, so a high-scoring listing that breaks a predicate is still returned.

Other figures: subagent read, not re-checked by the parent.

Gaps: arXiv 2402.12997 Section 5.5 and whether its reference-free rule needs labels; Algolia, OpenSearch, Typesense and Vespa; the Surprise body; constraint-verification sources (AWARE-US, arXiv 2601.02643, and ShoppingComp, arXiv 2511.22978) are snippets only, with figures UNVERIFIED.

Sources:
- arXiv 2402.12997, "Towards Trustworthy Reranking: A Simple yet Effective Abstention Mechanism". https://arxiv.org/html/2402.12997v1 . Grep excerpts, Sections 3 and 5.3 to 5.4, 13 Dec 2026.
- arXiv 2402.03181v4, C-RAG. https://arxiv.org/html/2402.03181v4 . Grep excerpts, 13 Dec 2026.
- arXiv 2404.18185v1, Ranked List Truncation for LLM-based Re-Ranking. https://arxiv.org/html/2404.18185v1 . Grep excerpts, 13 Dec 2026.
- arXiv 2010.09797, Surprise: Result List Truncation via Extreme Value Theory. https://arxiv.org/abs/2010.09797 . Abstract only, read via curl, 13 Dec 2026.
- Elasticsearch, bool query, Search API, kNN search and BM25 similarity settings (current reference pages). Grep excerpts, 13 Dec 2026; the similarity page gives no comparability statement.
- Typesense, vector search. https://typesense.org/docs/latest/api/vector-search.html . Embedded example only, 13 Dec 2026.

Bearing on the plan: Feeds D33 and D35 (run F decisions).

### Q29. The labelling protocol: re-label gap, pooling and model-drafted labels

*(a) Blind re-label gap.* Checked by the parent (Abercrombie et al., arXiv 2301.10684v2, HTML full text): 15 of 56 papers give too little information to determine the re-annotation interval; reported intervals range from a few minutes to a year. Li et al. (2010) found consistency degraded over one week, two weeks and one month. Kiritchenko and Mohammad (2017), at intervals from minutes to a few days, found inconsistency increased with the interval. The paper warns against labelling "from memory". Both 2010 and 2017 are cited via this review and not read; the subagent could not match the Kiritchenko citation to a 2017 interval study.

Other figures: subagent read, not re-checked by the parent. The review gives no interval rule. The subagent found no relevance-judging or NLP study at gaps of hours to one day. Abercrombie, Hovy and Prabhakaran (2023, LAW-XVII) was read from its metadata; the "2 to 8 weeks" in a snippet is UNVERIFIED.

Condition: met on the sources read, for SHORTEN, on the "no source gives an interval rule" limb only; the self-agreement limb has no supporting source. KEEP trigger (a source shows short-gap memory inflation) not met. The memory warning argues against a 12-hour gap as much as a day, so the defensible route is to record the actual gap per label and report self-agreement by gap.

*(b) Pooling.* Depth-k pooling is standard for TREC-style collections, per secondary sources (UNVERIFIED on the TREC primary). Zobel (1998) found pooling bias in TREC 3 to 5 that did not significantly change system rankings. Buckley et al. (2007) found that TREC 2005 pools favour relevant documents containing topic-title words. A search summary (UNVERIFIED) says manual runs contributed most unique relevant documents at TREC-8. Lipani et al. (2016), on pool bias against unpooled systems, was not read (search only). Worked calculation (not a source): exhaustive judging of 320 listings is 19,200 judgments for 60 questions and 25,600 for 80; pooling four systems at depth 10 gives at most 40 per question, or 2,400 to 3,200 across 60 to 80 questions.

Condition: not met. Limb 1 rests on secondary sources and Zobel; limb 2 (no pooled system favoured) is not shown, and the one relevant finding points the other way. Objection: at 320 listings exhaustive judging is feasible, and pooling mainly saves cost, which the sources read do not settle.

*(c) Model-drafted labels.* Buçinca, Malaya and Gajos (2021, abstract) report that AI decision-support users "often overrely on the AI, accepting its suggestions even when they are wrong", and that cognitive forcing "significantly reduced overreliance" (199 participants). It is a decision task, so the evidence is transferred. Faggioli et al. (2023) state the risk of "an overreliance of human assessors" but report no assessor experiment. Takehi et al. (2025) do not say whether assessors see the LLM label. Chen et al. (2024) show threshold priming in LLM judges only: for GPT-3.5 and GPT-4 at PL=4 and EL=4, the low-threshold batch scored higher on 8 and 9 of 10 topics (p < 0.05).

Condition: KEEP met for cross-domain evidence only (Buçinca); relevance-specific evidence not found. RELAX not met. Objection: the owner's hand labelling already removes the anchoring channel. The rule should say which is forbidden: reading an LLM-suggested candidate list, or using its label.

*Order effects and blinding.* Scholer et al. (2013, SIGIR; authors from a snippet, UNVERIFIED) report that early exposure to documents of different relevance shifts later judgments. Their primary text was unreadable (RMIT 403; webis 404). Eickhoff (2018) was not read (ACM 403). Chen et al. (2024) covers LLM judges only. Condition: not determinable for human assessors. Blinding assessors to the retrieving system: no source read.

Gaps: Scholer et al. (2013), Eickhoff (2018) and Lipani et al. (2016) unread; TREC pooling primary unreadable as text; relevance-specific anchoring, hybrid human-plus-LLM labels and blinding: none found.

Sources:
- Abercrombie, G., Dinkar, T., Cercas Curry, A., Rieser, V., Hovy, D., "Consistency is Key", arXiv 2301.10684 (v2 October 2025). https://arxiv.org/html/2301.10684v2 . HTML full text, checked by the parent on 13 Dec 2026; the subagent read Sections 2 and 3 by summarising fetch.
- Abercrombie, G., Hovy, D., Prabhakaran, V., LAW-XVII (2023), pp. 96 to 103. https://aclanthology.org/2023.law-1.10 . Metadata page only, 13 Dec 2026.
- Kutlu, M., Elsayed, T., Lease, M., arXiv 1701.07810 (2017). https://arxiv.org/abs/1701.07810 . Abstract, summarising fetch, 13 Dec 2026.
- Buçinca, Z., Malaya, M. B., Gajos, K. Z., arXiv 2102.09692 (2021). https://arxiv.org/abs/2102.09692 . Abstract, summarising fetch, 13 Dec 2026.
- Faggioli, G., et al., ICTIR 2023, arXiv 2304.09161. https://arxiv.org/html/2304.09161 . First 100,000 of 104,148 characters, summarising fetch, 13 Dec 2026.
- Takehi, R., et al., SIGIR 2025, arXiv 2411.06877v4. https://arxiv.org/html/2411.06877v4 . Summarising fetch, 13 Dec 2026.
- Chen et al., arXiv 2409.16022v2 (2024). https://arxiv.org/html/2409.16022v2 . Summarising fetch, 13 Dec 2026.
- Zobel (1998) and Buckley et al. (2007): read earlier by the project, not re-read on 13 December 2026. Lipani et al. (2016), Scholer et al. (2013) and Eickhoff (2018): search metadata only.

Bearing on the plan: Feeds D37 (run F decisions).

### Q30. Typo and terse phrasings

Dense and lexical retrieval both lose under typos. Sidiropoulos and Kanoulas (2022, arXiv 2205.02303; summarising fetch of full text) mistype each word with probability 0.2. MRR@10 on MS MARCO dev (6,980 queries) falls from 28.11 to 15.11, and AR@5 on Natural Questions test (3,610 queries) from 67.31 to 49.52.

Zhuang and Zuccon (2022, arXiv 2204.00716; summarising fetch) use one synthetic typo per query. On MS MARCO dev, MRR@10 falls for BM25 from 0.187 to 0.095 (-49%, worked), for StandardBERT-DR from 0.325 to 0.136, and for CharacterBERT-DR from 0.327 to 0.159. On the 60 real-typo queries (DL-typo), nDCG@10 falls for BM25 from 0.527 to 0.212 (-60%, worked); across five systems the drops are 44 to 61%, and the dense models fall as much as BM25. With 60 queries, small system differences need a paired test.

Penha, Câmara and Hauff (ECIR 2022, arXiv 2111.13057; summarising fetch including Table 5) generate 2,040 valid variations: 334 on TREC-DL-2019 over 43 base queries and 1,706 on ANTIQUE over 200. Average nDCG@10 drops are 20.62% and 19.21%. Variations are significant in 49 of 70 (DL-2019) and 54 of 70 (ANTIQUE) method-by-variation cells (70% and 77%, worked). Drops differ by system: on DL-2019, BM25 loses 43 to 52% and monoT5 29 to 43% (worked from Table 5). The closest analogue to terse phrasing, stopword removal, moves BM25 by -0.4% (DL-2019) and -0.7% (ANTIQUE), neither significant; it is a proxy only. One checked ordering change (on ANTIQUE, KNRM ranks above BM25 under one variation) is not tested.

Moffat, Scholer, Thomas and Bailey (CIKM 2015; raw text) study pooling, not ordering: on TREC 2003 Robust (1,680 system-pair and 2,649 user-pair RBO scores) and TREC 2004 Terabyte (1,400 and 2,222), overlap is lower between user-variation runs than system-variation runs (one-sided Mann-Whitney, p < 0.001).

A 2026 preprint (arXiv 2604.16576; summarising fetch of 100,000 of 206,427 characters; peer review not verified) gives misspelling drops on MS MARCO dev of 6 to 12% for Qwen3-Embedding, Linq and GTE, against about 42% for Contriever. Its main pool includes only Qwen3-Embedding-8B, so the 6 to 12% most likely refers to 8B; the project uses 0.6B.

Prevalence. Cucerzan and Brill (2004, raw text) say "Roughly 10-15% of the queries sent to search engines contain errors", citing no measurement; their own sample has 180 misspelled of 1,044 queries (17.2%, worked), from a 2004 web log. Hanneman et al. (ACL 2024, raw text) say "98% of the data concerns rightly spelled queries" (e-commerce store logs; record count not stated). No terse-query share with a denominator was found.

Condition: limb A met (the variation effect differs by system); whether it changes ordering is not determinable (one swap; Zuccon et al. 2016 not obtained). Limb B met by worked calculation: with an assumed SD of 0.3 for paired differences (an assumption), detecting 0.10 at 80% power needs about 71 paired queries, so about 10 typo rows cannot show it. Option 2 not met (the only e-commerce figure is 98% rightly spelled). Option 3 not met (BM25 falls 49% on MS MARCO typo queries). The rule parser is not covered by any source read.

Strongest objection, to the option the evidence favours (typo rows as a separate, pre-declared subgroup): the owner writes both the clean and the typo rows, so the typos are imagined, not realistic, and the only real-typo set has 60 queries. The defence is to pre-declare the subgroup and its size, and to state that it cannot show an effect at that size.

Other figures: subagent read, not re-checked by the parent.

Gaps: Zuccon, Palotti and Hanbury (2016) not obtained, so system-ordering evidence under query variation is missing; Bailey et al. (2016) search snippet only; Penha and Zhuang figures from summarising fetches, not raw text; arXiv 2604.16576 size inferred and second half unread; Hanneman's matched-record count and Cucerzan's log size not stated.

Sources:
- Sidiropoulos, G., Kanoulas, E., SIGIR 2022 short paper, arXiv 2205.02303. https://ar5iv.labs.arxiv.org/html/2205.02303 . Summarising fetch of full text, 13 Dec 2026.
- Zhuang, S., Zuccon, G., SIGIR 2022, arXiv 2204.00716. https://ar5iv.labs.arxiv.org/html/2204.00716 . Summarising fetch, 13 Dec 2026.
- Penha, G., Câmara, A., Hauff, C., ECIR 2022, arXiv 2111.13057. https://ar5iv.labs.arxiv.org/html/2111.13057 . Summarising fetch including Table 5, 13 Dec 2026.
- arXiv 2604.16576 (2026). https://arxiv.org/html/2604.16576v1 . Summarising fetch of the first 100,000 characters, 13 Dec 2026.
- Moffat, A., Scholer, F., Thomas, P., Bailey, P., CIKM 2015. University of Melbourne repository PDF. Raw text, 13 Dec 2026.
- Cucerzan, S., Brill, E., EMNLP 2004. https://microsoft.com/en-us/research/uploads/prod/2004/07/Cucerzan.pdf . Raw text, 13 Dec 2026.
- Hanneman, G., Monaikul, N., Nakatani, T., ACL 2024. https://aclanthology.org/2024.acl-long.750.pdf . Raw text, 13 Dec 2026.
- Bailey et al. (UQV100, SIGIR 2016) and Zuccon et al. (CIKM 2016): search snippets only; full texts not obtained.

Bearing on the plan: Feeds D38 (run F decisions).

### Q31. Embedding amenity linking without labelled development data

No source read gives a calibration-free rule for linking short phrases to a small closed vocabulary with embeddings. The two closest sources both set a threshold on labelled data.

SANTA (arXiv 2106.09493, 2021; summarising fetch of full text; authors not verified) maps each surface form to its highest-similarity canonical value, with an "other" class below a threshold "selected based on performance on dev set". The threshold value is not reported. The data has 2,500 labelled samples over 50 attributes with 50 surface forms each, about 38% labelled "other". Its stated 20/80 dev/test split gives about 500 dev and 2,000 test items (worked calculation, not a source). Table 2 gives accuracy of 76.6% for cosine similarity, 78.4% for SANTA with n-grams, 74.6% for Jaccard and 65.7% for fastText, with no denominator. The headline gains of 2.3% and 19.3% are relative (worked: 1.8 over 76.6 and 12.7 over 65.7).

TACLR (arXiv 2501.03835, 2025; summarising fetch of full text; authors not verified) predicts the top-1 value only if its cosine similarity beats a per-attribute learned null value. Its static thresholds (0.6, 0.65 and 0.7) were "selected via validation", and its hyperparameters were chosen "to maximize the F1 score on the validation set". On the Xianyu-PAVI test set (85,024 products; 458,954 attribute-value pairs, of which 272,285 are null), micro F1 is 86.2 with the learned null, against 75.5, 80.2 and 78.2 for the static thresholds. Training uses 809,528 products. It is a product-attribute extraction task at scale, not short-phrase closed-set linking, and its text conflicts with its Table 2 on training and validation sizes (unresolved).

Qwen3-Embedding: the search surfaced no official threshold or margin recommendation. A practitioner post (lead only, not evidence) advises calibrating on the corpus noise floor. Two searches and two full-text reads were done. The zero-shot closed-set normalisation search and arXiv 2609.20821 were not checked, for budget reasons.

Condition: not met. Neither source gives a calibration-free rule validated on short-phrase closed-set linking, and SANTA depends on a dev-tuned threshold. This is a search-coverage result, so the wider literature is not determinable. Strongest objection: the parser's coverage is capped by its roughly 40 canonical names. Paraphrases such as "pet friendly" for "pets allowed" fall to the unmapped log, so a comparison with vectors may measure vocabulary coverage, not retrieval. A reviewer will ask for a disjoint dev-set linker with a pre-declared threshold, or a statement that paraphrase recall is zero by design.

Other figures: subagent read, not re-checked by the parent.

Gaps: no 2023 to 2026 short-phrase closed-set linking source with a calibration-free rule; the zero-shot normalisation search and arXiv 2609.20821 not checked; the Qwen3 technical report not re-read; SANTA and TACLR authors not verified; both are summarising fetches, not checked against raw text.

Sources:
- SANTA, arXiv 2106.09493 (2021). https://ar5iv.arxiv.org/html/2106.09493 . Summarising fetch of full text, 13 Dec 2026.
- TACLR, arXiv 2501.03835 (2025). https://arxiv.org/html/2501.03835v4 . Summarising fetch of full text, 13 Dec 2026.
- Practitioner blog on embedding thresholds. https://labuladong.online/en/interview/rag/embedding/ . Lead only, search snippet; not used as evidence.

Bearing on the plan: Feeds D39 (run F decisions).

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

### C13. "Significance testing at 44 answerable questions is theatre."

*Steelman.* At 44 answerable questions, the smallest paired difference the design detects at 80% power is 13.0 points at alpha 0.05, and 14.4 at alpha 0.025, the first Holm step (worked calculation, assumed SD 0.3; D18). Benavoli et al. (2017) argue that a p-value does not separate effect size from sample size, and that a real difference can fail to reach significance with little data. Sakai's (2016) review of SIGIR and TOIS papers found 38 of 133 power-computable papers (29%) extremely overpowered and 9 (7%) extremely underpowered. The ASA's 2016 statement says conclusions should not rest only on whether a p-value passes a threshold.

*Rating: Moderate.* The power arithmetic and the critique hold, but no source read recommends against a pre-declared rule at this size, and Benavoli's Bayesian alternative still uses a threshold (a posterior probability above 0.95 in its example). Pre-registration (Nosek et al., 2018) is the guard against post hoc claims, so the condition is not met on the sources read.

*If right:* the README would give the detectable difference and intervals beside each comparison, and claim an order only where the declared test does.

*Settled by:* a simulation of the planned paired test at n 44 and 60 (Type I error and power, at the assumed SD and the real score scale; a worked calculation), plus a full read of Carterette (2015) and Amrhein et al. (2019). Neither was read in full (gaps). The Type I part is partly settled by the Q13 simulation.

### C14. "Uncapped recall@k is the wrong metric when a question has more matches than k."

*Steelman.* Uncapped recall for a question is hits divided by |E|, so its best possible score is min(k, |E|) / |E|. On the stress slice the mean ceilings are 0.499, 0.819 and 0.937 at k = 1, 3 and 5, so the mean reweights questions. Worked calculation (not a source): with k = 3, system X hits 0 and 3 on two questions with 3 and 12 matches, and system Y hits 1 and 1. Capped recall favours X by 1/6, and uncapped recall favours Y by 1/12, with identical hits. Ferrante, Ferro and Fuhr (2021) report that recall depends heavily on the per-topic recall base and so changes how systems are ordered. BEIR's own appendix argues for capping: with 500 relevant documents, R@100 cannot exceed 0.2. BEIR's main score is nDCG@10, not recall. Its recall is secondary: Table 9 gives Recall@100, capped on the datasets it marks, and Appendix G defines R_cap@k.

*Rating: Moderate.* The sign flip is arithmetic and the reweighting is real, but the convention is split: trec_eval's recall is uncapped, and BEIR's main score is nDCG@10 with capped recall as a secondary measure. Neither convention is shown to be wrong, and the size of the distortion depends on the owner's |E| distribution, which does not yet exist.

*If right:* the scorer would use min(k, |E|) in the denominator, and the README would state the convention. The owner may hand-write the scorer, so this is the owner's choice (D19).

*Settled by:* the owner's |E| distribution and per-question hit counts from a committed run, reporting both conventions and the count of questions with |E| > k. The buyer's task (coverage of all matches, or the best k) decides the primary convention, and only the owner can answer that.

### C15. "Owner-labelled expected sets are circular and favour parsed filters."

*Steelman.* If the owner writes a predicate and queries the listings to get expected sets, the parsed-filters retriever runs the same predicate and receives its own labels back. Pooling research shows a related and weaker mechanism: labels from one set of systems penalise systems that did not contribute to them. Buckley et al. (2007) show that a very effective system left out of the pool is underestimated. QUEST (Malaviya et al., 2023) shows that labels from structured category membership can miss true answers.

*Rating: Moderate.* The pooling and QUEST evidence supports the mechanism for pooled or category-based labels. However, 320 listings can be labelled completely, so pool bias does not transfer directly and only circularity remains. The plan does not say how the owner's expected sets are produced, so whether the trigger applies is unknown.

*If right:* the plan would name how expected IDs are produced (the owner reads listings, and any predicate used is recorded in `notes`) and add a check: about 20 questions labelled by reading listings without a predicate, with retriever scores compared across the two routes. The blind re-label in D20 covers this.

*Settled by:* the owner's `labelled_by` and `notes` record, and the agreement between predicate-based and read-based labels on the sample. Pooling studies do not settle it.

### C16. "TEI on CPU without a reference comparison is unverified: self-consistency is not correctness."

*Steelman.* A self-consistency gate cannot detect output that is consistently wrong. TEI has shipped such a defect for Qwen3-Embedding: issue #642 (June 2025, a GPU image) reports cosine below 0.2 against sentence-transformers for Qwen3-Embedding-0.6B, while a bge control gave 1.0. A consistently wrong output would pass the plan's self-consistency gate. Issue #704 (CPU image, August 2025) reports different vectors for the same request on repeated calls, which the repeat-call check does test.

*Rating: Moderate.* The 2025 defect is documented, and open issue #1008 (28 November 2026) shows a similar class after 1.10.0, for another model. The Qwen3-specific evidence from 1.10.x is weaker, and only a reference comparison tests the consistently wrong class.

*If right:* a reference comparison (sentence-transformers against TEI on the same CPU, 10 to 20 listings) becomes a gate. It needs a PyTorch install (size not measured) and a model download, each needing the owner's approval with name, source and size. D21 keeps the model-card check as the gate and leaves this as an owner option.

*Settled by:* a committed comparison of TEI cpu-1.10.1 vectors with sentence-transformers on the same listings. A cosine of 0.999 or more would settle it for this build. Until then the README says "repeatable on one machine" (D5).

### C17. "BM25 without stemming at k1 1.2 and b 0.75 is a weak-baseline strawman."

*Steelman.* Anserini's BM25 uses Porter stemming, English stop words, k1 0.9 and b 0.4 (confirmed from source in round 2). On BEIR, the BM25S comparison in its Table 3 shows that the parameter choice alone moves single datasets by up to 13.5 NDCG@10 points: FEVER 63.8 against 50.3 (+13.5), and Touché-2020 44.2 against 33.2 (+11.0), for (0.9, 0.4) against (1.2, 0.75). Armstrong et al. (2009) and Lin (2018) argue that many reported gains sit on weak baselines, and Yang et al. (2019) found 36 of 109 surveyed papers (33%) used baselines below the TREC median. The corpus matters too. Under a simple suffix rule, eight word groups split across the 320 listings (worked calculation, not a source; re-run by the parent). A query for "wardrobe" reaches 32 of the 86 listings that contain either form.

*Rating: Moderate.* These are NDCG@10 figures on BEIR corpora, not recall on property text. Single-dataset swings of 11 to 13.5 points exist, but the BM25S average is +1.2 with the sign varying (ArguAna goes the other way, at -7.9), so the direction for the owner's set is unknown until both variants run on it. No source read says reviewers require the Anserini defaults, so the reviewer clause adds nothing.

*If right:* an Anserini-style arm (Porter stemming, stop words, k1 0.9, b 0.4) would be added, or the deviation justified in the README. None of the sources read requires that arm. D22 takes the README route and adds a plural-only descriptive row.

*Settled by:* running both BM25 variants on the owner's set as a pre-frozen sensitivity arm, and reporting the recall difference with its interval. A stemmer needs a dependency (owner approval) or a hand-written stemmer.

### C18. "Embedding-based amenity linking reintroduces geometry into the predicates retriever."

*Steelman.* Embedding linking maps a buyer's phrase to the nearest of about 40 canonical amenity names, above a threshold. That is geometry choosing predicates, and the plan's design rule is that predicates, not geometry, choose the result set (plan section 1). A linked phrase can add or drop a filter, so the arm's result set would depend on vector similarity.

*Rating: Strong (for the narrow claim).* The argument applies directly to the plan's own design rule: linking changes which listings pass, and the plan says exact predicates choose the set. It does not extend to the whole arm, because geometry already enters through ranking and the vector fallback. The precedents read (RAT-SQL, BRIDGE and CodeS) use lexical value matching, and none of them reports an embedding-linking ablation.

*If right:* the primary parsed-filters arm would be exact-match only, which is the state before model approval. Linking would be a separate, labelled arm, with its threshold fixed before the scored run and every linked and unlinked phrase logged (D23).

*Settled by:* the log of phrases exact-matched and linked on the owner's set, and the exact-match arm compared with the linked arm on the same questions. The design already allows this comparison.

### C19. "The 1,024 against 256 comparison cannot show anything at this n."

*Steelman.* The 256-dimension vector is a prefix of the 1,024-dimension vector (D6). With the plan's assumed SD of 0.3, a paired comparison at 44 answerable questions detects about 13 points at alpha 0.05 and 14.4 at alpha 0.025 (worked calculation). The expected gap is small. jina-embeddings-v3, which is trained with Matryoshka learning, loses 0.6 nDCG@10 points from 1,024 to 256 dimensions (Table 7, retrieval column, full text). LIMIT's Qwen3 rows, probably the 8B model (inference), lose 3.5 points of recall@2 and 7.1 of recall@10 on a 46-document adversarial set.

*Rating: Moderate.* The expected-gap evidence is primary and small, but the 0.6B model's own truncation loss is unmeasured, and the SD is an assumption in both directions. At an SD of 0.1 the detectable gap is about 4.8 points, so a LIMIT-sized recall@10 gap could be detected only if the SD is that small.

*If right:* the 256-against-1,024 comparison becomes descriptive, with intervals and no test (D17). The Holm family drops to two comparisons, which lowers the first-step detectable gap from 15.1 to 14.4 points at SD 0.3.

*Settled by:* the per-question SD of the 1,024-minus-256 paired difference in a committed run, with its interval. A gap near 1 point is undetectable at any SD in the range. D27 adds the count of questions that lose, gain or tie.

### C20. "Clopper-Pearson is wastefully conservative; use Wilson or Jeffreys."

*Steelman.* Clopper-Pearson is exact but conservative. Thulin (2013) describes exact intervals as often too conservative, citing Agresti and Coull (1998) and Brown et al. (2001), and reports that Brown et al. recommend Wilson and Jeffreys for general use. Thulin (2012) says it is "often more natural" to study mean coverage than minimum coverage, citing Brown et al. Clopper-Pearson's mean coverage over p from 0.0001 to 0.10 is 0.978 to 0.989 at n 16 to 80, against 0.950 to 0.955 for Wilson (worked calculation, not a source).

*Rating: Moderate.* The criterion decides. Under minimum coverage, which the plan uses, Clopper-Pearson holds at 0.95 to 0.98 while Wilson falls to about 0.84 near the boundary. Near 1, where the supported-answer rate sits, the all-correct lower bounds of Wilson and Clopper-Pearson differ by under 0.1 points at n 44. Brown et al.'s boundary modification for Jeffreys, as described by Gillibert et al. (2021), is not verified against Brown's own text.

*If right:* the proportions would use Wilson (or the small-n interval Brown et al. recommend, once read) under an average-coverage criterion, and the README would state the criterion with its minimum-coverage figures beside it.

*Settled by:* reading Brown, Cai and DasGupta (2001) in full, including its coverage tables and boundary section (full text not reached; the publisher blocked automated access), then a worked calculation on the owner's likely rates. The criterion is the owner's choice, not a measurement.

### C21. "Use Qwen4-35B-A3B anyway—either 1-bit quantized locally for parsing/answers or via Qwen Cloud API."

*Steelman.* Qwen4-35B-A3B is Apache-2.0, posts strong reasoning and tool-calling results with only ~3.8B active parameters per token, and Qwen Cloud serves `qwen4-35b-a3b` via an API. Running Qwen4 as the query filter parser or answer generator would showcase the latest December 2026 architecture and close unseen-phrasing gaps that the rule parser misses (C6).

*Rating: Moderate (for full version); Weak (for minimum-version embeddings).* For embeddings, there is no Qwen4 embedding checkpoint at all, and TEI `v1.10.1` cannot serve `qwen4_moe`. For parsing/answers locally, `UD-Q4_K_M` (`35.18 GB`) exceeds `23.4 GB` RAM + `8 GB` VRAM and even `UD-IQ1_S` (`21.27 GB`) leaves minimal headroom for Docker/Postgres and degrades quality unmeasured; via Qwen Cloud API, it requires a paid key, per-call cost, and non-local repeatability checks (`D5`, `D8`, `C6`).

*If right:* Qwen4 belongs in the full-version head-to-head parser/answer comparison (after 22 Dec checkpoint, with explicit API cost and repeat-run tracking), not inside the offline minimum-version baseline.

*Settled by:* the Q22 Hugging Face API check (confirming no Qwen4 embedding model exists and `56.8B` total parameters), plus any future full-version experiment logging wrong/dropped/invented filters across three repeat runs of `qwen4-35b-a3b` beside the rule parser.

### C22. "A question set with no typos or terse queries flatters every retriever."

*Steelman.* Real enquiries, typed on a phone or into a portal's search box, contain misspellings and fragments
such as "2br marina furnisd". OpenAI's evaluation guide lists typos and short requests as standard edge cases (Q25),
and Zhuang and Zuccon (2021) found that typos significantly lower a dense retriever's effectiveness. If the owner
writes clean, complete sentences, every configuration looks better than it would in use. The ordering could also
change, because BM25 and the rule parser match exact tokens while a subword embedding model may partly absorb a typo.

*Rating: Moderate.* The effect of typos is shown on a primary source, but for 2021 BERT-based models on MS MARCO, not
for this model or domain. The guide is vendor advice. At four to six tagged questions, a typo subgroup can only be
described, not tested.

*If right:* the README's limits say the questions are mostly clean, and any ordering claim covers clean wording only.
A typo subgroup or slice is reported separately.

*Settled by:* a few tagged typo and terse questions beside the owner's set (D30), described separately; or, in the full
version, a seeded typo-variant slice of the owner's questions with the same expected IDs (D31).

### C23. "Capped recall is a non-standard metric that flatters every retriever."

*Steelman.* The standard tools report uncapped recall: trec_eval, pytrec_eval, ranx, ir_measures, Elasticsearch and the TREC 2025 product track (Q27). At k = 5 a system that returns 5 relevant of 40 scores 1.0, the same as one that finds all 5 of 5. Capped recall therefore hides coverage, and its denominator changes from question to question, so the number looks better than the standard one.

*Rating: Strong for the claim that uncapped is the standard; Moderate for "flatters".* The source code read in Q27 settles the standard. Whether capping flatters depends on how many questions have more matches than k, which the owner's set decides.

*If right:* the primary becomes uncapped recall, with capped recall reported beside it as a ceiling.

*Settled by:* the source code read in Q27.

### C24. "A verifier built on the rule parser makes the parser the ceiling of every answer."

*Steelman.* A predicate check makes the parser the limit on every answer. A missed requirement gives a false match, and a wrong predicate gives a false no-match. A question with no parsed predicate can never be declined. The parser is shared across the arms, so the comparison can measure the parser as well as the retriever (Q28).

*Rating: Moderate.* These failure modes are reasoning, not sourced. Q28 found no source that settles them.

*If right:* the answer figures measure the retriever plus the parser, and the README must say so. Recall@k is unaffected, because it is computed on the retrieved top k.

*Settled by:* the committed run's counts of no-match questions with no parsed predicate, and of unchecked phrases.

### C25. "A next-morning blind re-label measures memory, not consistency."

*Steelman.* A re-label the next morning may be done from memory. The Abercrombie et al. review warns against labelling "from memory" (Q29a). It also cites work, which this review did not read, showing that agreement falls as the gap grows (Li et al. 2010; Kiritchenko and Mohammad 2017). A short gap may therefore give an inflated figure.

*Rating: Moderate.* The review states the memory concern without measuring it. The cited trend fits a memory effect but does not show one.

*If right:* agreement is an upper bound on consistency, and the README reports it as one.

*Settled by:* recording each question's actual gap and reporting agreement beside it.

Source used only in this section:
- Geirhos, R., et al., "Shortcut Learning in Deep Neural Networks". Nature Machine Intelligence (perspective article, per the arXiv page; year not stated there); arXiv:2004.07780, submitted 16 Apr 2020, v5 21 Nov 2023. https://arxiv.org/abs/2004.07780 . Read 10 Dec 2026 (abstract, summarised). The page does not say that benchmarks can be solved by exploiting generation rules, so C4 relies on the general definition only.
- Bangachev, K., Bresler, G., Kogan, J., Polyanskiy, Y., "Is Dimensionality a Barrier for Retrieval Models?", arXiv:2605.23556, submitted 22 May 2026; no venue shown. https://arxiv.org/abs/2605.23556 . Read 10 Dec 2026 (summarising fetch of abstract). The abstract gives O(k log(n/k)) for the dimension and Θ(k^-1/2) for the maximal margin; it does not name LIMIT.
- LIMIT generator, `code/generate_limit_dataset.ipynb`, google-deepmind/limit (GitHub, undated; code in the repository, not the paper). https://raw.githubusercontent.com/google-deepmind/limit/main/code/generate_limit_dataset.ipynb (the GitHub page did not load its cells; the raw file did). Read 10 Dec 2026 (summarising fetch). Section 3 of `generate_ir_dataset` draws extra items from `unused_initial_items`; the notebook's conflict check is an empty set and never triggers.

Sources used only in C13 to C20:
- Armstrong, T. G., Zobel, J., Webber, W., Moffat, A. (2009), "Relative significance is insufficient: baselines matter too", SIGIR 2009 workshop. https://e.humanities.uva.nl/ireval/papers/paper_2.pdf . Read: full text (PDF); tables not fully extracted. The CIKM version was not read.
- Amrhein, V., Greenland, S., McShane, B. (2019), "Scientists rise up against statistical significance", Nature 567: 305-307. https://www.nature.com/articles/d41586-019-00857-9 . Read: browser page text only (standfirst and introduction; paywalled).
- American Statistical Association (2016), "ASA statement on p-values", official three-page PDF. https://www.amstat.org/asa/files/pdfs/P-ValueStatement.pdf . Read: full text of that PDF. The Wasserstein and Lazar article was not accessed.
- Benavoli, A., Corani, G., Demšar, J., Zaffalon, M. (2017), "Time for a change: a tutorial for comparing multiple classifiers through Bayesian analysis", JMLR 18: 1-36. https://www.jmlr.org/papers/volume18/16-305/16-305.pdf . Read: full text (PDF).
- Ferrante, M., Ferro, N., Fuhr, N. (2021), "Towards meaningful statements in IR evaluation: mapping evaluation measures to interval scales", arXiv 2101.02668. https://arxiv.org/abs/2101.02668 . Read: full text (PDF).
- Gillibert, A., Bénichou, J., Falissard, B. (2021), "Two-sided confidence interval of a binomial proportion: how to choose?", arXiv 2103.10463. https://arxiv.org/abs/2103.10463 . Read: full text; secondary description of Brown et al. (2001).
- Lin, J. (2018), "The neural hype and comparisons against weak baselines", SIGIR Forum 52(2). https://cs.uwaterloo.ca/~jimmylin/publications/Lin_SIGIRForum2018.pdf . Read: full text (PDF), including Table 1.
- Li, H. et al. (2024), "CodeS: towards building open-source language models for text-to-SQL", arXiv 2402.16347. Read: full text (PDF), value retriever and Section 9.5. Table 9 is garbled, so per-column figures are UNVERIFIED.
- Lin, X. V., Socher, R., Xiong, C. (2020), "Bridging textual and tabular data for cross-domain text-to-SQL semantic parsing" (BRIDGE), arXiv 2012.12627. Read: full text (PDF), Section 5.2.
- Nosek, B. A. et al. (2018), "The preregistration revolution", PNAS 115(11): 2600-2606. https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500 . Read: full text (HTML).
- Sturua, S. et al. (2024), "jina-embeddings-v3: multilingual embeddings with task LoRA", arXiv 2409.10173. https://arxiv.org/abs/2409.10173 . Read: full text (PDF), Table 7.
- Thulin, M. (2012), "Coverage-adjusted confidence intervals for a binomial proportion", arXiv 1204.5894 v2. https://arxiv.org/abs/1204.5894 . Read: full text; secondary.
- Thulin, M. (2013), "The cost of using exact confidence intervals for a binomial proportion", arXiv 1303.1288. https://arxiv.org/abs/1303.1288 . Read: full text; secondary.
- Wang, B. et al. (2020), "RAT-SQL: relation-aware schema encoding and linking for text-to-SQL parsers", arXiv 1911.04942. Read: full text (PDF), name-based and value-based linking passages.
- Yang, W., Lu, K., Yang, P., Lin, J. (2019), "Critically examining the 'neural hype': weak baselines and the additivity of effectiveness gains from neural ranking models", SIGIR 2019; arXiv 1904.09171. https://arxiv.org/abs/1904.09171 . Read: full text (PDF), meta-analysis and Table 1.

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
| Wilcoxon with Benjamini-Hochberg | Follows Otero et al. (ECIR 2025) on small-n error | Urbano (2019) says discontinue Wilcoxon; Urbano (2026) calls its continued use unjustified; dropped (D15) | Otero et al. 2025 (Q1); Urbano 2019 and 2026 (Q13, Q21); D15 | yes |
| Percentile or BCa bootstrap intervals | Intervals without a normality assumption | Paired coverage 0.930 to 0.941 (percentile) and 0.917 to 0.934 (BCa); single means under-cover near 1 | Worked simulation (Q13); D15 | yes |
| Wilson or Jeffreys intervals for proportions | Shorter; mean coverage about 0.955 (Wilson) | Minimum coverage about 0.84 (Wilson) and 0.88 to 0.90 (Jeffreys) near the boundary | C20 worked calculation; Thulin (2013), secondary; D16 | yes |
| scipy instead of standard-library functions | Tested t and beta functions with less code | A runtime dependency; owner's choice; standard library adopted | Worked checks with scipy 1.7.3 (Q13); D15 | yes, if approved |
| Uncapped against capped recall as primary | Uncapped matches trec_eval; capped reaches a perfect top-k score | Capped hides misses beyond k; a paired sign can flip (C14) | trec_eval `m_recall.c` (raw source); BEIR Appendix G (C14); D19 | yes (owner's choice) |
| LLM-drafted labels | Less owner labelling time | Otero et al. 2025: 54 to 94% false positives with all topics; owner must check every label | Q21; D25 | partly |
| Anserini-style BM25 (Porter stemming, stop words, k1 0.9, b 0.4) | Matches the Anserini reference setting | Needs a stemmer dependency or a hand-written stemmer; gains change sign by dataset | BM25S Table 3 (Q17); C17; D22 | partly |
| Postgres-native BM25 (pg_textsearch or pgx-bm25) | A real in-database BM25 to compare with the Python version | Image or extension install needs approval; adds work to a full schedule | Extension table (Q20); D24 | partly |
| Embedding amenity linking with a threshold | Covers paraphrased amenity phrases | Geometry chooses which predicates apply, which changes the result set | C18 (Strong for the narrow claim); Q18; D23 | no |
| ONNX, GPU or source-built TEI fallbacks | A route if the CPU gate fails | Each needs owner approval: ONNX export 2.40 GB with no licence stated; GPU image about 3.15 GB | Q16 fallback report; D21 | no |
| Full sentence-transformers reference comparison | Checks TEI vectors against the reference library | PyTorch and sentence-transformers installs (size not measured) need approval | Q16 review; C16; D21 | no |
| Yuan-embedding-2.0-en or Jasper-Token-Compression-600M | Higher MTEB(eng, v2) retrieval means (70.69 and 66.19, against 61.83) | Jasper runs custom code TEI does not serve; Yuan scores 59.9 on SCIDOCS against 32.7 for the next best, with unpublished training data | Parent's MTEB sweep (Q19); D27 | no |
| Qwen3-Embedding-4B or 8B | Means of 68.46 and 69.44 on the same ten tasks | Above the 1.2 GB weight limit; the backlog's 8B row covers it | Parent's MTEB sweep (Q19); D27 | no |
| Per-field parse accuracy (2601.16492 design) | Measured parser accuracy per field, comparable to a published design | Owner writes expected filters per question; they must not become the expected IDs | Q20 (2601.16492 Table 4); D24 | partly |
| NER-plus-rules parser (2601.16492 baseline) | A direct 2026 comparator for filter extraction | Downloads a BERT NER model (owner approval, with name, source and size); a fourth parser arm | Q20 (24.40% exact match); D24 | no |
| Analytic-weight convex combination (2607.02387) | Hybrid weight with no development split | No RRF comparison in that paper; geoscience data; a third fusion arm | Q20; D24 | no |
| Risk-coverage curve over the no-match threshold | Shows the abstention trade-off across thresholds | Needs a score per question; noisy at about 60 questions | Q21 (2610.16318); D26 | no |
| Explicit models (bootstrap ANOVA or mixed models) | Models the topic and system effects that the paired test ignores | More machinery than two declared comparisons and four configurations can support | Q21 (Urbano 2026, Section 4.3); D25 | no |
| Bayesian region of practical equivalence | Posterior probabilities; can say "equivalent" | Still a threshold; prior choice at 44 questions; no post hoc guard in the source | C13 (Benavoli et al. 2017); D15 | no |
| McNemar exact test on no-match outcomes | A paired test for the no-match decisions | At 16 no-match questions, p below 0.05 needs a 6 to 0 split; counts are reported instead | Q13 round 1 review; D16 | yes |
| Effect sizes and intervals only, with no decision rule | Avoids dichotomous "significant" wording (Sakai 2016) | Gives up the declared test that guards ordering claims against post hoc choice | C13 (Sakai 2016; Nosek et al. 2018); D15 | yes |
| `Qwen/Qwen4-35B-A3B` (local 1-bit/4-bit GGUF) | Latest Dec 2026 Apache-2.0 MoE LLM (~3.8B active) for parsing/answers | Not an embedding model; `35.18 GB` (Q4_K_M) / `21.27 GB` (IQ1_S) overflows or saturates 8 GB VRAM + 23.4 GB RAM; unsupported by TEI | Q22 (`tree/main`, HF blog); C21; D28 | no |
| Qwen4 (`qwen4-35b-a3b` / `qwen4-max` via Qwen Cloud API) | Managed frontier Qwen4 reasoning/tool calling for LLM parser or answerer | Needs paid API key and cost tracking; not local or deterministic; backlog item for 22 Dec | Q22 (`README.md`); C21; D28 | no (backlog) |
| `Qwen/Qwen3-VL-Embedding-2B` (Jan 2026) | 2026 Qwen multimodal embedding checkpoint (`2.13B` BF16 params) | `~4.26 GB` BF16 exceeds `1.2 GB` weight limit and targets image-text multimodal tasks | Q22 (HF API); D27 | no |
| Typo and terse phrasings beside the owner's set (run E) | A described subgroup for realistic wording | Owner time; four to six questions each, so description only; counted in the primary set only if the owner chooses | Q25 (OpenAI guide; Zhuang and Zuccon 2021); C22; D30 | yes, the owner's choice |
| Generated typo slice of the owner's questions (run E) | A controlled typo test that reuses the owner's labels | An edit script, an extension of the stress-slice exception, and checks that edits keep meaning | Q25; C22; D31 | no (backlog) |
| Agent tasks with argument checks, kept traces and negative controls (run E) | Explainable agent failures; a check that stale listings get no viewing request | Expected arguments written per task; trace storage | Q26 (OpenAI agent-evals guide and blog post); D32 | no (backlog) |
| Uncapped primary recall (run F) | Matches the standard tools (ranx, ir_measures, Elasticsearch, TREC 2025 Product, MTEB's recall) | At k = 5 a perfect answer scores 0.625 when 8 listings match; depends on depth | Q27 (raw source, checked by the parent) | yes |
| Capped primary recall (run F) | A perfect top k scores 1.0 whatever the number of matches; MTEB defines it as `recall_cap` | Hides coverage beyond k; a non-standard metric against the sources read | Q27 (MTEB source; no caller found in the files read) | yes (owner's choice) |
| Parameter-free predicate verification for no-match (run F) | A no-match decision with no fitted threshold | The parser becomes the ceiling; a question with no parsed predicate can never be declined | Q28; C24 | partly |
| Score threshold calibrated on a development set (run F) | Abstention on low-scoring retrieval | Needs a labelled in-domain set; the owner's questions would be both calibration and test; a score cannot see a price cap or furnishing | Q28 (arXiv 2402.12997) | no |
| Pooled candidates as a labelling aid (run F) | Owner labels a candidate list instead of every listing; standard in TREC-style collections | Pool bias against unpooled systems is unquantified; a search summary (UNVERIFIED) says manual runs contributed most unique relevant documents at TREC-8 | Q29b (Zobel 1998; Buckley et al. 2007) | no |
| A next-morning blind re-label (run F) | A consistency check on the owner's labels, cheap to run | Memory may inflate agreement; no source gives an interval rule; the actual gap must be recorded per label | Q29a (Abercrombie et al. 2023, parent-checked); C25 | yes, if the gap is recorded |
| Embedding linking with a dev phrase list (run F) | Links paraphrased amenity phrases such as "pet friendly" to a canonical name | Needs a dev phrase list and a threshold set on it alone; no calibration-free rule found; SANTA's threshold was dev-tuned | Q31 (SANTA, arXiv 2106.09493; TACLR, arXiv 2501.03835); C18 | no |

Source details are in section 2 (Q1 to Q12) and section 3. The 9-point figure is a worked calculation from an assumed SD of 0.3, not a measured value. A hold-out split is a design option; the choice belongs to the owner, and this run gives no rule.

Run B rows are based on the evidence in section 2 (Q7 to Q12) and section 3 (C6 to C12), except SPLADE. Its source is Formal, Piwowarski and Clinchant, "SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking", arXiv:2107.05720, submitted 12 Jul 2021 (SIGIR 2021 short paper, per arXiv comment). https://arxiv.org/abs/2107.05720 . Read 10 Dec 2026 (summarising fetch of abstract). The abstract claims "competitive results" with dense and sparse methods, gives no numbers and does not name BM25 or LIMIT. A mailing-list report of a SPLADE LIMIT-small score exists; it is informal and UNVERIFIED, so it is not used.

The rows rest on section 2 (Q13 to Q21) and section 3 (C13 to C20). Each figure in a row is the one those entries cite. The MTEB means come from the parent's sweep of the MTEB results repository (Q19). Each row is an alternative that run C considered and did not adopt, or adopted only as an owner option or a backlog item; D15 to D27 record the decision for each.

## 5. Decision log

**D0 (pre-research & implementation choices recorded 9–10 December 2026; backfilled 11 December 2026).**
- Embedding switch (9 Dec, commit `1099df5`): switched planned embedding model from `BAAI/bge-small-en-v1.5` (`384`d, `sentence-transformers`) to `Qwen/Qwen3-Embedding-0.6B` (`1,024`d/`256`d, TEI CPU default + optional GPU profile), moved checkpoint from 21 to 22 Dec, and mandated no agent edits the owner's hand-written part.
- Predicate & LIMIT addition (9 Dec, commit `21e831b`): moved rule-based parsed filters from backlog into minimum version, added canonical `amenities` + alias descriptions, added `data/stress/` template slice, Appendix F metrics, and optional `LIMIT-small` check.
- Skeleton & implementation choices (9–10 Dec, commits `9a13450`, `6bc6eb3`): pinned Python `3.15.3`, enforced LF endings in `.gitattributes` to protect `listings.jsonl` SHA-256 on Windows, fixed `src/documents.py::listing_text` format, and expanded `src/retrieval/parser.py` predicates (`property_types`, `buildings`, `bedrooms_any`, `bedrooms_min`, `bedrooms_max`, `wants_available`) beyond the initial summary list in plan §1.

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

### Run C decisions (D15 onwards)

Written by the parent session on 10 December 2026, after reviewing Run C rounds 1 to 4 (section 2, Q13 to Q21;
section 3, C13 to C20). The parent checked the figures these entries rest on against their primary pages or re-ran
them (section 2 says which). D1 to D14 are not edited; an entry below that replaces part of one says "supersedes".
Simulations are worked calculations on generated data, not measurements of any retriever.

**D15. Comparisons use one rule: a paired t-test with Holm. Intervals change. Change (supersedes D4's bootstrap
intervals, its Wilcoxon check and its "no ordering where an interval includes zero" rule).**
- Why: Urbano, Lima and Hanjalic (2019, full text) find the t-test and permutation test hold their Type I rate at
  50 topics, rank the t-test first, and recommend dropping Wilcoxon, the sign test and, except at large samples, the
  bootstrap-shift test (Q13a). The Q13h simulation agrees on this project's score scale: paired t 0.0455 to 0.0560 in
  eight cells at n 44 and 59; bootstrap-shift above 0.05 in seven of eight; near the ceiling the t-test is
  conservative (0.0005 to 0.0425) (Q13h and its addendum). Sakai (2014) recommends paired t intervals with effect
  sizes (Q13f).
- Why (intervals): for paired differences the Student t interval covers best: at least 0.942 in every mid-range
  cell, where BCa falls to 0.917, and 0.949 at n 44 with one arm near the ceiling (Q13h and addendum). For one
  system's mean, every standard interval under-covers near the ceiling: t, percentile and BCa reach only 0.83 to 0.92
  at n 44, and 0.39 to 0.84 at the plan's subset sizes of 10 and 14. A beta interval on the summed recall covers at
  least 0.987 in all 24 cells (Q13h addendum).
- Plan change (decision rule, declared before the run): a two-sided paired t-test on per-question recall@5
  differences over all answerable questions, with Holm over the declared family (two comparisons, D17). An ordering
  is claimed only when the Holm-adjusted p is below 0.05. The mean difference is reported with its interval as the
  effect size. No other test is reported as a decision.
- Plan change (intervals): paired differences get a 95% Student t interval, clipped to [-1, 1], labelled
  descriptive. Single-system figures (recall@k per retriever, overall and per question type) get the beta-on-sum
  interval: with s the sum of per-question recall over n questions, lower = Beta^-1(0.025; s, n - s + 1) (0 when
  s = 0) and upper = Beta^-1(0.975; s + 1, n - s) (1 when s = n). The README says it is conservative (at 44 to 59
  questions, 1.2 to 1.4 times the width of t in the mid-range cells and 1.3 to 1.8 times near the ceiling, where t
  under-covers), that it is not a textbook method for non-binary scores, and that its coverage rests on the
  committed simulation. For 0/1 scores it is Clopper-Pearson (D16).
- Plan change (degenerate cases, declared before the run): if every paired difference is 0, the comparison is
  reported as identical on every question, p = 1, interval [0, 0]. If every difference is the same non-zero value,
  p is the exact two-sided sign-test value 2^(1 - n).
- Plan change (implementation): standard library only. A regularised incomplete beta (`math.lgamma` and a continued
  fraction) gives the t distribution and the beta quantiles, with quantiles by bisection. Unit tests check reference
  values computed with scipy 1.7.3 in this research (for example t(0.975, 43) = 2.016692). `pyproject.toml` keeps no
  runtime dependency; scipy 1.18.1 has a Python 3.15 Windows wheel if the owner prefers it. With no resampling,
  `results.json` repeatability no longer depends on a random seed (D5). The simulations are committed under
  `docs/research/` so a reviewer can re-run them.
- Strongest contrary: Parapar et al. (2020, full text) find the t-test conservative at small query sets, with
  Wilcoxon near nominal and most powerful (Q13a), so the rule may miss real differences. Benavoli et al. (2017) and
  the ASA statement warn against conclusions resting on a threshold alone (C13, Moderate). The rule is kept because
  a declared rule is what guards against post-hoc claims (Nosek et al. 2018), and the README reports every interval
  and effect size beside it. The beta-on-sum interval's coverage is simulated, not proven.

**D16. Proportions use Clopper-Pearson, judged by minimum coverage. Change.**
- Why: the supported-answer rate is expected near 1, where Wilson's minimum coverage falls to about 0.84 at n 16 to
  80 and Jeffreys' to about 0.88 to 0.90, while Clopper-Pearson stays at or above 0.95 (Q13e; C20, two independent
  worked calculations that agree to four decimals). At n 44 the all-correct lower bounds of Wilson and
  Clopper-Pearson differ by under 0.1 points, so the cost of the guarantee is small where it matters most.
- Plan change: the supported-answer rate, no-match precision and no-match recall get Clopper-Pearson intervals with
  their counts. The criterion, minimum coverage, is named in the README. No McNemar test on no-match outcomes: at 16
  no-match questions the exact test needs a 6 to 0 split to reach p < 0.05 (Q13d), so the counts are reported
  instead.
- Strongest contrary: secondary sources say Brown, Cai and DasGupta (2001) recommend Wilson or Jeffreys under an
  average-coverage criterion (C20, Moderate). Their paper could not be read (the publisher's site blocked automated
  access), so this rests on secondary descriptions and stays a gap.

**D17. The 1,024-against-256 comparison becomes descriptive. Change (supersedes D4's three-comparison family;
D11 holds).**
- Why: the expected gap is small against what 44 answerable questions can detect. jina-embeddings-v3 loses 0.6
  nDCG@10 points from 1,024 to 256 dimensions (Table 7, an MRL-trained model). LIMIT's Qwen3 rows lose 3.5 points of
  recall@2 and 7.1 of recall@10 on a 46-document adversarial set, probably for the 8B model (Q5, C19). At an assumed
  SD of 0.3 the design detects about 13 to 15 points (C19, Moderate).
- Plan change: the declared Holm family has two comparisons: BM25 against vector at 1,024, and parsed filters
  against vector at 1,024. The detectable difference at SD 0.3 and 44 answerable questions becomes 14.4 points at
  Holm's first step and 13.0 at the second (worked calculation). The 1,024-against-256 gap is reported with its
  paired t interval and no test, and the README names no cause (D11).
- Strongest contrary: the SD of paired differences between nested vectors may be far below 0.3. At 0.1 the
  detectable gap is about 4.8 points, which LIMIT's recall@10 gap exceeds (C19). A large gap stays visible in its
  interval; it just carries no test.

**D18. The question count is "60 minimum, 80 welcome". Change (supersedes D4's "aim for 80").**
- Why: moving from about 44 to about 59 answerable questions narrows the detectable difference by 1.8 points at SD
  0.3 (1.2 to 2.5 points at SD 0.2 to 0.4), under the 3 points set before reading (Q13g, worked calculation).
- Plan change: the owner is asked for 60 questions; more are welcome. The README states the detectable difference at
  the committed answerable count from the table below (worked calculation by the parent: paired t, non-central t,
  80% power, assumed SD 0.3, scipy 1.7.3; the standard library has no non-central t, so the runner does not compute
  it). Points at Holm's first step (alpha 0.025) and second step (alpha 0.05):
  answerable n 36: 16.0 and 14.4; 40: 15.1 and 13.6; 44: 14.4 and 13.0; 48: 13.7 and 12.4; 52: 13.2 and 11.9;
  56: 12.7 and 11.4; 60: 12.2 and 11.0; 64: 11.8 and 10.7. For an n between rows, the README quotes the row below it.
- Strongest contrary: the SD is unmeasured; at SD 0.5 the gain would reach about 3 points.
- Note (14 December 2026): D44 changes how the figure is computed and quoted. The table above stays as the
  reference values.

**D19. The recall definition is the owner's choice, named before the run, with ceilings reported. Owner.**
- Why: trec_eval's recall is uncapped and its help text says recall "does not average well"; BEIR's main score is
  nDCG@10, with capped recall (R_cap@k) on some datasets in its secondary recall table (Q14a; C14 with the parent's
  correction). With identical hits, the two conventions can disagree on the sign of a paired difference (C14, worked
  example). On the stress slice the uncapped ceilings are 0.499, 0.819 and 0.937 at k 1, 3 and 5 (Q14b).
- Proposal: the owner names the primary definition before the run. Capped recall fits "did the five listings shown
  include what could be shown"; uncapped fits "how much of the full match set was found". The other definition is
  reported as secondary, never as a decision. Whatever the choice, the runner reports the count of questions with
  |E| > k and, for uncapped recall, the mean ceiling beside every recall figure, including each stress-slice cell.
  The plan's recall@k definition is marked as pending the owner's choice; if the owner hand-writes the scorer, no
  agent writes it.
- Strongest contrary: capped recall hides misses beyond k (with 30 matches, five correct listings score 1), and
  reporting two definitions invites choosing after the fact. Naming the primary first answers the second point.

**D20. Labels: a recorded route, a blind re-label and a fragility count. Owner for the owner's time; change for the
runner.**
- Why: one assessor is not self-consistent. On TREC near-duplicate pairs, consistency was 76 to 84% on six of seven
  collections (85% on the seventh) (Scholer et al. 2011, relevant-pair denominator), and detailed instructions gave no significant gain,
  though the test could detect only large effects (Webber 2012) (Q15c). Labels produced by a predicate query would
  grade the parsed-filters arm against its own form, the same shape as pool bias (C15, Moderate; Buckley et al. 2007;
  QUEST).
- Proposal to the owner: record in `notes`, per question, how the expected IDs were found (reading listings, or a
  query then checked). Re-label 15 to 20 questions blind, at least a day later, by reading listings without a
  predicate query, and report agreement with its denominator. Resolve disagreements before the freeze by a written
  rule, and report them. Write match criteria, with an explicit threshold for "matches", for vague and comparison
  questions (Sormunen 2002, abstract only, via a summarising fetch). The time is an estimate of 1 to 3 hours.
- Plan change (runner): for each declared comparison, a fragility count: the fewest questions whose paired
  difference, set to zero in order of how much they favour the winner, makes the Holm-adjusted p 0.05 or more. It
  is computed from the committed run, with no new labels.
- Strongest contrary: system rankings are stable under assessor disagreement at TREC scale (Voorhees, secondary,
  tau about 0.9; Parry et al. 2025, tau 0.879 to 0.897), so a blind re-label may change nothing. Those are many
  systems and topics; this project has four configurations, where one swap is a different result.

**D21. Monday's TEI gate gains pins, single-input batching and a reference check. Change.**
- Why: the image preloads a fake-Intel shim and requests AVX-512 instructions, while this CPU has AVX2 only, and
  Intel documents the setting as unavailable on non-Intel processors (Q16f). TEI has shipped consistently wrong
  vectors for this model before (#642, 2025, cosine below 0.2 against sentence-transformers), which a
  self-consistency check cannot see (C16, Moderate). Batch-dependent output (#882) was fixed in 1.10.0 (Q16c).
- Plan change (pins and approval request): image
  `ghcr.io/huggingface/text-embeddings-inference:cpu-1.10.1`, digest
  `sha256:65757d88b73e0a897d63716e4069116e90789b3dd7524dab420133f175e3718f`, about 240 MB compressed (a manifest sum);
  model `Qwen/Qwen3-Embedding-0.6B` at revision `97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3`, `model.safetensors`
  1,191,586,416 bytes plus about 16 MB of tokenizer and configuration files (`tokenizer.json` 11,423,705,
  `vocab.json` 2,776,833 and `merges.txt` 1,671,853 bytes), Apache-2.0.
- Plan change (settings): `MAX_BATCH_REQUESTS=1`, and the client sends one text per request.
- Plan change (gate; every check must pass, or the vector rows are recorded as not run): (1) the container log has
  no "MKL ERROR"; (2) the model card's example reproduces: the 2 x 2 query-document cosine matrix, with the card's
  exact strings and instruction, is within 0.005 of 0.7646, 0.1414, 0.1355 and 0.6000 (the card's own vLLM row
  differs by up to 0.0026, which sets the tolerance); (3) repeated calls return identical vectors; (4) every vector
  is finite with unit norm; (5) the ten title-query top-1 check. Check 2 catches the #642 class with no download;
  check 5 catches gross retrieval failure but not small drift.
- Plan change (fallbacks, in order): first `MKL_ENABLE_INSTRUCTIONS=AVX2`, which needs no download and is untested.
  Every other fallback needs the owner's approval with name, source and size: the GPU image (about 3.15 GB) for the
  owner's runs; a source-built image without MKL; the ONNX community export (2.40 GB, no licence stated, so not
  recommended). A full sentence-transformers comparison on CPU is an owner option (PyTorch and sentence-transformers
  installs, sizes stated when asked). Without an approved route, the vector rows are not run; no method is swapped
  silently.
- Strongest contrary: the card check is four numbers on two English pairs and does not prove agreement on listing
  text. Open PR #1008 shows the consistently-wrong class recurring after 1.10.0 for another model.

**D22. BM25 keeps its form and names it; a plural-folding row is added. Change (D3 holds).**
- Why: by the rule set before reading (Q17), stemming moves BM25 more than formula variants do (BM25S: +1.3
  NDCG@10 on its BEIR average, against a 0.4-point spread across five variants), and Lucene's default analyzer
  neither stems nor drops stop words while Anserini does both. That selects the README-deviation branch, not a change
  of the primary.
- Plan change: the README names the variant: Okapi BM25, Lucene IDF ln(1 + (N - n + 0.5)/(n + 0.5)), exact document
  lengths, regex tokenizer `[a-z0-9]+`, no stemming, no stop words, k1 1.2, b 0.75. It states the Anserini defaults
  (Porter stemming, English stop words, k1 0.9, b 0.4) as the deviation. A pre-frozen descriptive row runs the same
  BM25 with a plural-only normaliser on listings and queries, a short rule written and tested before the run. It is
  reported with its paired t interval against the primary BM25, outside the Holm family. A full Anserini-style row
  moves to the backlog, because it needs a stemmer dependency or a hand-written Porter stemmer.
- Strongest contrary: this project's own listings. Under a simple suffix rule, eight word groups are split across
  listings, mostly singular and plural (wardrobe and wardrobes, view and views, pet and pets). A query for
  "wardrobe" reaches 32 of the 86 listings that contain either form (C17 worked calculation, re-run by the parent). That penalty
  lands on BM25 against vector, one of the two declared comparisons. The descriptive row measures it. BM25S also shows
  single datasets moving by up to 13.5 NDCG@10 points with k1 and b (mixed in sign).

**D23. Parsed filters use exact matching; embedding linking becomes a separate row or waits. Change.**
- Why: linking by embedding similarity lets geometry choose which predicates apply, and so which listings are in
  the result set, against the plan's own design rule (C18, Strong for this narrow claim). NIL thresholds in the
  entity-linking papers read are tuned on labelled validation data and differ by dataset (Q18a), and this project has
  no labelled phrase data that would not leak (Q18d).
- Plan change: the primary parsed-filters arm matches canonical names exactly and logs every unmapped phrase.
  Embedding linking runs only as a separate, labelled descriptive row, and only if a development phrase list is
  committed before the frozen run, disjoint from the stress aliases, the description aliases and the owner's
  questions (with an overlap check), with the threshold set on that list alone. Otherwise it goes to the backlog.
  Monday loses the linking task.
- Strongest contrary: exact matching misses paraphrases that the owner's vague questions will contain. The
  unmapped-phrase count is reported for that reason. Geometry still enters the arm through the ranking of passing
  listings and the vector fallback (plan section 1); both are stated, and the fallback is counted.

**D24. Round 4: natural-language search over structured listings and Postgres BM25. Holds; backlog grows.**
- Why: by the rule set before reading, the plan would change if a 2025 to 2026 source gave a standard method or
  benchmark for this task, or if a BM25 extension were in the pinned image. Neither was found. The nearest source is
  one paper (arXiv 2601.16492, January 2026): conversational product queries turned into filters, scored per field by
  exact match, where a NER-plus-rules baseline gets 24.4% of 151 queries fully right against 99.4% for a fine-tuned
  model (Table 4, read by the parent). The pgvector v0.8.7 Dockerfile installs only pgvector (Q20).
- Holds: the rule parser, the Python BM25 and the pinned image (digest in section 8). pgvector 1.0.0 (8 December 2026)
  adds no full-text or hybrid feature, and its changed defaults touch only HNSW and IVFFlat, which the minimum version
  does not use, so 0.8.7 stays.
- Backlog: a Postgres-native BM25 row. pg_textsearch and pgx-bm25 are both under the PostgreSQL License, support
  PostgreSQL 17 to 19 and default to k1 1.2 and b 0.75 (READMEs, read by the parent). With an English configuration
  they stem and drop stop words, so one such row would also be the stemmed comparison that D22 moved to the backlog.
  Installing either needs the owner's approval. Also to the backlog: a convex combination whose weight is computed
  from each retriever's standalone score (arXiv 2607.02387) as a third fusion row; and a note that pgvector 1.0's
  HNSW iterative-scan default can slow distance-filtered queries, to check before any HNSW work.
- Owner option, not a change: per-field parse accuracy on the owner's filter questions, in the paper's design. It
  needs expected filters written per question, which the owner would write, and it must not become the source of the
  expected listing IDs (D20).
- Strongest contrary: search coverage. The 2026 items found run from January to July, plus releases. A later
  benchmark may exist that these searches missed. 2601.16492's queries were rewritten from ESCI, not written by users.

**D25. Round 4: evaluation methods. The test holds; the label route is the owner's, and is recorded. Holds; owner.**
- Why: no 2025 to 2026 source recommends a different test for tens of questions in a way that survives the round 1
  evidence. Urbano (SIGIR 2026) argues that "the continued use of Wilcoxon in IR evaluation is unjustified", which
  agrees with D15. Otero et al. (ECIR 2025) recommend Wilcoxon with Benjamini-Hochberg; round 1 read it in full and
  weighed it (Q13a, Q21).
- Why (labels): two SIGIR 2025 papers test significance decisions under LLM labels against human labels. Otero et al.
  find that 36 to 94% of system pairs with no significant difference under human labels become significant under LLM
  labels (Tables 3 and 4, read by the parent); McKechnie et al. find zero-shot labels miss about half of the
  significant pairs on TREC DL 2019 (Q21).
- Proposal to the owner: the reference for every comparison is the owner's own labels. AGENTS.md lets the owner
  write or check each question, so model-drafted labels are the owner's call; the recommendation is not to use them.
  If any are used, the owner checks every one, the route is recorded per question (D20's `notes` field), and the
  README says how many questions it covers.
- Strongest contrary: Urbano's own Section 4.3 argues for moving from tests to explicit models (bootstrap ANOVA,
  mixed models). With two declared comparisons and four configurations, a model adds little the paired test does not
  give, but the point stands for the full version. Otero et al. (ECIR 2025) find t-based adjusted procedures
  conservative at small topic counts, which is the power cost D17 and D18 already state.

**D26. Which listings an answer cites is decided before the run, and answers get two rates and two counts. Owner
for the rule; change for the figures.**
- Why: the plan never says which listings an answer cites, and the supported-answer check cannot see a cited listing
  that exists and is described correctly but is not one the owner expected, or an expected listing left out.
  Buchmann and Gurevych (2025, revised March 2026) name these as the two main citation failures, wrong citations and
  too few citations, scored against gold evidence (Q21). Abstention benchmarks report, beside abstention precision
  and recall, how often answerable questions are attempted (DeclineCraft, October 2026) and how good the answers given
  are (AbstentionBench, 2025).
- Proposal to the owner (the cited-set rule, declared before the run): the default is the configuration's top-5
  retrieved listings minus sold and let listings; the alternative is the listings that pass the no-match decision,
  capped at a stated number. The rule touches the no-match decision, which the owner may write by hand, so the owner
  chooses. If dropping sold and let listings leaves nothing to cite, the no-match decision sets what the answer
  says; this entry does not define it.
- Plan change (new figures, from the owner's labels, no new labelling): (1) answerable attempt rate: answered
  answerable questions over answerable questions, with Clopper-Pearson (the rate form of the existing wrongly-declined
  count); (2) answered-set hit rate: answered questions citing at least one expected ID, over all answered questions
  (an answered `NO_MATCH` question counts as a miss), with Clopper-Pearson; (3) count of cited IDs outside the
  expected set, reported beside its floor, the sum over answered questions of max(0, cited count - |E|), which no
  retriever can avoid when the cited count exceeds |E|; (4) count of expected IDs not cited. Counts, not precision,
  because a fixed cap limits precision by design. Figures (3) and (4) exist only once the owner has chosen the rule.
- Strongest contrary: with the cited set tied to the top 5, figures (3) and (4) largely restate recall@5 and say
  little new about the template itself. They are kept because they are what a buyer would see, and because the
  no-match decision changes which questions are answered. A risk-coverage curve over the no-match threshold
  (2610.16318) would be noisy at about 60 questions and is not added.

**D27. Round 4: embedding models and serving. The model holds; the 256 comparison reports per-question counts.
Holds, with one change.**
- Why: by the rule set before reading, the plan would offer the owner a different model if an open model released or
  updated in 2026, with at most about 1.2 GB of weights and served by TEI on CPU, beat Qwen3-Embedding-0.6B by 3
  points on the MTEB(eng, v2) retrieval mean (61.83, so a bar of 64.83). The parent scored every folder of the MTEB
  results repository on the ten tasks: 809 models, 151 with a complete record (Q19). Ten complete records clear the
  bar. Eight are 4 billion parameters or more, or have no open weights. The two small ones were both released in
  November 2025, so the rule is not met. Setting the date aside, neither fits: Jasper-Token-Compression-600M (66.19,
  MIT) runs on custom model code that TEI does not serve; Yuan-embedding-2.0-en (70.69, Apache-2.0, a fine-tune of
  Qwen3-Embedding-0.6B) scores 59.9 on SCIDOCS, where the next best of the 151 is 32.7 and its own base model 24.4,
  and its training data is not published, so its mean is not taken as evidence of general retrieval quality. No TEI
  release follows 1.10.1, and the Qwen3 padding fix of November (#974, #975) concerns token-level output, not the
  pooled route the plan uses.
- Holds: Qwen3-Embedding-0.6B at the pinned revision, the TEI 1.10.1 digest, and D21's gate. Qwen3-Embedding-4B
  (68.46) and 8B (69.44) clear the bar only above the size limit; the backlog's 8B row already covers that.
- Plan change: beside the paired interval for 1,024 against 256 (D17), report how many questions lose, gain or tie on
  recall@5. A 2026 abstract (arXiv 2610.17742) reports that truncation losses are uneven across items and hidden by
  averages, and the count costs nothing.
- Strongest contrary: Yuan-embedding-2.0-en is the same size and architecture as the plan's model, under the same
  licence, and its other nine tasks are not all outliers. A suspicious pattern is not proof of contamination; the
  owner may ask for it as a descriptive row, with its own download approval (about 1.19 GB). The partial records
  were screened against the baseline on their own tasks: nine beat it by 3 points or more, and none meets the
  clause (each is above the size limit, API-only, or last modified before 2026; Q19). A model with no MTEB record
  cannot be judged here. A new theoretical result (arXiv 2608.21494,
  abstract only) separates single-vector from multi-vector retrieval exponentially; it supports exact predicates
  choosing the result set and is cited at abstract level only.

**Findings from run C that changed the plan most:** D15 (one decision rule, the paired t-test with Holm, and a
conservative interval for single means, because every standard interval under-covers near a recall of 1), D21 (a TEI
gate that checks the model card's published scores without a download) and D23 (exact matching in the parsed-filters
arm). Round 4 found no newer model, benchmark or method that changes the minimum version (D24, D25, D27).

### Run D decision (D28, 11 December 2026)

**D28. Qwen4 cannot replace Qwen3-Embedding-0.6B in the minimum version; Qwen4-35B-A3B enters the full-version backlog as a hosted LLM candidate. Holds (D27 stands); backlog grows.**
- Why: primary Hugging Face API checks (`11 Dec 2026`, Q22) show `Qwen/qwen4` contains only `Qwen/Qwen4-35B-A3B` and `Qwen/Qwen4-35B-A3B-FP8` (`image-text-to-text`, `qwen4_moe`, `56.82B` total parameters including `20.5B` PLE n-gram table = `113.65 GB` BF16, `35.18 GB` `UD-Q4_K_M`, `21.27 GB` `UD-IQ1_S`). No `Qwen4-Embedding` or `Qwen4-Reranker` model exists, and TEI `v1.10.1` does not serve `qwen4_moe`. Local execution exceeds 8 GB VRAM and saturates 23.4 GB RAM.
- Plan change: minimum-version retrieval continues on `Qwen/Qwen3-Embedding-0.6B` via TEI `cpu-1.10.1`. Section 7 (full-version backlog) adds `Qwen4-35B-A3B` (via Qwen Cloud API, with paid-API approval and cost tracking) as an optional comparator for the LLM filter parser (`D8`/`C6`) and LLM answerer (`C3`).
- Strongest contrary: C21 (local 1-bit `UD-IQ1_S` GGUF or Qwen Cloud API could power an LLM parser/answerer now). Rejected for minimum version because Qwen4 does not solve embedding retrieval, paid external APIs are out of scope for the free offline baseline, and a 21.3 GB 1-bit model risks quality degradation and OOM beside Docker/Postgres.
- Owner approvals recorded (11 December 2026; confirmed by the owner on 13 December): Docker confirmed moved to `D:` (`D:\Docker\DockerDesktopWSL`); downloads approved (`Qwen3-Embedding-0.6B`, TEI `cpu-1.10.1`, optional `LIMIT-small`); Friday manual sanity queries approved. Owner choices remaining before Tue 15 Dec freeze: primary `recall@k` definition (`D19`), hand-written module choice + threshold (`D7`), cited-set rule (`D26`), and checking/freezing the question set (`D20`/`D25`).

**Owner decisions run C adds:** the recall definition (D19); the label protocol and blind re-label (D20); the label
route (D25); the cited-set rule (D26); the Monday approvals with their sizes (D21); whether embedding linking gets a
development phrase list (D23); scipy instead of the standard-library route, if preferred (D15).

**Effect on the schedule (run C; estimates, not measurements):**
- Monday 14 December loses embedding-based amenity linking and gains the TEI pins, `MAX_BATCH_REQUESTS=1` and the
  model-card reference check.
- Tuesday 15 December loses the bootstrap and Wilcoxon. It gains the standard-library beta and t functions with their
  tests, Clopper-Pearson, the beta-on-sum interval, the degenerate rules, the recall ceilings and |E| > k count, the
  fragility count, the plural-only BM25 row, the answer figures of D26 and the lose, gain and tie count of D27. Net,
  Tuesday grows by about half a day.
- The owner gains about 1 to 3 hours for the blind re-label and the written match criteria.
- If Tuesday slips, the first cut is D26's figures (3) and (4), then the plural-only BM25 row, each stated in the
  README as not run. No date moves.

### Record notes (13 December 2026)

Written by Claude on 13 December 2026, when the decision register (`docs/DECISIONS.md`) and the plan's
open decisions (plan section 9) were added. No entry above is changed.
- D15 says `pyproject.toml` keeps no runtime dependency. That refers to the statistics route: no
  scipy. The API's own packages (FastAPI, psycopg, pgvector, httpx and uvicorn) are not statistics
  dependencies, and pinning them does not change D15.
- Run D (Q22, C21 and D28) was written on 11 December by a parent session that was not Claude.
  On 13 December Claude re-checked the claims D28 rests on, reading Hugging Face and GitHub API
  metadata with curl (no weights downloaded). They hold. Qwen's models on Hugging Face include no
  Qwen4 embedding or reranker model: the embedding models are Qwen3-Embedding 0.6B, 4B and 8B (June
  2025) and Qwen3-VL-Embedding 2B and 8B (January 2026). The only Qwen4 checkpoints are
  `Qwen/Qwen4-35B-A3B` and its FP8 copy (`image-text-to-text`, created 3 December 2026).
  `Qwen/Qwen4-35B-A3B` has 56,823,261,843 parameters (`qwen4_moe`, Apache-2.0). Its 33 safetensors
  files total 113,646,722,552 bytes, about 5.1 MB less than D28's figure; both round to 113.65 GB.
  The latest TEI release is still v1.10.1 (2 December 2026). The pinned embedding revision `97b0c614`
  is still the model's current revision, Apache-2.0 and not gated. Not re-checked: the GGUF sizes,
  the Hugging Face blog post, the TEI README's model list and the memory figures.
  D28 changes no minimum-version choice.
- D0 lists the parser predicates added on 10 December. A reason was written for building names
  only: direct look-up questions name a building. None was written for the property-type predicate
  or for the bedroom range, minimum and maximum forms.

### Run E decisions (D29 to D32, 13 December 2026)

Written by Claude after reviewing Q23 to Q26 and C22. Run E's sources were five X posts the owner
supplied on 13 December 2026; each post was treated as a lead to its primary sources, not as evidence.

**D29. The three model posts change nothing. Holds.**
- Why: Swift-Qwen4-35B-A3B has the base model's sizes and no embedding or reranking use (Q23). Raising the number of
  active experts applies only to MoE models, and the embedding model is dense (Q23). Unsloth supports fine-tuning this
  embedding model, but the project has no clean training pairs (Q24). D28 stands.
- Note for the record: both the Swift card and the SGLang issue report single runs with no paired test (Q23). That is the practice the `eval-results` skill's pre-run declarations and D15's paired
  test exist to prevent; no plan change follows.
- Strongest contrary: Unsloth's embedding notebook gives a working recipe for this 0.6B model, and a fine-tuned row
  would test domain adaptation. It would need training pairs disjoint from every scored question, alias list and
  stress template, which the project does not have.

**D30. Typo and terse phrasings in the owner's questions. Owner.**
- Why: OpenAI's guide lists typos and short requests as common edge cases (Q25). Zhuang and Zuccon (2021) found that
  typos significantly lower a dense retriever's effectiveness (Q25). Section 3 and D12 ask for numeric, negated and
  transliterated phrasings but not these. BM25 and the rule parser match exact tokens, so a typo can affect each
  configuration differently (Q25, worked reasoning from the code).
- Proposal (plan section 9), recommended option first:
  1. Extra rows: about four to six questions with a typo and four to six terse ones, written on top of the 60 to 80,
     tagged in `notes` (for example `phrasing: typo`), excluded from the two declared paired comparisons and
     reported only as a described subgroup. The primary set, and the power that D17 and D18 rest on, are unchanged.
  2. In the primary set: the same questions counted within section 3's type counts. Up to 12 of 60 questions then
     move both declared comparisons, and the README describes the headline as mixed wording.
  3. Clean questions only, with the README's limits saying so.
  Whichever is chosen is written into the pre-run declarations. Each question keeps an expected set that follows
  the intended meaning; a terse question can have a wider expected set, which the recall definition (D19) handles.
- Strongest contrary: C22's own caveat. The evidence comes from 2021 BERT-based models on MS MARCO, and a handful of
  questions cannot show an effect. The cost is owner time, and the decision is due on Monday 14 December, before the
  questions are written. No code changes.

**D31. A generated typo slice of the owner's questions. Backlog.**
- Why: a controlled robustness test that keeps the owner's set clean and reuses its labels, in the same way the
  stress slice tests wording (Q25, C22, D9).
- Plan change: section 7 adds seeded character-level edits of the frozen questions, keeping their expected IDs,
  kept in its own folder, labelled as generated and reported separately. It needs the owner to extend AGENTS.md's
  stress-slice exception to it.
- Strongest contrary: an edit can change a question's meaning (for example a dropped letter that makes another
  word), so the owner checks the edit rules, and the slice is never pooled with the owner's questions.

**D32. Agent tasks check arguments, keep traces and include negative controls. Backlog.**
- Why: OpenAI's agent-evaluation guide and blog post say to check the tool chosen, the arguments passed and approval
  before each action, from a kept trace, with cases that must not trigger the behaviour (Q26). Section 7 names
  expected tool calls and "zero unapproved writes" but not argument checks, traces or negative controls.
- Plan change: section 7's agent tasks state and check expected arguments, keep each task's trace with its results,
  and include negative controls that must end with no write, such as a request to view a sold or let listing.
- Strongest contrary: vendor guidance, not evidence; and 30 tasks are too few to compare agents statistically. The
  checks still make each failure explainable, which is the stated purpose.

### Run F decisions (D33 to D43, 14 December 2026)

Written by Claude after reviewing Q27 to Q31 and C23 to C25, under the owner's instruction of 13 December 2026 to
research each open decision and decide it in the project's interest, with the project's role as the flagship of the
owner's portfolio at the centre. Where a pre-registered rule did not settle a question, the entry says so.

**D33. The owner hand-writes the recall@k scorer, not the no-match decision. Change (supersedes D7's last rule).**
- Scope: D7's clarification stands. Stale-listing questions keep `NO_MATCH`, count in the no-match metrics only,
  and recall@k is computed over answerable questions.
- Why: AGENTS.md lets the owner hand-write the recall@k scorer or the no-match decision. With the scorer, the owner
  writes the questions, the labels and the instrument that scores them, so the human owns the whole test and the
  AI-built code is the system under test. That is the clearest line a reviewer can check. The scorer is small and
  fully defined (plan section 4), so it fits Monday. The no-match decision needed designing now for the answer step
  and the demo, and Q28 found a rule with no threshold to fit (D35), so hand-writing it would show typing, not
  judgement.
- Spec: file `eval/recall.py`, function `recall_at_k(retrieved: Sequence[str], expected: Collection[str], k: int,
  *, capped: bool) -> float`, with plan section 4's two definitions. It is defined for answerable questions only;
  the runner never calls it for `NO_MATCH`. The owner writes it without AI help. No agent writes, edits or stubs it,
  and agents review it only when asked. The README names the file, the function and the commit.
- Strongest contrary: the no-match decision defines the product's behaviour more than a short formula does. But a
  scorer error would silently corrupt every figure, and the owner's own tests of it are the stronger signal.

**D34. Recall@k: uncapped is primary and capped secondary, with ceilings beside every figure. Decided outside the
pre-registered rule.**
- Rule result: Q27's CHANGE clause needed (a) and (b). (a) is met: ranx, ir_measures, Elasticsearch 8.17 and
  MTEB's main recall are uncapped (source read by Claude). (b) is not met: no source read argues that capped recall
  misleads. The HOLDS clause is not met either, because the tools do not split and TREC 2025 Product uses an
  uncapped denominator. The rule did not cover this case, so this is a judgement.
- Why uncapped: a reviewer can recompute it from the run file with any standard tool, which is the project's
  purpose. Capped recall's advantage, a perfect top 5 scoring 1.0, stays visible through the mean ceiling and the
  |E| > k count printed beside each figure (D19). Capped is reported as secondary and never decides anything. Named
  before any question exists.
- Strongest contrary: C14 and C23. At k = 1 or 3, uncapped scores look low for broad questions, and with identical
  hits the two conventions can disagree on the sign of a paired difference. The ceilings and the secondary row show
  this; the primary is fixed before the run.

**D35. "No match" is decided by predicate verification, with no threshold. Adopt (supersedes D7's threshold rule).**
- Rule result: Q28's ADOPT condition. (a) is met: threshold calibration needs labelled in-domain data (arXiv
  2402.12997; C-RAG assumes exchangeability), which here could only be the scored questions. (b) is met for one
  vendor only (Elasticsearch filter clauses decide matching, and `min_score` is opt-in), so the support is thin.
  CHANGE is not met: no label-free threshold was found.
- Rule: a retrieved listing is verified when it is available and meets every parsed predicate. The answer is "no
  match" when none of the top 5 is verified. With no parsed predicate, every available listing counts as verified,
  and the answer says it could not read a requirement. Built by Claude in `src/answer/no_match.py` under the
  owner's delegation.
- Strongest contrary: C24. The parser becomes the ceiling: a missed requirement gives a false match, a wrong
  predicate a false no-match, and a question with no parsed predicate can never be declined. The runner reports the
  no-match questions with no parsed predicate and the unchecked phrases. The README says the answer figures measure
  retriever plus parser. Recall@k is unaffected.

**D36. In parsed filters, availability ranks instead of filtering. Change (plan section 1).**
- Why: the demo of 14 December showed that when a question asks "is it still available?", filtering sold and let
  listings out left the answer unable to say which listing was let. Now every listing that meets the other
  predicates is returned, available ones first and then sold and let ones, each group ordered by similarity. The
  available matches keep their places ahead of every stale one, so a stale listing can only fill a slot that would
  otherwise hold a lower-ranked or no listing. The answer step still never cites a sold or let listing.
- Recorded before any question exists. Strongest contrary: without "available" in the question, stale matches used
  to compete by similarity and now always rank last, so the parsed arm's ranking changes for those questions. Stale
  listings are never expected answers (plan section 3), so this can only move parsed recall up. It applies the
  answer step's own rule at retrieval, and the plan's text changes with it.

**D37. Labels: route notes, written criteria, no model-drafted labels, and a blind re-label at least a day later.
Holds; KEEP wins a tie.**
- Rule result, gap (Q29a): SHORTEN fires on its second limb, because no source gives an interval rule (Abercrombie
  et al. 2023, checked by Claude). KEEP arguably fires too: Li et al. (2010) and Kiritchenko and Mohammad (2017),
  cited through that review and not read, found self-consistency falling as the interval grew, and the review warns
  against labelling from memory. When both fire, the conservative clause wins, so the gap stays at least 24 hours.
- Protocol: once the set is written, the owner draws 15 to 20 question IDs with a recorded seed and re-labels them
  blind at least 24 hours after labelling them, before the freeze. The actual gap is recorded per question, and
  agreement is reported as an upper bound (C25). If Tuesday cannot fit the gap, the freeze waits; the gap does not
  shrink.
- Pooling (Q29b): not adopted. The condition is not met, because no source shows that pooling does not favour a
  pooled system. At 320 listings the owner can read every listing. The pool-bias evidence is recorded in Q29b.
- Model-drafted labels (Q29c): KEEP. The evidence is cross-domain (Buçinca et al. 2021); no relevance-specific
  evidence was found. Clarified: the owner neither reads a model-suggested candidate list nor uses a model's label.
  The labelling sheet (`src/label_sheet.py`) holds stored fields only.
- Strongest contrary: C25. A day-later re-label can still measure memory. Recording the gap and calling the
  agreement an upper bound is the answer.

**D38. Typo and terse phrasings are extra rows, reported as a described subgroup (D30 option 1). Holds.**
- Rule result: Q30 option 1 holds on both limbs. The effect depends on the system: on MS MARCO typos BM25 fell by 49%
  and dense retrievers by 51 to 58%, and Qwen3-8B by 6 to 12% (arXiv 2604.16576, read by a subagent). A handful of
  rows cannot show an effect: on a worked calculation with an assumed standard deviation of 0.3, detecting a 0.10
  difference at 80% power needs about 71 paired questions. Option 2 is not met (the only e-commerce figure found is
  98% correctly spelled queries, Hanneman et al., ACL 2024, not re-checked). Option 3 is not met.
- Rule: about four to six typo and four to six terse questions on top of the 60 to 80, tagged `phrasing: typo` or
  `phrasing: terse` in `notes`. They are excluded from the declared paired comparisons and reported as a described
  subgroup with no test.

**D39. Embedding amenity linking stays in the backlog. D23 holds.**
- Rule result: Q31 is not met. SANTA (arXiv 2106.09493) and TACLR (arXiv 2501.03835) both set thresholds on
  development data. No calibration-free rule validated on short-phrase closed-set linking was found.
- Related fix (14 December): a phrase joined by "and" or "or" after a trigger word ("with a maid's room and a home
  cinema") was dropped without being logged. It is now logged and named in the answer, as D23 requires.

**D40. The cited-set rule stays the owner's choice; Claude recommends `verified`. Owner.**
- Evidence: the demo (`docs/demo/DEMO.md`). Under `top_k_available`, the bm25 and vector configurations cite
  available listings that fail a stated requirement (enquiry 3: L-0127 and L-0172 under bm25). The answer must then
  hedge: "the closest available listings; n of m meet every requirement I could read". Under `verified`, every
  cited listing meets every parsed requirement. Under `parsed`, the two rules cite the same listings.
- Why the owner decides: D26 made it the owner's choice, and on 13 December the owner asked for a demo, not a
  decision. The runner takes the rule as a required declaration.
- Strongest contrary: `verified` ties citation to the parser (C24): a parser miss removes a correct listing from
  every configuration's citations. D26's figures (3) and (4) report that.

**D41. TEI gate check 5 failed, and the owner decides how the vector rows proceed. Owner.**
- Finding (13 December, `eval/gate/tei_gate.json`): checks 1 to 4 passed. There was no MKL error. The card matrix
  reproduced within 0.0005 of 0.7646, 0.1414, 0.1355 and 0.6000. Repeated calls were identical. Every vector was
  finite with unit norm. The served model and revision matched the pins. Check 5 failed: the title query's top-1
  was wrong for 5 of 10 listings at 1,024 dimensions and 4 of 10 at 256. Each miss returned the right building and
  property type, with a neighbouring bedroom count or the other of sale and rent. A rerun with
  `MKL_ENABLE_INSTRUCTIONS=AVX2`, D21's first fallback, gave identical results (`eval/gate/tei_gate_avx2.json`), so
  the misses are the model's ranking, not the CPU kernels.
- Consequence: under D21 the vector rows are recorded as not run. `parsed` ranks by the same vectors, so it would
  not run either, leaving `bm25` alone and neither declared comparison possible.
- Options for the owner, recommended first:
  1. Re-declare check 5 as a recorded finding before any question exists, and score all four configurations. D21
     designed check 5 to catch gross failure, not small drift. The misses are fine-grained, checks 2 to 4 show the
     serving reproduces the reference, and AVX2 changed nothing. The README discloses the finding with this entry's
     date. It is also direct evidence for the plan's thesis that exact predicates beat geometry on exact attributes
     (Q11).
  2. Keep D21 as written: score `bm25` only, and record the vector rows and `parsed` as not run.
  The owner records the choice in `eval/gate/check5-decision.json` (`decision`: `finding` or `not_run`;
  `decided_by`; `date`). The runner refuses to score until that file exists.
- The demo, the vector cache and the loaded vectors were made under the failed gate. The demo says so.
- Strongest contrary to option 1: changing a gate after it fails is what pre-registration exists to stop. The
  defence is timing and disclosure: no question exists, no figure has been computed, and the change is dated and
  published, so a reviewer can still discount the vector rows.

**D42. TEI runs with `MAX_BATCH_TOKENS=2048`, and one input per batch rests on sequential requests. Change.**
- Why: the Q16 run F addendum. At the default of 16,384, warm-up was killed for memory in the 8 GB Docker VM; 2,048
  fits, and the longest listing text is 383 characters. TEI v1.10.1's CPU backend forces a batch size of 4, so the
  client sends one text per request and waits for each response (`src/embeddings.py`). The loader, the demo and the
  runner never send concurrent requests. Check 3 (identical repeats) passed under these settings.

**D43. Appendix F's graph density uses query nodes. Change (plan section 4, LIMIT-small check).**
- Why: the paper's density paragraph is cut off in its HTML, so the node set cannot be read. The query-node reading
  reproduces Table 2's LIMIT row exactly on the LIMIT-small qrels: density 0.085481 (42,698 of 499,500 query pairs
  share a relevant document) and average strength 28.4653, checked by Claude on 14 December. The document-node
  reading gives 0.966184. Implemented in `eval/metrics.py::appendix_f`.
- Strongest contrary: reproducing one row does not prove the definition. The NQ and Core17 rows were not checked,
  because their data is not downloaded.

Effect on the schedule: on Monday 14 December the owner writes `eval/recall.py`, writes and labels the questions,
and decides D40 and D41. On Tuesday 15 December the owner does the blind re-label at least 24 hours after labelling
(D37). Then the set is checked with `python -m eval.questions` and frozen, the question vectors are embedded
(`python -m eval.run --embed`, TEI only), and the scored run follows with the database only. If the re-label gap
pushes the freeze past Tuesday, the plan's existing slip rule applies.

### Build decision (D44, 14 December 2026)

**D44. The runner computes the detectable difference at the exact answerable count, and the README quotes that
figure. Change (supersedes D18's "the runner does not compute it" and its row-below rule).**
- Why: D18 took the figure from a table because the standard library has no non-central t, and quoted the row
  below an in-between count as a stand-in for computing it. `eval/run.py::detectable_difference_points` now
  computes it with a standard-library non-central t on n - 1 degrees of freedom: two-sided, 80% power, assumed SD
  0.3, and the critical value from `eval.stats.t_ppf`. It reproduces D18's values at n = 44 and n = 60 (14.3665 and
  12.9625; 12.2018 and 11.0311 points). Claude checked these against scipy 1.7.3's `nct` outside the project on
  14 December, and they agree to four decimal places. A figure computed from the committed run at its own n is
  reproducible from the repository, and a table lookup is not needed. The choice depends only on n, not on any
  result, and it is made before any question exists.
- Strongest contrary: quoting the row below is more conservative, because it states a larger detectable
  difference. The gap is small, at most 0.9 points between adjacent rows of D18's table, and the exact figure is the one
  the method gives. The assumed SD is still not measured, and the README says so.
- Effect: `results.json` and `summary.md` carry the exact-n figure at both Holm steps, labelled "computed from an
  assumed SD of 0.3, not measured". The README quotes it from the committed run.