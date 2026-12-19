# AI writing and the CV's form: what is published, and where AI writing reads well

This essay sets public web sources, read on 18 December 2026, beside the study in this folder. Each claim carries a number pointing to the source list at the end, which gives the source's kind, date and URL. A sentence that begins "My reading" is my inference, not a source's finding.

Three terms recur. A base model only continues text. Instruction tuning, which includes reinforcement learning from human feedback (RLHF), turns it into a chat assistant. Fine-tuning is further training on a chosen body of text.

## Findings

1. I found no published description of the study's fault. Public write-ups of AI-written CVs name stock verbs, em dashes, generic claims and a uniform rhythm [10][11]. A recruiter writing from one résumé builder's data describes AI-written bullets as landing between 14 and 18 words, inside the genre's length [10]. Most of the products, and the one academic pipeline I found, have the model write or rewrite one section or bullet at a time inside a fixed structure [1][2][3]. None tests what the study tested: a writer drafting a whole CV from a file of facts.
2. Research on register points the same way as the study. Instruction-tuned models keep a dense, noun-heavy style across genres, even when asked to continue a human text in that text's style, which the authors call "genre misalignment" [13]. In RLHF, the reward rises mainly with length [20]. A commercial clinical-note scribe wrote notes rated less succinct than physicians' [22].
3. An example in the prompt teaches style poorly, and fine-tuning is the route with a measured effect. Twenty excerpts of an author and a description of the author's style left expert readers strongly preferring the human writer [19]. Fine-tuning on the author's works reversed that preference [19]. I found no source that tests this on CVs.
4. Where AI writing is reported to read well, the pipeline divides the work. Structure is fixed before prose, one small unit is written at a time, a separate pass rewrites, samples come from the same speaker, and a person edits last [24][25][29][30]. For YouTube scripts, only practitioners and vendors describe these steps, and I found no measurement of their effect.
5. A language-model reader does not stand in for a genre's human reader. LLM judges of fiction did not agree with expert judges [17]. LLM screeners prefer résumés they wrote themselves, with a self-preference of 67 to 82 per cent depending on the model [7]. This fits the study's finding that sentence-level flags did not track the genre fault.

## Résumé tools keep the form by giving the model a slot

The one academic résumé pipeline I found is ResumeFlow, a demonstration paper at SIGIR 2024 [1]. It asks GPT-4 or Gemini for JSON, regenerates each section with its own prompt, and renders the result through LaTeX templates [1]. Its only style rules are the active voice and proofreading, with none on bullet length or pronouns [1]. Its metrics compare the output with the advertisement and with the user's earlier résumé, by word overlap and embedding similarity, and the paper reports no results from them [1].

A 2026 conference paper fine-tuned Llama and Gemma models to improve résumé bullets [5]. It scored them only by automatic metrics, BLEU, ROUGE, METEOR and perplexity, and no person read them for quality or form [5].

The rest of the academic work on AI résumés measures bias and hiring, not form. A 2024 preprint found that GPT-written résumés changed with the name in the request [6]. LLM screeners favour résumés they generated themselves [7]. In a field experiment with nearly half a million jobseekers, algorithmic writing assistance raised hires by 8 per cent and left résumés with fewer errors [8]. That paper was first posted in January 2023, so its tool predates current chat models. A 2025 preprint finds that AI-written cover letters weaken the signal a tailored letter used to send [9]. I found no benchmark for résumé generation. I found no study that measures the form of AI-written CVs.

Most products I could document give the model one line at a time. Rezi writes one bullet per request from a job title, an experience level and a few skills [3]. Its guide states no limit on length or pronouns [3]. Kickresume says its writer runs on GPT-4.1, "fine-tuned specifically for resume writing" and "trained on thousands of successful resumes, job ads, and recruiter feedback" [4]. That is a vendor claim with no published method. Kickresume is also the exception: it generates a whole first draft from a name and a job title [4]. Resume Matcher, an open-source tool with about 30,000 GitHub stars, stores the résumé as JSON in which each bullet has its own address [2]. A critique pass lists the lines that break a rubric [2]. A rewrite pass then rewrites only those lines [2]. The rubric says: "One idea per bullet, at most about 35 words. No first-person pronouns ("I", "my")." [2] The rewrite must keep each entry's bullet count, and a list of phrases the tool calls AI-sounding is screened out [2]. I found no evaluation of what these October 2026 prompts produce.

