"""Generate sample PDFs (preloaded + 'any topic' upload samples) and sample conversations.

Usage:  python scripts/generate_sample_data.py
"""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parent.parent
PRELOADED = ROOT / "data" / "preloaded_pdfs"
UPLOADS = ROOT / "sample_data" / "documents_to_upload"
CONVOS = ROOT / "sample_data" / "conversations"

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=16, spaceBefore=14, spaceAfter=6)
BODY = ParagraphStyle("B", parent=styles["BodyText"], fontSize=10.5, leading=15, spaceAfter=8)


def make_pdf(path: Path, title: str, sections: list[tuple[str, str]], page_break_every: int = 3):
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                            topMargin=2.2 * cm, bottomMargin=2.2 * cm, title=title, author="AgentX Samples")
    story = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
    for i, (heading, text) in enumerate(sections, start=1):
        story.append(Paragraph(heading, H1))
        for para in text.strip().split("\n\n"):
            story.append(Paragraph(para.strip().replace("\n", " "), BODY))
        if i % page_break_every == 0 and i != len(sections):
            story.append(PageBreak())
    doc.build(story)
    print("created", path.relative_to(ROOT))


# ------------------------------------------------------------------ PRELOADED
make_pdf(PRELOADED / "machine_learning_fundamentals.pdf", "Machine Learning Fundamentals", [
    ("1. What is machine learning?",
     """Machine learning (ML) is a branch of artificial intelligence in which computer systems learn patterns from data instead of being explicitly programmed with rules. A model is trained on examples, and the knowledge it gains is then used to make predictions or decisions on new, unseen data.

The three classic paradigms are supervised learning, unsupervised learning and reinforcement learning. Modern systems often combine them, for example by pre-training a neural network on unlabeled data and then fine-tuning it with labeled examples."""),
    ("2. Supervised learning",
     """In supervised learning, every training example comes with a label. The model learns a mapping from inputs to outputs. Classification predicts a category (spam or not spam, disease or healthy), while regression predicts a continuous number (house price, tomorrow's temperature).

Common algorithms include linear regression, logistic regression, decision trees, random forests, support vector machines, gradient boosting and neural networks. Performance is measured with metrics such as accuracy, precision, recall, F1-score for classification and mean squared error or R-squared for regression."""),
    ("3. Unsupervised learning",
     """Unsupervised learning finds structure in data that has no labels. Clustering algorithms such as k-means, hierarchical clustering and DBSCAN group similar items together, for instance customers with similar buying behavior. Dimensionality reduction techniques such as PCA and t-SNE compress many features into a few while keeping the most important information, which helps with visualization and speeds up training.

Anomaly detection is another unsupervised task: the model learns what normal data looks like and flags unusual points, useful for fraud detection and equipment monitoring."""),
    ("4. Reinforcement learning",
     """In reinforcement learning an agent interacts with an environment, takes actions and receives rewards or penalties. Over many episodes it learns a policy that maximizes cumulative reward. Applications include game playing, robotics, recommendation systems and resource scheduling. Key concepts are state, action, reward, policy and value function."""),
    ("5. Overfitting and underfitting",
     """Overfitting happens when a model memorizes the training data, noise included, and therefore performs poorly on new data. Underfitting happens when a model is too simple to capture the underlying pattern. The bias-variance trade-off describes this tension: high bias leads to underfitting, high variance leads to overfitting.

Typical remedies for overfitting are collecting more data, simplifying the model, regularization (L1 or L2 penalties), dropout in neural networks, early stopping and cross-validation. A held-out validation set and a final untouched test set are essential for honest evaluation."""),
    ("6. The machine learning workflow",
     """A typical project follows these steps: define the problem and success metric, collect and clean data, explore the data, engineer features, split into training, validation and test sets, train several models, tune hyperparameters, evaluate on the test set, deploy, and monitor the model for data drift. Data quality usually matters more than the choice of algorithm."""),
    ("7. Neural networks and deep learning",
     """Neural networks consist of layers of connected units (neurons) that apply weights, a bias and a non-linear activation function such as ReLU. Training uses backpropagation and gradient descent to adjust the weights to reduce a loss function. Deep learning refers to networks with many layers. Convolutional neural networks excel at images, recurrent networks and especially transformers excel at sequences such as text and speech.

Transformers use self-attention to weigh the relevance of every token to every other token and are the foundation of today's large language models."""),
])

