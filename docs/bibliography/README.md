# What the two searches found

[Open the row audit](audit.tsv). Workbook rows refer to Papers and Datasets in Forma_Research_Bibliography.xlsx. Earlier rows refer to the [trainability screen](../trainability/screen.tsv). Search by source ID or filter by screen in Sources. Existing model uses are retained. A screen tag records provenance only.

## Identity and scope

All 413 paper titles matched after removing markup, punctuation, case and accent differences at the supplied PMID. Supplied DOI strings and publication years agreed with Europe PMC MED records. Seven supplied PMC identifiers missing from those records were independently matched by the NCBI ID converter. Three were marked non-live by NCBI at lookup. All 41 dataset titles and years matched the DataCite records at their supplied DOIs. A registered DOI establishes identity only. Three records lacked descriptions. Rights fields are metadata, not a clearance decision.

The audit combines machine checks on Europe PMC abstracts, DataCite metadata, and the earlier 98 JATS records. Abstract signals are literal terms for triage. Delayed includes hour markers or day phrases. Strength includes force, torque and maximal contraction terms. Co-occurrence may describe different tests, protocols or background text. Missing signals do not exclude an outcome. Earlier paper identifiers are extracted from the cached article XML. Candidate links are from the prior search. No claim of full-text review of every study, dataset file validation or independent replication follows from this screen.

## Challenges to the leading candidates

- [Vieira et al.](https://pubmed.ncbi.nlm.nih.gov/42374131/) compared failure and non-failure using different loads in trained men. The abstract's design and protocol description shows why differences cannot isolate failure alone. Soreness and blood markers cannot supply a maximal strength label.
- [Bench volume study](https://pubmed.ncbi.nlm.nih.gov/41745678/) reports dynamic strength tests at baseline and 24 and 48 hours in moderately trained men in the abstract Methods. Check the test variable and individual paired observations. Individualized rests between repetitions constrain transfer. [The volume deposit](https://doi.org/10.17632/f9fs3smtcb.1) needs cohort linkage before it could be a separate test.
- [Repeated bench sets](https://pubmed.ncbi.nlm.nih.gov/40845234/) targets bar velocity within a session in trained men according to the abstract. A preliminary maximum test does not make it a between-day strength study.
- [Fitness-fatigue analysis](https://pubmed.ncbi.nlm.nih.gov/39881202/) raises identifiability concerns in its abstract. Compare held-out predictions against simpler models before interpreting fitted latent states.
- [Velocity loss](https://doi.org/10.5281/zenodo.6801210) includes a version already linked in Forma. [Length and force loss](https://doi.org/10.5281/zenodo.25009040) contains review extracts according to its description. Check cohort duplication and file-specific terms before any reuse.

The graph uses NIH iCite for directed citations, links in project documents for project edges and topic membership for navigation. Missing citation records can leave a paper with just its topic. Edges convey neither agreement nor independent replication. No numerical study result was extracted for fitting in this audit.

## Checking the workbook claims

[Signal check](signals.tsv) compares the workbook tags to abstract terms using [explicit patterns](../../experiments/bibliography.py). All 52 positive and 361 negative supplement flags agreed with Europe PMC at lookup. An indexed supplement may contain no individual data. The 410 supplied paper DOIs matched. Three paper entries had no DOI to compare.

Three papers had tags without a corresponding term in the abstract screen. In [circuit training](https://pubmed.ncbi.nlm.nih.gov/41710093/) the title uses strength as a training description. In [half squats](https://pubmed.ncbi.nlm.nih.gov/41668151/) it describes participants and the abstract Methods focuses on repetitions and volume. Neither title demonstrates paired maximal strength measurements. The [supplement trial](https://pubmed.ncbi.nlm.nih.gov/33759701/) names perceived exertion in the title. This supports topic relevance but gives no direct RIR calibration. The remaining tag matches establish vocabulary only. A match can describe a baseline, comparator or discussion.

[Deposit check](deposits.tsv) compares repository URLs and records explicit version relationships. Of four differing URLs, 3253731 uses a different Zenodo path for the same ID. The other three workbook links point to versions 6801211, 22184533 and 19947401 listed under the corresponding concept DOIs. Freeze a specific file version and checksum before analysis. The catalogue links to the DOI record and preserves those three workbook version links separately.
