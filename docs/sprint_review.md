# Sprint Review

**Sprint:** Foundations of LLM Application Development
**Project:** Build an Interview Practice App
**Review score:** 100
**Reviewed by:** Jochen Zuegge | jozuegg (STL)

## Reviewer feedback

Qamran, the part of this project I keep coming back to is that you built a measurement loop instead of a demo. You shipped six system prompts that share one task definition so they can be compared, ran them against the same job description and the same interview answer, recorded tokens, cost, latency and your own scores, and then changed the default when the data said so. That habit showed in the session too: when I asked why the default is the combined prompt, you walked me through the Prompt lab, showed the exact system message each technique sends, and pointed at the outputs rather than at the theory. The engineering around it is solid as well. Every LLM call goes through one wrapper, the 667 tests pass, the UI is exercised headlessly with Streamlit's AppTest, and the conftest fixture that turns a forgotten mock into a failure instead of a billed request is the kind of guard most projects never get around to writing. Keeping the experiment log in the repo, with costs and the negative results included, is what turns a good project into one another engineer can pick up.

Next time, spend a minute on how the judge discriminates, because that is where your explanation got soft. You said the OpenAI judges scored nearly everything 5/5 and that Gemini showed some differentiation, but the difference you could point at was extra text in the reason field rather than a separation in the scores. Your own notes already contain the answer you did not use out loud: relevance and depth did not separate the five techniques at all, and structure did. Anchor 1, 3 and 5 with concrete examples in the rubric, score only the criteria where outputs genuinely differ, and report the spread you actually measured. Separating the two questions helps as well. Whether a model is allowed on the sprint is a constraint, and which judge discriminates is your engineering decision. You explained the Gemini choice partly as the only one that was permitted, which undersells the judgement you made when you kept it as the judge after seeing that same-provider judges rated everything as excellent.

The second gap is the one I raised about model availability, and your repository shows where it bites. Your allow-list is enforced in one place, which is the right foundation, but there is no fallback model, and the known limitations note that a model blocked by the account guardrail still surfaces as a generic service error. Treat the LLM call the way you would treat an external library dependency: name a fallback model and its price, add a specific error key for a withdrawn model so the message says what happened, and make one call path where switching the model is a configuration change rather than a code change. That conversation is exactly what interviewers ask about, because it shows you can keep a working flow stable instead of only demonstrating that it worked once.

We spent the session on three things worth carrying into Sprint 2 and into your job search. First, model availability as a design constraint: resellers can withdraw a model or change it underneath you, so vet support, keep a fallback and price the fallback. Second, that prompt work is engineering rather than art, which your own experiment log already proves; keep the testbed and vary one variable at a time. Third, evaluation craft, where we worked out together that a judge only discriminates when the rubric is anchored and the criteria match real differences in the outputs. I also asked whether you had tried the hosted guard and judge model I mentioned near the end; that is worth playing with against your own regex filter and your in-house classifier, since it is cheap and it would sharpen your own guard prompts.

## Guidelines

Evaluate the project quality based on these requirements.

- **Unsatisfactory**
  - The criteria were not fulfilled at all
  - OR the learner can't explain how any solution would address this criteria
  - OR almost no effort was made at all
- **Below expectations**
  - There are major issues in the fulfillment of the criteria
  - OR the learner struggles to explain a large part of the solution
  - OR, while effort was made, the results are not useful
- **Close but still below the Turing College standard**
  - There are some issues in the fulfillment of the criteria
  - OR the learner has some knowledge gaps in the solution application
- **Good - meets the expectations**
  - There are minor issues in the fulfillment of the criteria
  - AND the learner demonstrates a good understanding of how their solution works
- **Excellent - meets or exceeds the expectations**
  - The solution fully satisfies all criteria or even exceeds them
  - AND the learner shows a deep understanding of how their solution works and can reason about alternatives

## Criteria

| # | Criterion | Points |
|---|---|---|
| 1 | The learner can explain different types of prompting techniques clearly. | 13.3 pts. |
| 2 | The learner understands how different LLM settings (temperature, top-p, etc.) work and how they affect the output. | 6.7 pts. |
| 3 | The learner understands the differences between user, system, and assistant roles. | 13.3 pts. |
| 4 | The learner demonstrates understanding of different LLM output types. | 6.7 pts. |
| 5 | The learner's project works as intended; you can prepare for an interview by asking for help from the ChatGPT. | 6.7 pts. |
| 6 | The learner's project successfully calls the OpenAI API with the correct parameters. | 13.3 pts. |
| 7 | The learner successfully used a front-end library to build the UI of the project. | 6.7 pts. |
| 8 | The learner can explain their choice of the prompt engineering techniques and parameter settings. | 13.3 pts. |
| 9 | The learner understands the potential problems with the application | 6.7 pts. |
| 10 | The learner can offer suggestions on improving the code and the project | 6.7 pts. |
| 11 | For maximum points, the learner should implement at least 2 medium and hard optional tasks (1 medium and 1 hard). | 6.7 pts. |
