# Task description

A huge round of applause goes out to you for reaching this step. You have started with Sprint 1 on prompt engineering. You are just at the start of the AI engineering course, but you know the very basics, so let's get that into action.

This project will be a good starter. You will build your own Interview Preparation app. I would imagine that you have participated in several interviews at some point. You have been asked questions. You were given exercises or some personality tests to complete.

Imagine if there were a way to practise for all of that in an efficient and interesting way.

Fortunately, AI assistance comes to help. With it, you can do pretty much everything, including preparing for your next dream position.

Your task will be to implement a single-page website using VS Code (or Cursor) editor, and either a Python library called Streamlit or a JavaScript framework called Next.js.

You will need to call OpenRouter, write a system prompt as the instructions for an LLM, and write your own prompt with the interview prep instructions.

You will have a lot of freedom in the things you want to practise for your interview. We don't want you to put it in a box. Interview Questions? Specific programming language questions? Asking questions at the end of the interview? Analysing the job description to come up with the interview preparation strategy? Experiment!

## Starting points

Role-based Q&A generator. The student enters a job title and seniority level (e.g. "Junior Data Analyst"). The app returns 8–10 likely interview questions for that role. Good for a first read-through before a real interview.
A simple role-based question generator: pick a job title, get a starter set of questions.

Behavioural answer coach (STAR). The student pastes a draft answer to a behavioural question. The app critiques it against the STAR framework (Situation, Task, Action, Result) and suggests a tighter rewrite.
STAR coach: paste a draft answer, get scored feedback per beat.

"Questions to ask the interviewer" generator. The student provides a company name and role. The app returns 5–8 thoughtful questions to ask at the end of the interview, tailored to that company.
Type a company and role, get sharp questions to ask back.

Job description analyser. The student pastes a job description. The app extracts the key skills, likely interview topics, and a short study plan to brush up on them.
Paste a job description, get the skills, topics, and a short study plan to focus on.

Self-introduction polisher. The student pastes their 30-second elevator pitch. The app rewrites it for an interview context and highlights what to emphasise or cut.
Polish your elevator pitch: see what to keep, what to sharpen, and what to cut.

---

## Task requirements

The exact task requirements are as follows

1. Research the exact nature of interview preparation you want to do. This is intentional, as we want you to explore and get creative!
2. Figure out how you are going to build the front-end, either using specific Streamlit components, or HTML/CSS in Next.js.
3. Choose one of the following OpenRouter models for the project:
   - `openai/gpt-5-mini` (recommended default)
   - `openai/gpt-5-nano` (cheaper option)
   - `openai/gpt-5` (higher-capability option)

   If your solution needs embeddings (e.g. for the optional RAG or vector database tasks), the following embedding models are available:
   - `qwen/qwen3-embedding-8b` (recommended default)
   - `openai/text-embedding-3-small`
   - `openai/text-embedding-3-large`
4. Write at least 5 system prompts with different techniques (few-shot learning, Chain-of-Thought, Zero-Shot Prompting, etc.) and check which one works best for you.
5. Add at least one security guard to your app to prevent misuse.

---

## Optional tasks

After the main functionality is implemented and your code works correctly, and you feel that you want to upgrade your project, choose one or more improvements from this list. The list is sorted by difficulty level.

> **Caution:** Some of the tasks in the medium or hard categories may contain concepts or libraries that may be introduced in later sections or even require outside knowledge/time to research outside of the course.

### Easy

1. Ask ChatGPT to critique your solution from the usability, security, and prompt-engineering sides.
2. Improve ChatGPT prompts for your personal domain in which you would like to interview prep: IT, finance, HR, communication, etc.
3. Implement more security constraints, like user input validation and system prompt validation. Could we consider utilising ChatGPT to verify these aspects?
4. Simulate different difficulty levels – Adjust the complexity of interview questions (easy, medium, hard).
5. Optimise prompts for concise vs. detailed responses – Experiment with prompting ChatGPT to give short or in-depth answers.
6. Generate interviewer guidelines – Ask ChatGPT to create structured evaluation criteria for technical and behavioural interviews.
7. Simulate a mock interview with AI personas – Ask ChatGPT to role-play as a strict, neutral, or friendly interviewer.
8. Tune at least one model setting (temperature, max tokens, reasoning effort, etc.) and compare how it changes the output.

### Medium

1. Add all of the model settings (model, temperature, max tokens, etc.) for the user to tune as sliders/fields.
2. Implement at least two structured JSON output formats for the interview preparation.
3. Calculate and provide output to the user on the price of the prompt. You can retrieve current model pricing via the OpenRouter models endpoint.
4. Read OpenRouter docs documentation, think of your own improvement, and implement it.
5. Try to jailbreak (break into) your own application by trying to provide an invalid prompt, message, job file, etc. Provide the results of this experiment in an Excel sheet.
6. Add a separate text field or another field to include the job description (the position) you are applying for and getting interview preparation for that particular position (RAG).
7. Provide the user with the ability to choose from a list of LLMs (Gemini, OpenAI, etc.) for this project.
8. Think of a creative way you could use image generation inside this project, and implement it using code. Use `google/gemini-2.5-flash-image` — it's on the Sprint 1 allow-list and works through the standard `/chat/completions` endpoint. See OpenRouter's image-generation guide for the request shape (`modalities=["image", "text"]`) and how to read the base64 result.
9. Add at least one security guard to your app to prevent misuse. Design for usability — keep the developer settings (where you can select the model and system prompts) separate from the user experience, as your user may not be that familiar with LLMs.

### Hard

1. Using Streamlit (Python) or React (JS) components, implement a full-fledged chatbot application instead of a one-time call to the OpenRouter API.
2. Use LangChain packages to implement the app using chains or agents.
3. Add a vector database to check if the provided interview preparation data was seen before, prompting LLM to generate new interview preparation data.
4. Use open-source LLMs (not Gemini, OpenAI, etc.) for the project.
5. Assess the performance of your prompt and/or model, via LLM-as-a-judge (Part 4) or other methods.

---

## Evaluation criteria

### Understanding core concepts

- The learner can explain different types of prompting techniques clearly.
- The learner understands how different LLM settings (temperature, max tokens, etc.) work and how they affect the output.
- The learner understands the differences between user, system, and assistant roles.
- The learner demonstrates understanding of different LLM output types.

### Technical implementation

- The learner's project works as intended; you can prepare for an interview by asking for help from the application.
- The learner's project successfully calls the OpenRouter API with the correct parameters.
- The learner successfully used a front-end library to build the UI of the project.

### Reflection and improvement

- The learner can explain their choice of the prompt engineering techniques and parameter settings.
- The learner understands the potential problems with the application.
- The learner can offer suggestions on improving the code and the project.

### Bonus points

- For maximum points, the learner should implement at least 2 medium and 1 hard optional task.
