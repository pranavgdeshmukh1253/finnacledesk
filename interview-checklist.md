# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Walk me through your architecture. Why this many parts?

(Module 1) =======> We divided FinnacleDesk into three main layers: gemini_client.py handles communication with Gemini, handler.py manages the queries, and main.py manages user interaction. We separated them to keep each component focused on one responsibility, making the project easier to maintain and expand.

(Module 3a) =======> We separated the system into three layers: the tool function handles security and validation, helper functions handle reading and filtering expense data, and the context system provides the authenticated employee's identity.

(Module 3b) =======> We divided the system into two main parts: guard.py checks whether a query involves another employee's data before it reaches the AI, while agent.py manages AI responses and tool calls. This keeps privacy and usage limits enforced through code rather than relying only on AI instructions.


2. How do you know the AI's answer is right?

(Module 2) =======> We verify the citations provided by the AI using a function called found_rule_ids(). It only allows citations that the AI mentioned and that were actually found in the employee handbook, preventing it from referencing rules that don't exist.


3. What is the agent not allowed to do, and how is that enforced?

(Module 3a) =======> The agent cannot specify which employee's expense claims it wants to access. The employee identity comes from trusted authentication metadata, not from the AI's input.

(Module 3b) =======> The agent cannot process requests involving another employee's data, and it cannot make more than four AI calls for a single query. We enforce this through a guard that blocks restricted queries before reaching the model and LangGraph routing logic that stops execution after four calls.

(Module 4) =======> The AI can read and extract information from receipts, but it cannot make the final approval decision. Python-based rules handle the decision, and doubtful claims are forwarded to the manager for review.

(Module 5) =======> The AI cannot approve or reject claims; only the manager can. We use secure approval links and database checks to ensure decisions cannot be changed or recorded twice.


4. What happens when the model's API fails or limits you?

(Module 1) =======> The system automatically retries up to two more times with increasing delays of 1 and 2 seconds. If all three attempts fail, it catches the error and displays a user-friendly message saying it is currently unable to connect.


5. What data goes to the model, and should it?

(Module 1) =======> We send two things to the model: the user's question and our predefined system instructions, which define FinnacleDesk's role and boundaries. We don't send previous chat history or additional employee information in this module.

(Module 3a) =======> The model receives the tool's description so it knows when and how to use it. It does not receive employee IDs, CSV file paths, or other employees' records. The employee's identity comes separately from trusted system metadata.


6. Which data structure or algorithm does your system rely on, and why?

(Module 2) =======> We use vector embeddings and cosine similarity to find rules based on the meaning of a question rather than just matching keywords.

(Module 3b) =======> We use LangGraph's StateGraph, which manages the conversation through states, nodes, and routing edges. It helps control the flow between the AI and MCP tools and enforce the four-call limit.

(Module 4) =======> We use a set of vendor and date combinations to identify duplicate claims efficiently. We also use date comparisons to check whether a claim falls within the 30-day submission limit.

(Module 5) =======> We use HMAC-SHA256 to secure approval links and hmac.compare_digest() to check their signatures safely. A database check ensures only the first decision is recorded.

7. What does one answer cost, and how slow is it?

(Module 1) =======> The cost depends on the number of input and output tokens used for each response. We track actual token usage through Gemini's usage metadata, along with the time taken to generate the response.

(Module 2) =======> The system first searches the handbook for the five most relevant rules before generating an answer. This adds a little search time, and the cost depends on the embedding and Gemini API usage.

(Module 3a) =======> The AI calls the expense tool, but Python does the actual work of reading and filtering the records. This avoids using AI for simple data processing, although fetching the records adds a little time.

(Module 3b) =======> The agent may need two or three AI calls to complete a query involving tools, which increases the overall cost and response time. We have enforced a maximum limit of four calls.

(Module 4) ========> Gemini is used to read the receipt, while Python handles the actual decision-making, helping avoid unnecessary AI calls. The response time and API usage costs can be monitored through LangSmith.


8. What did you build, and how did you work?

(Module 1) =======> We built a working employee service desk chatbot integrated with the Gemini API. We implemented API communication, automatic retries, error handling, token tracking, and response-time measurement.

(Module 2) =======> Using the G.U.I.D.E. workflow, we built three main functions: split_into_rules() to divide the handbook into individual rules, search() to find the five most relevant rules, and found_rule_ids() to validate citations.

(Module 3a) =======> We built an MCP tool called get_my_expense_claims() that retrieves the authenticated employee's expense claims, filters out other employees' records, and sorts the results.

(Module 3b) =======> We built a security guard and an AI agent that work together to handle employee queries and interact with MCP tools safely.

(Module 4) ========> We implemented decide_claim() in claim_rules.py to validate meal limits, submission deadlines, and duplicate claims. We used Kiro to assist with development and tested the implementation to verify that the rules worked correctly.

(Module 5) =======> We built four functions in links.py to create, verify, and secure approval links and record manager decisions. We followed the G.U.I.D.E. workflow to understand requirements, plan, implement, and test the code.