Of the mechanisms asked about, I found templates, slot filling, JSON output, a post-editing loop and a numeric length rule [1][2][3]. I found fine-tuning in one paper and one vendor claim [4][5]. I found nothing on constrained decoding beyond JSON output. I found no documented bank of example CVs.

In public, the form problem appears only as tells of vocabulary and rhythm. A recruiter at Simplify, using that builder's data, reports that the share of first-role descriptions holding an em dash rose from 0.0 per cent in 2023 to 2.7 per cent in 2026 [10]. Descriptions holding one of five stock verbs, such as "spearheaded", rose from 32.2 to 52.0 per cent between 2023 and 2025 [10]. The same writer says that in AI-written CVs "every bullet lands between 14 and 18 words, on the same grammatical skeleton" [10]. The writer calls the figures directional, and the data include the builder's own AI feature [10]. Enhancv's list of signs names a repetitive formula, "walls of text", em dashes and random bold type [11]. Neither source names the first person, the third person or bullets of several sentences [10][11].

On human practice, of 23,191 résumé summaries on Simplify, 37 per cent use "I", "my" or "me", and fewer than 1 per cent the third person [12]. I found no description of AI CVs written in the first or third person, or in bullets of several sentences. That is an absence of description, not evidence that the fault is rare.

My reading: most products avoid the study's fault by construction, because the user picks the slot and the model fills one line. The study's writers had a CV and no slots.

## Instruction tuning narrows the styles a model writes

Reinhart and colleagues split human texts from six genres, among them academic prose, news, fiction and scripts [13]. They asked models to continue each text "in the same style, tone, and diction" [13]. Instruction-tuned models used present participial clauses at two to five times the human rate, and nominalisations at 1.5 to 2 times [13]. The base Llama 3 models used these features at rates similar to human texts [13]. The authors suggest that instruction tuning "limits their ability to mimic other writing styles leading to, in some cases, genre misalignment" [13]. A 2025 preprint finds that ChatGPT does adapt to register, but with "more limited variation" than people show [14]. A 2026 journal article, which I read in abstract only, found ChatGPT's textbook prose drifting toward the register of journal articles [15].

My reading: a trailing participial clause ("…, cutting costs by a third") lengthens a sentence, and the study's long bullets fit that pattern. No source measures it in CV bullets.

Length has its own pressure. In a study of RLHF, most of the reward gain came from longer answers [20]. A reward for length alone reproduced most of the improvement [20]. In a blinded comparison of 97 outpatient visits, physicians' notes scored 4.40 out of 5 for succinctness and an AI scribe's notes 3.72 [22]. The authors attribute the succinctness gap to "the tendency of the LLM to be more verbose" [22]. All the authors have commercial ties to the vendor [22]. A clinical note, like a CV, is a compressed genre. That scribe used several steps and fine-tuned models, and the verbosity remained [22].

What I found does not settle which genres AI writes well. Imitating a person's style works passably in news and email, and poorly in blogs and forums [16]. Expert writers found that LLM stories passed three to ten times fewer of fourteen tests of creative writing than professional stories [17]. Overall clinical-note quality was close to physicians', 4.20 against 4.25 [22]. The reader matters: where expert readers preferred a human author's prose, lay readers rated the prompted AI text higher [19]. I found no verified ranking of genres by the quality of AI writing. My reading: the evidence fits "AI writes well where its house style is near the genre's style" better than "AI writes only a few genres well".

Examples transfer style poorly. Chakrabarty, Ginsburg and Dhillon gave three frontier models 20 excerpts of an author and a description of that author's style [19]. Expert readers preferred the human writer's passage, at odds ratios of 0.16 for fidelity and 0.13 for quality [19]. An odds ratio below 1 favours the human. After a model was fine-tuned on each author's complete works, the same readers preferred the AI text, at 8.16 and 1.87 [19]. In classification tasks, by contrast, demonstrations do teach format [23]. There, their benefit comes from showing the label space, the kind of input and the format, more than from correct answers [23]. My reading: the evidence that examples teach form comes from short outputs, and the evidence that they fail comes from long-form style. A CV is long-form.

