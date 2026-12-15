# LinkedIn post (copy and paste)

📦 Just finished a supply chain analysis project in my Data Analytics internship, and it was a good reminder that the process matters more than the tools.

I followed the same five steps from question to decision:

1️⃣ Ask: Which suppliers and shipping lanes cause late or short deliveries? Success metric: OTIF (On Time In Full) of 95% or higher.
2️⃣ Prepare: Pulled together 1,500+ purchase orders across 5 suppliers, 4 regions and 3 ship modes.
3️⃣ Process: Cleaned the data. I removed 45 duplicates, fixed inconsistent supplier names, and dropped open orders and impossible dates. Rows with a missing delivered quantity were excluded rather than guessed.
4️⃣ Analyse: Overall OTIF was 74% against the 95% target. Two suppliers were far behind (59% and 64%), and rail shipments into one region were late 32% of the time versus about 18% elsewhere.
5️⃣ Share and Act: Recommended improvement plans for the two weakest suppliers, a fix for the problem lane, and a weekly OTIF dashboard.

💡 My biggest takeaway: even if the two weakest suppliers caught up to the rest, OTIF would only reach about 81%. Hitting 95% needs improvement everywhere, which is a very different conversation with stakeholders than "fix the two bad suppliers".

⚠️ Honest note: this was a practice project on a synthetic dataset, and the delay cost uses an assumed rate. Next time I would use real data, agree the cost assumptions with Finance first, and test whether the lane gap holds up statistically.

Built with Python (pandas, matplotlib). Happy to hear how you approach OTIF analysis in your own work!

#DataAnalytics #SupplyChain #Python #Pandas #DataVisualization #Logistics #OTIF #LearningInPublic #Internship

---

# Description (for the "Featured" section, project entry, or image caption)

**Supply Chain Analysis: from question to decision**
A Python analysis of 1,500+ purchase orders (synthetic practice data) following the Ask, Prepare, Process, Analyse, Share and Act process. Measures on-time-in-full (OTIF) delivery performance by supplier, region and ship mode, quantifies the cost of delays under a stated assumption, and ends with prioritised recommendations. Includes the full cleaning log, reproducible code and three charts.

**Skills shown:** data cleaning, KPI design, exploratory analysis, data visualisation, stakeholder-ready recommendations, documenting assumptions.

# Suggested images to attach

1. `charts/1_otif_by_supplier.png` (best first image)
2. `charts/2_late_rate_mode_region.png`
3. `charts/3_delay_cost_pareto.png`
