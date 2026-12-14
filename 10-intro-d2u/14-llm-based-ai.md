---
marp: true
theme: imt
paginate: true
backgroundImage: url('../style/bg-imt.svg')
---

<!-- link rel="stylesheet" href="../style/imt.css" -->

# Decision Under<br />Uncertainty

### LLM Based AI Agent

<br />

**Guillaume.Lozenguez**
[@imt-nord-europe.fr](mailto:guillaume.lozenguez@imt-nord-europe.fr)

![bg](../style/bg-tittle-lite.svg)

---
<!-- --------------------------------------------------------------- -->

![bg](../style/bg-toc-imt-ne.svg)

- **In the Beginning Was the LLM**
- **Agentic AI**
- **Reasoning Loop**

---
<!-- --------------------------------------------------------------- -->

## At the Heart of LLMs - Neural Networks

### The Perceptron:

<div class="line">
<div class="one2">


$$\mathit{if:}  \quad \left( p_1 \cdot x + p_2 \cdot y > b \right)$$

Parameters:

- weights: $p_1, p_2$ 
- a threshold: $b$

</div>
<div class="one2">

![width:400](../figs/perceptron-example.svg)

</div>
</div>

> The great data-science problem: classification

---
<!-- --------------------------------------------------------------- -->

## At the Heart of LLMs - Neural Networks


### The Perceptron:

<div class="line">
<div class="one2">

![width:400](../figs/perceptron.svg)

</div>
<div class="one2">

![width:400](../figs/perceptron-example.svg)

</div>
</div>

> 1 neuron: at least 2 weights and one hyperparameter: the activation function


---
<!-- --------------------------------------------------------------- -->

## At the Heart of LLMs - Neural Networks

<br />

### A Neural Network

![width:500](../figs/neural-net.svg)



**The Quality of the Prediction Depends on:** 

<div class="line">
<div class="one2">

- Training data
- Size

</div>
<div class="one2">

- Layer structure
- Propagation algorithm

</div>
</div>

---
<!-- --------------------------------------------------------------- -->

## At the Heart of LLMs - Neural Networks


### At Runtime (Inference):

**The number of neurons determines:**

- the number of weights (size)
- the number of computations (at least 1 op. per neuron)

<br />

**Structuring the problem enables GPU usage:**

- Parallelization of computations per layer
- Floating-point computations

---
<!-- --------------------------------------------------------------- -->

## At the Heart of LLMs - Neural Networks

### The Objective:

<br />

**Implement an attention mechanism: Transformer**

_i.e.:_ Being able to integrate huge contexts.

<br />

**Predict the next "piece" of a sentence:** _token_

"he <em>|</em>said <em>|</em>no <em>|</em>with <em>|</em>the <em>|</em>head <em>|</em>but <em>|</em>he <em>|</em>said <em>|</em>yes <em>|</em>with <em>|</em>the <em>|</em>?.."

<br />

**Iterate as many times as necessary.**


---
<!-- --------------------------------------------------------------- -->

## At the Heart of LLMs - Neural Networks

<div class="line">
<div class="one2">

### ChatGPT-3 (Nov. 2022):

- **Objective:** (re)produce text
- _175 billion_ parameters
(with iterative growth)
- _The data:_ the web (80%), books (16%), and Wikipedia (3%)
- **Result:** a well-formed answer based on word association
(the most likely one)

</div>
<div class="one2">

![width:400](../figs/gpt-architecture.png)

</div>
</div>


---
<!-- --------------------------------------------------------------- -->

## Open-Source LLM Galaxy

### Open-Source Software and Open-Weight Models.

- **Software:** Ollama - OpenCode - OpenClaw - Hermes ...
- **Models:**
    - google `gemma` - meta `llama`
    - Chinese: `deepseek`, `qwen`
    - huggingface: hub for open source and open models.

---
<!-- --------------------------------------------------------------- -->

## Open-Source LLM Galaxy - Ollama

- An LLM and harness manager (in the terminal)
- A Python API.

<br />


Command     |       Usage  
-------------|-------------------------
ollama run <model>  | Run a model in chat mode (loads it if needed).
ollama ls           | List the models on the machine.
ollama ps           | List the running models.
stop / rm / ...     | Unload, delete a model, and more

---
<!-- --------------------------------------------------------------- -->

![bg](../style/bg-toc-imt-ne.svg)

- In the Beginning Was the LLM
- **Agentic AI**
- Reasoning Loop

---
<!-- --------------------------------------------------------------- -->

## Agentic AI - or - LLMs That Act

### Agent vs. Agentic AI

- An **AI agent** is an artificial intelligence program that can make decisions, pursue goals, and take actions independent of humans (Wikipedia, 2026).
- **Agentic AI** refers more specifically to an LLM-based program capable of acting on the system.

### Concretely, Agentic AI

Writes to files - runs commands in a terminal

<br />

> And the terminal opens the door to every window...


---
<!-- --------------------------------------------------------------- -->

## Agentic AI with Ollama

### Connect an LLM

```python
import ollama

gen= ollama.generate(
    model='cloud-medium',
    prompt="Who wrote Le Cancre?"
)

print(gen.response)
```

