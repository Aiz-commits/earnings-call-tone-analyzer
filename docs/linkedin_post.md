# LinkedIn post — draft (EN = the post, FR = first comment)

---

**EN**

When a CEO sounds unsure, does the stock go down? That's the question behind my second portfolio project.

Quick context: every quarter, big companies hold an "earnings call". The CEO and CFO present the results, then answer analysts' questions. Investors listen closely: does management sound confident… or not?

What I did:
• Took 25,847 calls from S&P 500 companies (2010–2024).
• Wrote Python code that counts the "hedge words" managers use when they're unsure: "uncertain", "headwinds", "too early to tell"…
• Before looking at a single stock price, I wrote down my test rules and saved them in Git (a timestamped record). So I couldn't change them after seeing the results.
• Compared each call with how the stock moved against the S&P 500.

What I found:
1. On the day of the call, more hedging = a slightly worse reaction. The most "unsure" calls did about 0.55 percentage points worse than the most confident ones. Real, but small.
2. Over the next 20 days: no reliable effect. The link was too weak to pass the bar I had set in advance.
3. The surprise: I also had an AI read 200 calls with the company name, people, dates and websites hidden. It still guessed the right company 19 times out of 20, just from what the business does. So when its "confidence score" lines up with the stock move, it may partly be remembering what happened.

My lesson: hiding names doesn't make an AI "blind". If you use AI to analyse companies, first check whether it already knows the answer.

The code: https://github.com/Aiz-commits/earnings-call-tone-analyzer
The app to explore the results: https://earnings-call-tone.streamlit.app

A learning project, not investment advice. Feedback is welcome, especially from people in finance and data.

#FinTech #DataAnalytics #AI #Finance #Python

---

**FR**

Quand un PDG a l'air hésitant, est-ce que l'action baisse ? C'est la question de mon deuxième projet de portfolio.

Petit contexte : chaque trimestre, les grandes entreprises organisent une « conférence de résultats ». Le PDG et le directeur financier présentent les chiffres, puis répondent aux questions des analystes. Les investisseurs écoutent attentivement : est-ce que la direction a l'air sûre d'elle… ou pas ?

Ce que j'ai fait :
• J'ai pris 25 847 conférences d'entreprises du S&P 500 (2010–2024).
• J'ai écrit un code Python qui compte les « mots d'hésitation » des dirigeants : « incertain », « vents contraires », « trop tôt pour le dire »…
• Avant de regarder le moindre cours de bourse, j'ai écrit mes règles de test et je les ai enregistrées dans Git (un historique daté). Impossible de les changer après avoir vu les résultats.
• J'ai comparé chaque conférence avec l'évolution de l'action par rapport au S&P 500.

Ce que j'ai trouvé :
1. Le jour même, plus d'hésitation = une réaction un peu moins bonne. Les conférences les plus « hésitantes » font environ 0,55 point de % de moins que les plus confiantes. C'est réel, mais petit.
2. Sur les 20 jours suivants : pas d'effet fiable. Le lien était trop faible pour passer la barre que j'avais fixée à l'avance.
3. La surprise : j'ai aussi fait lire 200 conférences à une IA, en cachant le nom de l'entreprise, les dirigeants, les dates et les sites web. Elle a quand même deviné la bonne entreprise 19 fois sur 20, juste avec ce que fait l'entreprise. Donc quand son « score de confiance » suit l'action, c'est peut-être en partie parce qu'elle se souvient de ce qui s'est passé.

Ma leçon : cacher les noms ne rend pas une IA « aveugle ». Si on utilise l'IA pour analyser des entreprises, il faut d'abord vérifier si elle ne connaît pas déjà la réponse.

Le code : https://github.com/Aiz-commits/earnings-call-tone-analyzer
L'application pour explorer les résultats : https://earnings-call-tone.streamlit.app

Projet d'apprentissage, pas un conseil en investissement. Vos retours sont les bienvenus, surtout ceux des personnes en finance et en data.

#FinTech #DataAnalytics #IA #Finance #Python