Editing has been studied at the level of the sentence. Professional writers edited 1,057 LLM paragraphs and sorted the faults into seven categories, among them clichés, unnecessary exposition and purple prose [18]. Expert readers preferred writer-edited text to LLM-edited text, and LLM-edited text to unedited [18].

I found nothing on language models and registers that leave the subject out, such as diaries, notes or CV bullets. I found nothing on models putting the third person in place of the first.

## Pipelines that read well divide the work and end with a person

For YouTube scripts, the evidence is practitioners describing their own workflows. One vendor's blog splits scripting into three jobs [24]. First, the model organises a five-minute spoken brain dump by the creator [24]. Next, it proposes a skeleton in bullets: hook options, a section order chosen for retention, the likely drop-off point, and questions raised early and answered later [24]. No full paragraph is written until that structure is settled [24]. Last, it drafts one section per request, with two or three of the creator's past transcripts as the reference for sentence length, openings and recurring phrases [24]. The creator does the last fifth of the work by hand [24].

A developer's post has one model draft the structure and a second, primed on the creator's transcripts, rewrite for voice [25]. It leaves gaps for the creator's own lines [25]. It reads the script back through text-to-speech to catch lines that sound wrong [25]. A review of the Subscribr tool says its voice profile comes from the creator's transcripts, and reports only the reviewer's impression [26]. The time savings and view-duration figures in these sources have no method behind them [24][25]. I found no controlled study of AI-assisted YouTube scripts.

YouTube's own policy points the other way. It clarified its rule on mass-produced videos in July 2025 and extended it in July 2026 [27][28]. The 2026 text withholds monetisation from content that "looks like it's made with a template" [28]. My reading: much AI script output fails, and the scripts the owner has noticed have passed a creator's edit and an audience's selection.

Podcasts show the same structure with clearer documentation. Steven Johnson of the NotebookLM team described its scripts, in a podcast interview reported by Descript, as an outline that is revised, then a script, a critique, and an edit made from the critique [29]. Meta's open recipe, NotebookLlama, has a 70-billion-parameter model write the transcript and an 8-billion-parameter model rewrite it under a separate instruction [30]. That instruction carries the limits of the text-to-speech models, such as which speaker may say "umm" [30]. A TechCrunch reviewer judged NotebookLlama's output well below NotebookLM's, chiefly in the voices [31].

Other fields add two points. Dramatron builds a screenplay in stages, from title to characters, beats and dialogue, because models "lack long-range semantic coherence" [32]. Fifteen theatre and film professionals tried it, with mixed reactions [32]. Template-based news keeps its form without reading well. A meta-analysis of twelve studies found no difference in credibility and "a huge advantage for human-written news with respect to readability" [33].

Across these, the documented mechanisms are six:
- structure fixed before prose [24][29][32];
- one small unit per generation [24];
- a rewrite pass with its own instruction [25][29][30];
- samples of the same speaker's voice [24][25][26];
- a check against the medium, such as speech synthesis [25][30];
- a human edit [24][25].

The NotebookLlama recipe uses a smaller model for the rewrite, chosen by trial, with no claim that smaller is better [30]. I found no evidence that fine-tuned or smaller models are behind the YouTube scripts that read well.

## What the evidence says about the study's fault

Three findings from other settings bear on the long bullets: a training reward that rises with length [20], a house style of participial clauses and nominalisations [13], and verbosity that survived a multi-step pipeline [22]. The tools that keep bullets short make the bullet the unit of generation inside a schema, and one states a numeric limit [1][2][3]. I found no measurement of whether that is what keeps them short. The recruiter's 14-to-18-word observation, from one builder, is consistent with it [10]. Models follow short length instructions reasonably well [21].

On voice, one open-source tool names the first person in its rubric [2]. The study's own notes record that naming the first person removed it and left the rest of the cluster. I found nothing on the third person replacing the first.

