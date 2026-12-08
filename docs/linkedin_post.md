# LinkedIn post — draft (FR, then EN)

---

**FR**

J'ai caché le nom de l'entreprise, les dirigeants, les dates et les sites web dans 20 transcriptions de conférences de résultats. Une IA a quand même retrouvé la bonne entreprise 19 fois sur 20.

C'est l'un des résultats de mon deuxième projet de portfolio : une étude sur le ton des dirigeants pendant les conférences de résultats du S&P 500 (2010–2024), et son lien avec la réaction de l'action.

Ce que j'ai fait :
• 25 847 conférences nettoyées ; Python compte les mots d'hésitation (« incertain », « vents contraires », « trop tôt pour… ») dans les réponses des dirigeants.
• Règles de test écrites et enregistrées dans Git avant de calculer le moindre rendement.
• Une IA a lu 200 conférences anonymisées ; chaque citation a été vérifiée mot pour mot par Python.

Ce que montrent les données (22 974 conférences avec prix) :
1. Plus d'hésitation → réaction un peu plus faible le jour même : −0,55 point de % entre le quintile le plus hésitant et le moins hésitant. Réel, mais petit.
2. Sur les 20 jours suivants, pas d'effet fiable : le lien ne passe pas le seuil fixé à l'avance (p = 0,027 > 0,0167).
3. Le score de « confiance » de l'IA suit la réaction du jour (ρ = 0,18) — mais comme l'IA reconnaît les entreprises malgré l'anonymisation, ce résultat peut venir de sa mémoire. Je le présente donc avec prudence.

Ce que je retiens : une analyse « à l'aveugle » par IA ne l'est pas forcément. Il faut le tester avant de croire un résultat.

Code, méthode et limites : https://github.com/Aiz-commits/earnings-call-tone-analyzer
Application interactive : https://earnings-call-tone.streamlit.app

Recherche et apprentissage uniquement — pas un conseil en investissement.

#FinTech #DataAnalytics #IA #Finance #Python

---

**EN**

I hid the company name, executives, dates and websites in 20 earnings-call transcripts. An AI still named the right company 19 times out of 20.

That's one finding from my second portfolio project: a study of management tone on S&P 500 earnings calls (2010–2024) and how the stock reacted.

What I did:
• Cleaned 25,847 calls; Python counts hedge words ("uncertain", "headwinds", "too early to…") in management's answers.
• Wrote the test rules and committed them to Git before computing a single return.
• Had an AI read 200 anonymised calls; Python checked every quote word for word.

What the data shows (22,974 calls with prices):
1. More hedging → a slightly weaker reaction on the day: −0.55 percentage points between the most- and least-hedging fifths. Real, but small.
2. Over the next 20 trading days, no reliable effect: the link misses the threshold I fixed in advance (p = 0.027 > 0.0167).
3. The AI's "confidence" score tracks the reaction day (ρ = 0.18) — but because the AI recognises companies despite anonymisation, that result may come from its memory. So I report it with a warning.

My takeaway: "blind" AI analysis isn't automatically blind. Test it before trusting the result.

Code, method and limits: https://github.com/Aiz-commits/earnings-call-tone-analyzer
Interactive app: https://earnings-call-tone.streamlit.app

Research and learning only — not investment advice.

#FinTech #DataAnalytics #AI #Finance #Python