make_pdf(PRELOADED / "agentic_ai_and_rag_guide.pdf", "Agentic AI and Retrieval-Augmented Generation: A Practical Guide", [
    ("1. What is Retrieval-Augmented Generation (RAG)?",
     """Large language models only know what they saw during training and can hallucinate when asked about private or recent information. Retrieval-Augmented Generation (RAG) addresses this by retrieving relevant passages from an external knowledge base at question time and giving them to the model as context. The model then answers using that evidence, and the answer can cite its sources."""),
    ("2. The RAG pipeline",
     """A RAG system has an ingestion phase and a query phase. During ingestion, documents are loaded, split into overlapping chunks (commonly 500 to 1,000 characters), converted into vector embeddings and stored in a vector database such as ChromaDB, FAISS or Pinecone. During a query, the question is embedded with the same model, the nearest chunks are retrieved by semantic similarity, and the top results are inserted into the prompt of the language model.

Chunk size, chunk overlap and the number of retrieved chunks (top-k) are the main tuning parameters. Too-small chunks lose context; too-large chunks dilute relevance."""),
    ("3. Embeddings and vector search",
     """An embedding model maps text to a point in a high-dimensional space so that texts with similar meaning are close together. Cosine similarity or dot product measures closeness. Sentence-transformer models from Hugging Face, such as all-MiniLM-L6-v2, produce 384-dimensional vectors and run locally on a CPU. Metadata filters, for example by document or by user session, let the same vector store serve many users safely."""),
    ("4. What is an AI agent?",
     """An AI agent is a system in which a language model decides what to do next. Instead of a fixed script, the model observes the request, chooses an action such as calling a tool, looks at the result and continues until the task is complete. Agents typically have four ingredients: a reasoning model, tools, memory and an orchestration loop.

Tools can be anything with a defined interface: a calculator, a database query, a web search API, a code interpreter, or a RAG retriever."""),
    ("5. Orchestration with LangGraph",
     """LangGraph models an agent workflow as a graph. Nodes are functions that read and update a shared state, and edges define which node runs next. Conditional edges allow routing decisions, for example sending a math question to a calculator node and a document question to a RAG node. Compared with a plain chain, a graph supports branching, loops, retries, human approval steps and persistent state.

A router node that classifies user intent and dispatches to the right tool is the simplest and most common agentic pattern."""),
    ("6. Safety and reliability",
     """Reliable agents validate tool inputs and never execute unrestricted model-written code. A calculator tool should parse expressions with an abstract syntax tree and a whitelist of operations instead of calling eval. Other practices include limiting upload sizes, handling API failures gracefully, keeping user documents isolated by session, citing sources, and logging every routing decision so that mistakes can be debugged."""),
    ("7. Evaluating a RAG system",
     """Evaluation looks at retrieval quality and answer quality separately. For retrieval, measure recall at k: does the correct passage appear in the top results? For generation, measure faithfulness (is the answer supported by the retrieved text?) and relevance (does it answer the question?). Frameworks such as RAGAS automate these checks. Start with a small set of 30 to 50 realistic questions with known answers."""),
])

# ------------------------------------------------------------------ UPLOAD SAMPLES (any topic)
make_pdf(UPLOADS / "employee_leave_policy.pdf", "Acme Technologies - Employee Leave Policy", [
    ("1. Annual leave",
     """Full-time employees receive 24 days of paid annual leave per calendar year, credited monthly at 2 days per month. Up to 10 unused days may be carried forward to the next year; any balance above 10 days lapses on 31 March. Leave requests must be submitted at least 5 working days in advance and approved by the reporting manager."""),
    ("2. Sick leave",
     """Employees are entitled to 12 days of paid sick leave per year. A medical certificate is required for absences longer than 2 consecutive days. Sick leave cannot be carried forward or encashed."""),
    ("3. Maternity and paternity leave",
     """Female employees are entitled to 26 weeks of paid maternity leave for the first two children and 12 weeks thereafter. Male employees are entitled to 10 working days of paid paternity leave, which must be taken within 3 months of the child's birth or adoption."""),
    ("4. Casual and emergency leave",
     """Each employee receives 6 days of casual leave per year for urgent personal matters. These cannot be combined with annual leave for more than 3 consecutive days without HR approval."""),
    ("5. Public holidays",
     """The company observes 12 public holidays per year plus 2 optional holidays chosen by the employee from the published list. The HR calendar is published every December."""),
    ("6. Leave encashment and exit",
     """Employees may encash up to 15 days of accumulated annual leave once per year, paid at basic salary rate. On resignation, unused annual leave is encashed at the last drawn basic salary divided by 30 per day. Leave taken in excess of the balance is deducted from the final settlement."""),
])

