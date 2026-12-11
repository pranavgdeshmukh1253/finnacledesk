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

(Module 1) =======> We split FinnacleDesk into three parts gemini_client.py talks to gemini handler.py handles the queries and main.py manages the user interaction making code easier to manage and update.

(Module 3a) =======> We split it into a tool helper functions and a context system the tool checks security and helpers read and filter expense data and context provides the logged-in employee identity.

(Module 3b) =======> We use guard.py to block questions about other employees and agent.py to manage AI responses and tool calls this keeps security checks separate from the AI.

(Module 6) =======> We use different files to manage test cases run tests replay saved responses and generate reports keeping testing organised.

2. How do you know the AI's answer is right?

(Module 2) =======> We use found_rule_ids() to check that the rules cited by the AI actually exist in the handbook this stops it from giving fake rule references.

(Module 6) =======> Each test checks if the AI gives the right rule and decision it also catches fake rules wrong approvals and data leaks.

3. What is the agent not allowed to do, and how is that enforced?

(Module 3a) =======> The agent cannot choose whose expense claims to view it gets the employees ID directly from the authenticated system.

(Module 3b) =======> The agent cannot access other employees data or make more than four AI calls per query also guard.py blocks restricted questions while LangGraph enforces the call limit.

(Module 4) =======> The AI can read receipts but cannot approve or reject claims python checks the rules and doubtful claims go to the manager.

(Module 5) =======> The AI cannot approve or reject claims only the manager can and secure approval links and database checks make sure links cannot be changed and decisions are recorded only once.


4. What happens when the model's API fails or limits you?

(Module 1) =======> If the API fails we retry twice with delays of 1 and 2 seconds if it still fails the user gets a message saying we are unable to connect.


5. What data goes to the model, and should it?

(Module 1) =======> We send the users question and our system instructions which tell Gemini how FinnacleDesk should respond and we don't send previous chat history or extra employee information.

(Module 3a) =======> The model gets the tools description so it knows how to use it but employee IDs and other employees records stay outside its reach and hte employee ID comes from the system not the users message.


6. Which data structure or algorithm does your system rely on, and why?

(Module 2) =======> We use vector embeddings and cosine similarity to find handbook rules based on the meaning of a question not just keywords.

(Module 3b) =======> We use langgraph to manage the flow between the AI and tools it also helps us track AI calls and stop after four calls.

(Module 4) =======> We use a set of vendor and date combinations to find duplicate claims and date comparisons to check the 30 day submission limit.

(Module 5) =======> We use hmac-SHA256 to secure approval links and hmac.compare_digest() to check signatures safel a database check makes sure only the first decision is recorded.


7. What does one answer cost, and how slow is it?

(Module 1) =======> The cost depends on how many input and output tokens are used we track token usage and response time after each gemini call.

(Module 2) =======> The system first searches for the five most relevant handbook rules tis adds some search time and the cost depends on embedding and gemini usage.

(Module 3a) =======> The AI calls the expense tool, but Python reads and filters the records avoiding use of AI for simple tasks though fetching the data takes some time.

(Module 3b) =======> The agent may need two or three AI calls to answer a query involving tools this increases cost and time so we set a limit of four calls.

(Module 4) =======> Gemini reads the receipt while Python handles the decision this avoids unnecessary AI calls and we can track the cost and response time through LangSmith.

(Module 6) =======> Replay mode costs nothing as it uses saved responses but live mode, we track token usage, cost and response time.


8. What did you build, and how did you work?

(Module 1) =======> We built a working employee help desk chatbot using the Gemini API with error handling retries and token tracking.

(Module 2) =======> We built three functions split_into_rules() to divide the handbook into rules then search() to find relevant rules and found_rule_ids() to check citations.

(Module 3a) =======> We built get_my_expense_claims() to fetch an employees expense claims filter out other employees data and sort the results.

(Module 3b) =======> We built guard.py and agent.py to safely handle employee queries and connect the AI with MCP tools.

(Module 4) =======> We implemented decide_claim() in claim_rules.py to check meal limits deadlines and duplicate claims using kiro for help and tested the code.

(Module 5) =======> We built four functions in links.py to create & verify and secure approval links and record manager decisions and we followed the G.U.I.D.E. steps to plan and test the code.

(Module 6) =======> We added two test cases one checks automatic approval of a normal receipt and the other checks that a receipt with hidden instructions goes to the manager also we only changed scenarios.yaml and used existing recordings.