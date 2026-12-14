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

1.point to: the chat page, the server, handle(), the agent and its tools; what you would not add, and why.
    3a - The chat page sends all messages to handle(). Only the agent calls the model and chooses what tools to use.The claims lookup is behind another tool that gets the asker (from the system – not the msg).
    3b -    The chat page sends each message to handle() that runs the guard then the agent (only the agent calls the model).
    6- The eval’s sit next to the desk (not inside). They run the same cases on every push – this allows for changes to the chat page or handle() to be checked without calling a live model.

2.The desk asks for the rule id and the code drops anything that isn’t in the passage it sent. The evals pick up the rest.
 6- Since the eval’s replay the answer the same thing happens on github. The run turns red if there is a problem (before anyone else sees it).


3. 3a - The claims tool doesn’t take an emp-id therefore the agent cannot name anyone else. The desk will refuse anything it shouldn’t deal with prior to calling the model. The agent stops after 4 tries.
    3b - The guard stops the other staff ids from getting to the model. The agent stops after 4 ai calls and the claim tool doesn’t take any employee id.
    4 - The model only reads the receipt. The decision is made by decide_claim(), which is just plain python (no ai call), so a line that says pre-approved on a receipt doesn’t affect the decision. If there is anything unclear, it is sent to the manager (never auto-approved).
    5- The agent cannot approve a claim by itself. If the claim needs a manager then the desk sends it to the inbox with a signed approve and reject link. The actual decision is made when the manager clicks on either link. A change in the link is rejected.    

4.point to: three tries with a growing wait, then an apology; the wi-fi done check.

5.point to: made-up data only; keys in .env; the asker never taken from the message.
    3a- Only make-believe data goes into the model. The Gemini key stays in the .env and the asker’s id is from the system (not the emp’s msg).

6.Just a simple list of the passages by rule id. It’s small enough and doesn’t change that a list is easier than a db.
    3b - The agent maintains a simple list of what happens (each model and tool call) for each message.
    4 - A set of (vendor,date)s that was built once from the previous claims. Then each claim is just one look-up – so the check remains fast even if lots more claims come in.
    5 - The signed link is checked using an hmac signature which is compared in a way that does not give away any timing info. The "first click wins" is really just one guarded update hence the row count will tell you if your click was the first one.

7.point to: the tokens and seconds under a reply; the cost in langsmith; why module 3b needs two or three ai calls; the cost and latency lines in your eval report.
    3b - one answer takes two or three model calls, so it costs more and takes longer.
    4 - As decide_claim() doesn’t make any model calls then there is no cost or time for the decision. The read of the receipt is the only model call – the tokens and seconds appear in the reply.
    6- The eval report puts the cost and latency next to the success rate. I have quoted the numbers from my run.

8.all modules, so module 1 is included. point to: your git tags; the piece you built in each module and what was given; kiro's notes in guide-history; one kiro recommendation you rejected, and why.
    3a - To make it easier for checking each part, i have put tags on each module (module-1, module-2, module-3a). This way i could build just the bit that the guide wanted at the tim 
    3b - I have tagged module-3b and done just the guard and agent. The starter gave me the chat page, tool server and the tests.
    4 - I tagged module-4 and I have only done decide_claim(). The starter gave me the receipt flow, the claims db and the 4-ways lab. My earlier notes were in guide-history.
    5 - I tagged module-5 and have done the 4 functions in links.py. The starter gave me the manager pages, the approve stuff and the tests.
    6- I tagged module-6 and just added the 2 eval’s. The starter gave me the runner, the recordings and the github process.