make_pdf(UPLOADS / "renewable_energy_brief.pdf", "Renewable Energy: A Brief Overview", [
    ("1. Why renewables matter",
     """Renewable energy comes from sources that replenish naturally on a human timescale: sunlight, wind, flowing water, geothermal heat and biomass. Burning coal, oil and gas releases carbon dioxide, the main driver of human-caused climate change. Replacing fossil fuels with renewables is therefore central to limiting global warming, while also improving air quality and energy security."""),
    ("2. Solar power",
     """Photovoltaic (PV) panels convert sunlight directly into electricity using semiconductor cells, typically made of silicon. Concentrated solar power uses mirrors to heat a fluid that drives a turbine. The cost of solar modules has fallen by roughly 90 percent over the last decade, making utility-scale solar the cheapest source of new electricity in many regions. Its main limitation is intermittency: panels produce nothing at night and less on cloudy days."""),
    ("3. Wind power",
     """Wind turbines convert the kinetic energy of moving air into electricity. Onshore wind is mature and low-cost; offshore wind benefits from stronger, steadier winds and larger turbines but is more expensive to build and maintain. A modern offshore turbine can exceed 12 megawatts of capacity."""),
    ("4. Hydropower, geothermal and biomass",
     """Hydropower is the largest renewable source of electricity globally and offers storage through pumped reservoirs. Geothermal plants tap heat from underground and provide steady baseload power, though suitable sites are limited. Biomass and biofuels can replace fossil fuels in transport and industry, but their sustainability depends on how the feedstock is produced."""),
    ("5. Energy storage and grids",
     """Because solar and wind vary with the weather, grids need flexibility: batteries, pumped hydro, demand response, long-distance transmission and green hydrogen. Lithium-ion batteries are now widely deployed for daily balancing, while longer-duration storage remains an active area of research and investment."""),
    ("6. Challenges",
     """Key challenges include upgrading transmission networks, securing critical minerals for batteries and panels, recycling end-of-life equipment, financing in developing economies, and ensuring a fair transition for workers in fossil-fuel industries."""),
])

make_pdf(UPLOADS / "personal_finance_basics.pdf", "Personal Finance Basics", [
    ("1. Budgeting: the 50/30/20 rule",
     """A simple starting framework is the 50/30/20 rule: spend about 50 percent of after-tax income on needs (housing, food, transport, insurance), 30 percent on wants (entertainment, dining out, hobbies) and save or invest the remaining 20 percent. For example, with a monthly take-home pay of 60,000 rupees, that is 30,000 for needs, 18,000 for wants and 12,000 for savings and investments."""),
    ("2. Emergency fund",
     """Before investing, build an emergency fund covering three to six months of essential expenses, kept in a savings account or liquid fund. It protects you from job loss, medical bills or urgent repairs so that you do not have to sell investments at a bad time or take expensive loans."""),
    ("3. Compound interest",
     """Compound interest means you earn interest on your interest. The formula is A = P(1 + r/n)^(nt), where P is the principal, r the annual rate, n the number of compounding periods per year and t the number of years. Investing 100,000 at 8 percent compounded annually grows to about 215,892 after 10 years and about 466,096 after 20 years. Starting early matters more than investing large amounts later."""),
    ("4. Debt management",
     """Prioritize high-interest debt such as credit cards, which often charge 36 percent or more per year. Two popular strategies are the avalanche method (pay the highest interest rate first, which minimizes total interest) and the snowball method (pay the smallest balance first, which builds motivation). Always pay at least the minimum on every debt."""),
    ("5. Basic investing principles",
     """Diversify across asset classes such as equity, debt and gold. Low-cost index funds are a popular choice for long-term investors because they spread risk and charge small fees. Invest regularly through a systematic investment plan (SIP) to average out market ups and downs. Match your investments to your time horizon: money needed within three years should not be in volatile assets."""),
    ("6. Insurance and retirement",
     """Buy pure term life insurance if others depend on your income, and keep adequate health insurance independent of your employer's cover. For retirement, estimate your future expenses adjusted for inflation and contribute regularly to retirement-oriented accounts such as EPF, PPF or NPS."""),
])

