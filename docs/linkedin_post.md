# LinkedIn post — EN = the post, FR = first comment (LinkedIn comments max 1,250 characters)

---

**EN (post)**

When a CEO sounds unsure, does the stock go down? I tested it on 25,847 earnings calls.

Quick context: every quarter, big companies hold an "earnings call". The bosses present the results, then analysts ask them tough questions. Investors listen to every word: do they sound confident… or nervous?

What I did:
• Collected 25,847 calls from S&P 500 companies (2010–2024).
• Wrote Python code that counts "nervous words" like "uncertain", "headwinds" or "too early to tell".
• Locked my test rules in Git before looking at any stock price, so I couldn't bend them after seeing the results.
• Checked how each stock moved compared with the market.

What I found:
1. Nervous bosses = a slightly worse day for the stock. The most "nervous" calls did about 0.55 percentage points worse than the most confident ones. Real, but small.
2. After that first day: no reliable effect over the next 20 days.
3. The part that surprised me most: I asked an AI to read 200 calls with the company name, people and dates hidden. It still guessed the right company 19 times out of 20! So when an AI "reads" a call, it may partly be remembering what happened next.

My lesson: hiding names doesn't make an AI blind. Before trusting AI with financial data, check whether it already knows the answer.

Try the app: https://earnings-call-tone.streamlit.app
See the code: https://github.com/Aiz-commits/earnings-call-tone-analyzer

A student learning project, not investment advice. I'd love feedback from people in finance and data.

#FinTech #DataAnalytics #AI #Finance #Python

---

**FR (first comment)**

Version française en bref : Quand un PDG a l'air hésitant, est-ce que l'action baisse ? J'ai analysé 25 847 conférences de résultats du S&P 500 (2010–2024). Python compte les « mots nerveux » des dirigeants (« incertain », « vents contraires »…), et j'ai fixé mes règles de test dans Git avant de voir le moindre résultat.
1. Le jour même : des dirigeants plus nerveux = une journée un peu moins bonne pour l'action (environ −0,55 point de %). Réel, mais petit.
2. Sur les 20 jours suivants : pas d'effet fiable.
3. La surprise : une IA a reconnu la bonne entreprise 19 fois sur 20, même avec les noms cachés. Cacher les noms ne rend pas une IA « aveugle ».
Projet d'apprentissage d'étudiant, pas un conseil en investissement.
