# AI Recommendation & Roadmap Algorithms

PathPilot AI is intentionally **100% transparent, deterministic, and explainable**—making every recommendation easy to audit and explain during a viva or judging Q&A. No external paid LLM API is required or simulated.

## 1. Explainable Weighted Skill-Gap Scoring (`analyzer.py`)

Each career defines required skills $i \in \{1 \dots n\}$ with:
- Importance weight $w_i \in [1, 10]$
- Target proficiency level $t_i \in \{1, 2, 3, 4\}$ (`1=Beginner, 2=Intermediate, 3=Advanced, 4=Expert`)

Given a student's current proficiency $s_i \in \{0, 1, 2, 3, 4\}$:

$$\text{Fulfillment}_i = \min\left(\frac{s_i}{t_i}, 1.0\right)$$

$$\text{Readiness (\%)} = \frac{\sum_{i=1}^{n} w_i \cdot \text{Fulfillment}_i}{\sum_{i=1}^{n} w_i} \times 100$$

Skills are classified strictly:
- **Strong**: $s_i \ge t_i$
- **Weak (Developing)**: $0 < s_i < t_i$
- **Missing**: $s_i = 0$

### Per-Skill Readiness Impact & Priority Ranking
For every incomplete skill, PathPilot AI computes the exact percentage points gained upon mastery:
$$\text{Readiness Gain (\%)}_i = \frac{w_i - (w_i \cdot \text{Fulfillment}_i)}{\sum_{j=1}^{n} w_j} \times 100$$

Missing and Weak skills are ranked for "Recommended Next Skills" using:
$$\text{Priority Score}_i = w_i \cdot \frac{t_i - s_i}{t_i} \cdot \begin{cases} 1.25\text{–}1.30 & \text{if all prerequisites met} \\ 0.75\text{–}0.80 & \text{otherwise} \end{cases}$$

### Supplementary Scikit-learn Profile Similarity
Using `sklearn.feature_extraction.text.TfidfVectorizer` and `cosine_similarity`, PathPilot AI compares the student's weighted skill-token vector against all 7 career profiles to surface transferable career-fit percentages alongside the primary weighted readiness score.

## 2. Dependency-Aware Roadmap Generation (`roadmap_generator.py`)

1. **Topological Prerequisite Ordering**: Uses **Kahn's Algorithm** backed by a priority min-heap keyed by `(phase_order, -weight, slug)`. Prerequisites (e.g., `Python` $\rightarrow$ `NumPy & Pandas` $\rightarrow$ `Machine Learning` $\rightarrow$ `Deep Learning`) are guaranteed to precede dependent topics.
2. **Adaptive Daily Session Chunking**:
   - Computes remaining hours per skill proportional to $(t_i - s_i)/t_i \times \text{base\_hours}$, scaled to the student's weekly study budget (`daily_hours * 6 days/week * timeline_weeks`).
   - Splits multi-hour modules into realistic daily sessions bounded by `session_cap = max(daily_hours * 1.25, 1.5)` (`chunks = min(6, max(2, ceil(est / session_cap)))`), preventing a 1 hr/day student from receiving oversized single-day tasks.
3. **Transparent Schedule Feasibility (`pace_note`)**:
   - Reports whether the student's `daily_hours * timeline_weeks` represents a **Balanced pace**, **Comfortable pace** (with buffer weeks for capstone projects and mock interviews), or **Compressed pace** (advising focus on High-priority core skills).
4. **Learning Style Adaptation**: Tailors task descriptions to `hands-on`, `visual`, `reading`, or `structured` preferences.

## 3. Local PDF Resume Skill Extraction (`resume_parser.py`)

1. Validates `.pdf` extension, MIME type, 5 MB limit, and `%PDF` file signature.
2. Extracts text strictly in memory via `pdfplumber` (`io.BytesIO` — never persisted to disk).
3. Matches canonical skill names and curated aliases via word-boundary regexes (`(?<![a-z0-9])alias(?![a-z0-9])`).
4. Infers conservative proficiency context and computes Scikit-learn TF-IDF cosine similarity against the target career requirements.