On the example, the literature agrees with the study [13][19]. Fine-tuning on the target corpus is the mechanism with a measured effect, in fiction [19]. Résumé fine-tuning exists, but I found no evaluation of it by human readers [4][5]. Base models sit closer to human feature rates, but I found no test of them on CVs [13].

On the sentence-level reader, the literature supports the study's result [7][17]. My reading: the published editing taxonomy works at the level of the sentence, so an edit made to it addresses bad writing, not the genre's form [18].

Two mechanisms from the YouTube pipelines meet a different fault. A retention outline fixes the order of sections. The study's fault lies inside the bullets, on a CV whose sections already follow the convention. The voice samples in those pipelines are the same speaker's past work in the same genre. The study gave the writer another person's CV. I found no evidence on whether that difference matters for form. My reading: the owner's comparison sets a finished, edited and selected script against a first draft, and the study measured first drafts.

## Sources

1. Zinjad, Bhattacharjee et al., "ResumeFlow: An LLM-facilitated Pipeline for Personalized Resume Generation and Refinement". Peer-reviewed demonstration paper, SIGIR 2024; arXiv v2, 8 May 2024. https://arxiv.org/abs/2402.06221
2. Resume Matcher, prompt files `writing.py` and `refinement.py`. Open-source code, commit of 21 October 2026. https://github.com/srbhr/resume-matcher/blob/main/apps/backend/app/prompts/writing.py and https://github.com/srbhr/resume-matcher/blob/main/apps/backend/app/prompts/refinement.py
3. Rezi, "AI Bullet Points" user guide. Vendor page, 16 July 2026. https://www.rezi.ai/rezi-docs/ai-bullet-point-writer-explained
4. Kickresume, "AI Resume Writer". Vendor page, undated. https://www.kickresume.com/en/ai-resume-writer
5. Gupta, Kale et al., "Resume Bullet Point Enhancement: A Multi-Model Fine-Tuning Comparative Study". Peer-reviewed conference paper, IEEE BigDataService 2026, 24 August 2026. https://scholarworks.sjsu.edu/faculty_rsca/7508
6. Armstrong, Liu, MacNeil, Metaxa, "The Silicon Ceiling: Auditing GPT's Race and Gender Biases in Hiring". Preprint, May 2024, revised November 2024. https://arxiv.org/abs/2405.04412
7. Xu, Li, Jiang, "AI Self-preferencing in Algorithmic Hiring: Empirical Evidence and Insights". Preprint, non-archival at EAAMO and AIES 2025; v1 30 August 2025, v4 6 June 2026. https://arxiv.org/abs/2509.00462
8. Wiles, Munyikwa, Horton, "Algorithmic Writing Assistance on Jobseekers' Resumes Increases Hires". Peer-reviewed, Management Science 71(12), 2025; NBER working paper 30886, 2023. https://www.nber.org/papers/w30886
9. Galdin, Silbert, "Making Talk Cheap: Generative AI and Labor Market Signaling". Preprint, November 2025. https://arxiv.org/abs/2511.08785
10. Simplify, "Can Recruiters Tell If AI Wrote Your Resume?". Vendor blog with the builder's own data, 2 August 2026. https://simplify.jobs/blog/can-recruiters-tell-if-ai-wrote-your-resume
11. Enhancv, "Signs of an AI-generated resume". Vendor blog, 2 April 2026. https://enhancv.com/blog/signs-of-ai-generated-resume/
12. Simplify, "Should a Resume Summary Be in First Person? We Checked 23,000 Resumes". Vendor blog with the builder's own data, 31 July 2026. https://simplify.jobs/blog/should-a-resume-summary-be-in-first-person
13. Reinhart et al., "Do LLMs write like humans? Variation in grammatical and rhetorical styles". Peer-reviewed, PNAS 122(8), 25 February 2025. https://www.pnas.org/doi/10.1073/pnas.2422455122 (preprint https://arxiv.org/abs/2410.16107)
14. Dentella, Huang, Mansi, Grieve, Leivada, "ChatGPT-generated texts show authorship traits that identify them as non-human". Preprint, 22 August 2025. https://arxiv.org/abs/2508.16385
15. "Register alignment of ChatGPT-generated academic texts". Peer-reviewed journal article, April 2026; abstract only, as listed by Northern Arizona University. https://experts.nau.edu/en/publications/register-alignment-of-chatgpt-generated-academic-texts/
16. Wang, Tripto, Park, Li, Zhou, "Catch Me If You Can? Not Yet: LLMs Still Struggle to Imitate the Implicit Writing Styles of Everyday Authors". Peer-reviewed, Findings of EMNLP 2025; arXiv 18 September 2025. https://arxiv.org/abs/2509.14543
17. Chakrabarty, Laban, Agarwal, Muresan, Wu, "Art or Artifice? Large Language Models and the False Promise of Creativity". Peer-reviewed, CHI 2024. https://arxiv.org/abs/2309.14556
18. Chakrabarty, Laban, Wu, "Can AI writing be salvaged? Mitigating Idiosyncrasies and Improving Human-AI Alignment in the Writing Process through Edits". Peer-reviewed, CHI 2025; arXiv September 2024. https://arxiv.org/abs/2409.14509
19. Chakrabarty, Ginsburg, Dhillon, "Readers Prefer Outputs of AI Trained on Copyrighted Books over Expert Human Writers". Preprint, preregistered; v4 17 March 2026. https://arxiv.org/abs/2510.13939
20. Singhal, Goyal, Xu, Durrett, "A Long Way to Go: Investigating Length Correlations in RLHF". Peer-reviewed, COLM 2024. https://arxiv.org/abs/2310.03716
21. Zhang, Zhou, Wang et al., "LIFEBench: Evaluating Length Instruction Following in Large Language Models". Benchmark, NeurIPS 2025 Datasets and Benchmarks track. https://arxiv.org/abs/2505.16234
22. Palm et al., "Assessing the quality of AI-generated clinical notes: validated evaluation of a large language model ambient scribe". Peer-reviewed, Frontiers in Artificial Intelligence 8, 22 October 2025; authors tied to the vendor. https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1691499/full
23. Min et al., "Rethinking the Role of Demonstrations: What Makes In-Context Learning Work?". Peer-reviewed, EMNLP 2022. https://arxiv.org/abs/2202.12837
24. Petrovics, "Write YouTube Scripts in 2 Hours With This 3-Step AI Workflow". Vendor blog, practitioner write-up, 18 June 2026. https://videotoblog.ai/blog/3-step-ai-youtube-script-workflow
25. "AI Video Scripts That Actually Convert: The Workflow Top Creators Use". Practitioner post on DEV Community, 17 May, year not shown. https://dev.to/binky_6ad02e76335bf0ce709/ai-video-scripts-that-actually-convert-the-workflow-top-creators-use-5514
26. Antony, "Subscribr review". Third-party review, 12 June 2026, updated 25 August 2026. https://zplatform.ai/guides/subscribr-review/
27. TechCrunch, "YouTube prepares crackdown on 'mass-produced' and 'repetitive' videos as concern over AI slop grows". News, 9 July 2025. https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows
28. Hale, "YouTube inauthentic content monetization policy update". News, Tubefilter, 13 July 2026. https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
29. Brownell, "Notebook LM: turn documents into your own podcasts". Vendor blog reporting an interview on the Hard Fork podcast, updated 29 July 2026. https://descript.com/blog/article/testing-notebook-for-podcasters
30. Meta, NotebookLlama recipe (README and Step-3 rewriter notebook). Code repository, October 2024. https://github.com/meta-llama/llama-cookbook/tree/main/end-to-end-use-cases/NotebookLlama
31. Wiggers, "Meta releases an open version of Google's podcast generator". News, TechCrunch, 27 October 2024. https://techcrunch.com/2024/10/27/meta-releases-an-open-version-of-googles-podcast-generator
32. Mirowski, Mathewson, Pittman, Evans, "Co-Writing Screenplays and Theatre Scripts with Language Models: An Evaluation by Industry Professionals". Preprint, 29 September 2022. https://arxiv.org/abs/2209.14958
33. Graefe, Bohlken, "Automated Journalism: A Meta-Analysis of Readers' Perceptions of Human-Written in Comparison to Automated News". Peer-reviewed, Media and Communication 8(3), 10 July 2020. https://doi.org/10.17645/mac.v8i3.3019
