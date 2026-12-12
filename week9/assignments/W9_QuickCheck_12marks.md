# Week 9 — Quick check

**12 marks · 15 minutes · on paper · individually · closed book**

Answer in the space given. Short answers. A number with no unit scores nothing.

---

**1. (2 marks)**
A model is given a JSON schema and its reply is constrained to match it. The
reply comes back valid.

Name one thing that is now guaranteed, and one thing that is not.

&nbsp;

---

**2. (2 marks)**
`DimCustomer` has 47 rows for 40 customers, and `CustomerKey` is durable — one
key per customer, unchanged when an attribute changes.

A plan asks for kilograms by `DimCustomer.HQProvince` for March and carries no
`as_of`.

(a) What does the engine do? (1)
(b) The answer's total is exactly right. Say in one sentence why that makes it
worse, not better. (1)

&nbsp;

---

**3. (2 marks)**
Two systems both get the `as_of` rule right 95% of the time. In one it is a
sentence in the prompt; in the other it is four lines in `validate.py`.

They score the same on the gold set. Say which one you would ship, and why —
without using the word *safety*.

&nbsp;

---

**4. (2 marks)**
*"How much did the Electronics sector ship in March?"* The expected answer is
**412,400 kg on 28 rows**. A correct-looking pipeline returns **no rows**.

(a) What happened? (1)
(b) Your narrator writes *"PakFreight shipped nothing for Electronics in
March."* What exactly is wrong with that sentence, as a sentence? (1)

&nbsp;

---

**5. (2 marks)**
These two paragraphs were written from the same correct table:

> **A.** *"Costs rose across the network, with every mode contributing to the
> 0.0730 per kilogram increase."*

> **B.** *"Punjab remains our largest province at 7,344,400 kg, down 2.9% as
> customers shifted freight to Sindh."*

A critique call catches one of them and misses the other.

(a) Which does it catch, and what in the table gives it away? (1)
(b) Why can it not catch the other one? (1)

&nbsp;

---

**6. (2 marks)**
Your system answers 24 questions, 4 calls each, 3 runs. The system prompt is
about 2,000 tokens and is identical on every call.

(a) How many calls is that? (1)
(b) `cache_read_input_tokens` comes back as 0 on every call. Name one thing
that would cause it, and say what it costs you. (1)

&nbsp;

---

*Marks: 12. Feeds the Hands-on Exercises component against CLO4 and CLO5.*
