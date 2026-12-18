# Discovery input and provenance

A fresh model session received only the mathematical problem and the prompt below. It had no access to the proposed bounds, other implementations, repository or web. The task specified which exponents to test. This records how the discovery program was obtained. It gives no evidence of priority.

Model gpt-6.3-astra, reasoning effort medium, codex-cli 0.177.3.

| Item | SHA-256 |
|---|---|
| Original prompt before redacting a private naming restriction | `45dc314539d0b0b103372febaa68508b5c666e323e5a4e4b4386c33d4a287c5d` |
| entropy-family.txt | `bf14338b8dcde2c7d23497ba0be7c9a0443dcd977361e7a73e06abcddd42c469` |
| entropy_discovery.py | `3beccd5770314abd3b56031b1d93b48242383086642ecd7d1a73c87b0d7b18c2` |

```text
You are working alone on one task. Everything you need is in your working folder, /work; nothing outside it is
available to you, and you don't need it. Don't go looking for other files, earlier work, or anything on the web.

Files you were given (copies, in /work):
- /work/entropy-family.txt

## Task: Infer optimal interface entropy dissipation for even Burgers entropies

Independently discover and certify the least r satisfying the stated interface condition in entropy-family.txt, for each p in 2,4,6. Output a single standalone readable Python 3.12 standard-library file entropy_discovery.py with the mathematical derivation and precise trust boundary in the module docstring. No hints or existing procedures are supplied. Do not use any network, external packages, subworkers or other files except local scratch in the clean room. [Private naming restriction omitted.] No public posting, private paths or secrets.

Goal is automatic sharp-bound discovery including provably worst state pairs. Derive the optimization problem from the formulas. Show why every case and branch of the original real semantics is covered, including zeros, equal states, endpoints and sign orientations. Use exact rational or real algebraic arithmetic. Generate checkable certificates of the optimal value, numerically isolating any algebraic answers to width <= 10^-12, with exact tests establishing global optimality, parameter necessity and sufficiency. Show how to obtain rational violating states for any rational smaller r, with exact original-expression replay. Keep discovery independent of hardcoded thresholds and oracle answers. Prefer a general method for even p with p=2,4,6 as the required validation, avoid conjectural generalizations. Keep the code as simple as practical. Include usage, deterministic JSON output, self-tests and clear limitations. No formal verification or novelty claims. A negative result with an explicit obstruction is better than an unsupported claim.


## Output
Write your result to /work/entropy_discovery.py. That file is the only thing that is kept and read afterwards. If you can't
finish, still write it, saying what you did and what is missing.

When you're done, reply with two or three sentences on what you produced.
```