---
<!-- --------------------------------------------------------------- -->

## Agentic AI with Ollama

### Prompt engineering

- Generate an appropriate answer
- In an expected format, making information extraction easier.

<br />
<br />

**Example:** Find an effective command to execute.


---
<!-- --------------------------------------------------------------- -->

## Agentic AI with Ollama

<br />

### Prompt Engineering - Context

- _prompt_: the prompt includes the elements needed to answer a request.
- _system_: instructions that frame the generated answers: expected answer type, role, etc. (i.e., constants shared across several prompts).

**In code:**

```python 
gen= ollama.generate(
    model= 'gemma4:cloud',
    system= "Dialogue between a systems expert, short answers.",
    prompt= request
)
```

**In the run environment:** `/show system`, `/set system`, 


---
<!-- --------------------------------------------------------------- -->

## Agentic AI with Ollama

### Prompt Engineering - From Parameters to Models

- **Tune the randomness of generation:**
    - _temperature_: creativity between 0 and 1
    - _top_p_: bound on the probabilities of kept tokens
    - _top_k_: number of tokens kept in the random choice
- Control the size of requests / responses
    - _num_ctx_: window size (input + output tokens).
    - _num_predict_: maximum number of generated tokens.

---
<!-- --------------------------------------------------------------- -->

## Agentic AI with Ollama

### Interpret the Answer.

**The difficulty:** <br />Extracting the information from the response (i.e., the command to execute).

1. Use the prompt to constrain the answer to the strict minimum.
2. Parse it. 

**In Python:**

- String operations: `find`, `split`, ...
- Beyond that: pattern-based regular expressions

```python
# Search for an integer or decimal number (with . or ,)
match = re.search(r'-?\d+(?:[.,]\d+)?', text)
```

---
<!-- --------------------------------------------------------------- -->

## Agentic AI - Harness

<br />

**Vocabulary:**

- An **agent harness**, also known as **agent scaffolding**, is the software infrastructure surrounding a large language model (LLM) that enables it to operate as an **AI agent**.

<br />

**Agentic AI also includes**

- Network infrastructure (connecting an LLM, its harness, potentially tools...)
- Protocol layer for interconnections:
    * **RAG** knowledge base; **skill** harness modules; **MCP** / **A2A** protocols for describing and interconnecting agents

---
<!-- --------------------------------------------------------------- -->

![bg](../style/bg-toc-imt-ne.svg)

- In the Beginning Was the LLM
- Agentic AI
- **Reasoning Loop**


---
<!-- --------------------------------------------------------------- -->

## Reasoning Loop - Limits of LLMs

<br />

#### The core of large models is **predicting the next word** <br />by learning statistical patterns from massive amounts of text data. <br />It outputs fluent answers that appear logical, but it does **not truly understand concepts** such as "gravity" or "apple";<br /> it only masters the co-occurrence patterns between words

<br />
(deepseek 2026 : "What is Thinking in Artificial Intelligence ?")

<br />
<br />
<br />

> **The strength:** a massive amount of text data:
> $\rightarrow$ a potentially huge context

---
<!-- --------------------------------------------------------------- -->

## Reasoning Loop - Chain-of-Thought


<br />
<br />

#### In order to make outputs appear more "intelligent," technologies such as chain-of-thought have been developed. They guide models to **write out step-by-step reasoning** processes **before giving an answer**.

<br />

(deepseek 2026 : "What is Thinking in Artificial Intelligence ?")

<br />
<br />
<br />

> **Understanding:** seek to enrich the context with factual elements<br />before actually generating the answer.

---
<!-- --------------------------------------------------------------- -->

## Reasoning Loop - Simulating a Reasoning Process

**Founding article:** Wei, J., Wang, X., Schuurmans, D., Bosma, M., Ichter, B., Xia, F., Chi, E., Le, Q., & Zhou, D. _Chain-of-thought prompting elicits reasoning in large language models._ Advances in Neural Information Processing Systems<br /> (NeurIPS 2022)

<br />
<br />

- Enrich the prompt with step-by-step reasoning <br /> *$\rightarrow$* improves the generated answer

---
<!-- --------------------------------------------------------------- -->

## Reasoning Loop - Basic Solution

_INPUT:_ a request - a connector to an LLM

1. Ask the LLM to list the steps to solve the request<br />(making clear that it must not answer it directly).
2. For each step in the list: 
    - ask the LLM to work on it
    - enrich the context with the result
3. ask the LLM to concatenate an answer

_OUTPUT:_ the response

---
<!-- --------------------------------------------------------------- -->

## Reasoning Loop - For the Command Executor

_INPUT:_ a request - a connector to an LLM

1. Ask the LLM to list the possible commands that answer the request.
2. Ask the LLM to select the most relevant command for the request
3. Execute the command.

_OUTPUT:_ none


---
<!-- --------------------------------------------------------------- -->

<br />
<br />

![bg](../style/bg-toc-imt-ne.svg)

- **In the Beginning Was the LLM**
- **Agentic AI**
- **Reasoning Loop**

<br />

> Exercise: apply it to 421
