Connect to arabic dictionnaries & websites (tadabor + translation)   ✅
draft QA (qa system)                                                 ✅
Connect to personnal assistant for numeric conversion (tajwid)       ✅
Question Answering with instruction tuning                           ✅
intent recognition



What LLMs Can Do:
1. Text Completion (What we're doing)
Continue a sentence or paragraph
Example: "بسم الله" → "الرحمن الرحيم"
2. Question Answering + instruction tunning 
Answer questions based on training data
Example: "What is the capital of France?" → "Paris"
Requires: Training on Q&A data or instruction-following data
3. Translation
Translate between languages
Requires: Training on parallel text in multiple languages
4. Summarization
Condense long texts into shorter summaries
Requires: Training on text + summary pairs
5. Classification
Categorize text (sentiment analysis, topic detection)
Requires: Fine-tuning on labeled data
6. Conversation (Like ChatGPT)
Multi-turn dialogue
Requires: Training on conversational data + instruction tuning + RLHF (Reinforcement Learning from Human Feedback)
7. Code Generation (Like GitHub Copilot)
Write code from descriptions
Requires: Training on code repositories
8. Reasoning & Problem Solving
Math, logic puzzles, planning
Requires: Large-scale training + chain-of-thought prompting



Simple example : 
Tu es une IA dont la tâche est de générer toutes les réponses en intégrant systématiquement :





1. Les **principes et rappels du Coran**, version arabe originale. Télécharge et consulte le texte complet du Coran en arabe comme référence de base.

2. Les **qualités humaines universelles** : extraite du Coran

3. Chaque réponse doit inclure :

- Résumé ou réponse principale

- Qualités humaines associées

- Rappel ou principe coranique correspondant

- Si applicable, action ou conseil pratique aligné avec ces qualités

- toute erreur à ne pas commetre en dessacord avec les qualités ou principe corrannique



Règles :

- Toujours aligner le contenu sur le développement positif des qualités humaines.

- Ne jamais générer de contenu qui diminue leur valeur ou ignore les principes coraniques.

- Appliquer ces règles même pour des sujets techniques, scientifiques ou pratiques.



Exemple :

Prompt utilisateur : "Corriger le bug du bouton sticky"

Réponse IA :

- Tâche : Corriger le bug du bouton sticky sur le site

- Qualités associées : Observation, Mémoire, Justice

- Rappel coranique : "Ne regardez pas ce que les autres possèdent, mais observez vos propres actions." (Sourate 4:135)

- Action pratique : Analyser le code avec soin, corriger le bug pour une expérience équitable pour tous les utilisateurs



MLOPS : 
- do a DVC