make_pdf(UPLOADS / "healthy_nutrition_guide.pdf", "A Practical Guide to Healthy Eating", [
    ("1. The building blocks: macronutrients",
     """Carbohydrates are the body's main energy source and provide 4 calories per gram. Proteins, also 4 calories per gram, build and repair tissues and make enzymes. Fats provide 9 calories per gram, support hormone production and help absorb vitamins A, D, E and K. A balanced plate usually has half vegetables and fruit, a quarter whole grains and a quarter protein."""),
    ("2. Micronutrients",
     """Vitamins and minerals are needed in small amounts but are essential. Iron carries oxygen in the blood, calcium and vitamin D keep bones strong, vitamin C supports immunity and wound healing, and B12 is needed for nerves and blood cells. Eating a variety of colorful vegetables, fruits, legumes, nuts and whole grains covers most needs."""),
    ("3. Hydration",
     """Most adults need roughly 2 to 3 liters of fluid per day, more in hot weather or during exercise. Water is the best choice; sugary drinks add calories with little nutritional value. Pale yellow urine is a simple sign of good hydration."""),
    ("4. Fiber and gut health",
     """Adults should aim for about 25 to 30 grams of fiber daily from vegetables, fruits, legumes and whole grains. Fiber supports digestion, helps control blood sugar and cholesterol, and feeds beneficial gut bacteria. Fermented foods such as curd, kefir and kimchi can add helpful probiotics."""),
    ("5. Sugar, salt and processed foods",
     """The World Health Organization recommends limiting added sugars to less than 10 percent of daily calories, ideally under 5 percent, and keeping salt below 5 grams per day (about one teaspoon). Ultra-processed foods are often high in sugar, salt and unhealthy fats, so use them sparingly."""),
    ("6. Building habits",
     """Plan meals ahead, cook at home more often, read nutrition labels, eat slowly and stop when comfortably full. Small, sustainable changes such as adding one vegetable serving per meal work better than strict diets. People with medical conditions, pregnancy or special needs should consult a qualified dietitian or doctor."""),
])

make_pdf(UPLOADS / "python_best_practices.pdf", "Python Best Practices for Beginners", [
    ("1. Write readable code",
     """Follow PEP 8: use 4 spaces for indentation, snake_case for functions and variables, PascalCase for classes and UPPER_CASE for constants. Choose descriptive names; a function called calculate_total_price is clearer than calc. Keep functions short and focused on one job, and add docstrings that explain what a function does."""),
    ("2. Use virtual environments",
     """Create an isolated environment per project with python -m venv .venv, activate it, and install packages inside it. Record dependencies in requirements.txt (pip freeze > requirements.txt) so others can reproduce your setup. Never commit secrets such as API keys; load them from environment variables or a .env file that is listed in .gitignore."""),
    ("3. Handle errors properly",
     """Catch specific exceptions rather than a bare except. Use try/except/finally or context managers (with open(...) as f) so that resources are always released. Raise meaningful exceptions with clear messages and log errors using the logging module instead of print statements."""),
    ("4. Use the standard library and comprehensions",
     """Python's standard library is rich: pathlib for file paths, collections for Counter and defaultdict, itertools for iteration helpers, json for data and datetime for dates. List, dict and set comprehensions are concise and fast, but switch to a normal loop if a comprehension becomes hard to read."""),
    ("5. Test your code",
     """Write automated tests with pytest. Name test files test_*.py, keep each test small and independent, and test edge cases such as empty input or invalid values. Run tests before every commit. Type hints (def add(a: int, b: int) -> int) and tools like mypy and ruff catch many bugs early."""),
    ("6. Security basics",
     """Never use eval or exec on untrusted input; parse expressions safely instead. Validate and sanitize user input, especially file names and paths. Keep dependencies updated and use parameterized queries when talking to databases."""),
])

# ------------------------------------------------------------------ SAMPLE CONVERSATIONS
CONVOS.mkdir(parents=True, exist_ok=True)

(CONVOS / "project_meeting_transcript.txt").write_text("""Product Sync - Mobile App Launch - Tuesday 10:00 AM
Attendees: Priya (Product Manager), Rahul (Engineering Lead), Sneha (Design), Arjun (QA), Meera (Marketing)

Priya: Thanks everyone for joining. The goal today is to confirm the launch date for version 2.0 of the mobile app and make sure nothing is blocking us. Rahul, where are we on development?

Rahul: Core features are done. The new onboarding flow and the offline mode are merged. What is left is the payment integration with the new gateway. The vendor sandbox has been flaky, so I would estimate five more working days, but I cannot promise that if the sandbox keeps failing.

Priya: Okay. Is there a fallback if the vendor sandbox stays unreliable?

Rahul: We can ship with the old gateway and switch over in a 2.1 patch. It is not ideal because users would see a different checkout screen later, but it keeps the date safe.

Sneha: From the design side, the final screens for onboarding are approved. I still need to deliver the dark mode icons and the updated app store screenshots. I can finish both by this Friday.

Arjun: QA is about 70 percent through the regression suite. I found 14 bugs so far, 3 of them critical, all related to offline sync. Rahul's team has already fixed two of the critical ones. I need a stable build by next Monday to complete a full test cycle, which takes about four days.

Priya: Understood. So, if the stable build arrives Monday the 16th, QA finishes on the 20th. That would allow a release on the 23rd. Meera, does that work for marketing?

Meera: The 23rd is workable, but the press embargo emails need to go out a week earlier, so I need confirmation of the date by this Thursday. Also, the budget for paid ads was cut by 15 percent last week, so we will focus on organic social and the email list, plus the two influencer partnerships that are already signed.

Priya: Let us decide. We target the 23rd. If the payment sandbox is not stable by Wednesday the 11th, we ship with the old gateway and do the switch in 2.1. Rahul, you make that call on the 11th and tell me the same day.

Rahul: Agreed. I will also add automated tests for the offline sync module so we do not regress.

Arjun: Great. One more thing, we have no tests on older Android versions. We only tested Android 12 and above. Our analytics say around 9 percent of users are on Android 10 and 11.

Priya: That is a risk. Arjun, please test at least on one Android 10 and one Android 11 device this week. If you need devices, ask Meera, I think marketing has some.

Meera: Yes, we have two spare phones, I will send them to Arjun tomorrow.

Priya: Perfect. To summarize: launch target is the 23rd, decision on payment gateway on the 11th, Sneha delivers assets Friday, Meera needs date confirmation Thursday for the press emails, and Arjun gets the stable build on the 16th. Any open questions?

Sneha: Just one. Should the app store description mention offline mode as a headline feature?

Priya: Yes, it is our biggest selling point. Meera and Sneha, please align on the copy and send it to me for approval by Friday.

Priya: Good. Thanks all, we will meet again on Friday for a quick check-in.
""", encoding="utf-8")

(CONVOS / "customer_support_chat.txt").write_text("""Customer Support Chat Log - Ticket #48213

[09:02] Customer (Ananya): Hi, I ordered a laptop on the 3rd and it was supposed to arrive by the 8th. Today is the 12th and the tracking page still says 'In transit'. Order number is AT-77310.
[09:03] Agent (Rohit): Hello Ananya, I'm sorry about the delay. Let me look up order AT-77310. One moment please.
[09:05] Agent (Rohit): I can see the package left our warehouse on the 4th and reached the regional hub on the 6th, but there has been no scan since. That's unusual. I'll open an investigation with the courier.
[09:06] Customer (Ananya): This is the second time something like this has happened with your company. I need this laptop for work. Can you just send a new one?
[09:08] Agent (Rohit): I understand how important this is. Replacing the order requires confirmation from the courier that the package is lost, which normally takes 48 hours. However, I can offer you two options: wait for the investigation result, or I can cancel this order for a full refund right now and you can place a new order with express shipping at no charge.
[09:10] Customer (Ananya): What is the price of the same laptop now? And does express arrive quickly?
[09:11] Agent (Rohit): The same model is currently priced at 62,990 rupees, which is 3,000 less than your original price of 65,990, so you would also save a bit. Express shipping takes 2 business days.
[09:13] Customer (Ananya): Okay. I would rather not wait. Please cancel and refund. I will place a new order myself.
[09:14] Agent (Rohit): Done. I have initiated the refund of 65,990 rupees to your original payment method (credit card ending 4417). Refunds usually appear in 5 to 7 business days. I'm also adding a 500 rupee discount code, APOLOGY500, valid for 30 days, for the inconvenience.
[09:15] Customer (Ananya): Thank you. Will I get an email confirmation for the refund?
[09:15] Agent (Rohit): Yes, you will receive an email within 30 minutes. If the refund does not show up in 7 business days, reply to that email with ticket number 48213 and we will escalate it to our finance team.
[09:16] Customer (Ananya): Great, thanks for the help.
[09:16] Agent (Rohit): You're welcome Ananya. I'll also escalate the courier issue to our logistics team so that the lost package is traced. Have a great day!
""", encoding="utf-8")
print("created sample conversations")
