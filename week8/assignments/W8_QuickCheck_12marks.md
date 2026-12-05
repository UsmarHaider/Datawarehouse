# Week 8 Quick Check — Agentic BI

**12 marks · 15 minutes · individual · closed book · on paper**

Name: ________________________    Roll no: ________________________

Answer in two or three sentences each. Full marks need the *reason*, not the
label. Figures you need are given; you do not need a calculator.

---

**1. (2 marks)** An agent has four parts. Name them, and say which one is the
part most people wrongly think *is* the agent.

<br><br><br>

**2. (2 marks)** In March, PakFreight's cost per kilogram rose from 8.3090 to
8.3820. Rail went from 8.7553 to 9.4187 per kg, but **Marine and Road both got
cheaper**. Explain how the total can rise when two of the three modes fell.

<br><br><br>

**3. (2 marks)** An agent computes each mode's contribution as
`share_mar × rate_mar − share_feb × rate_feb`. The parts sum exactly to the
observed move, and it reports: *"Road drove the rise, contributing +0.6645 per
kg."* Road's rate **fell** by 0.8014 per kg. Why is the agent's answer not an
explanation, even though its arithmetic is correct?

<br><br><br>

**4. (2 marks)** Changing one join from `LEFT` to `INNER` on `DimRoute` drops 14
rows and moves cost per kilogram from 8.3820 to 8.3812 — about eight
ten-thousandths. Those 14 rows carry 195,150 kg. Why is this *more* dangerous
than a change that moved the number a lot?

<br><br><br>

**5. (2 marks)** The volume floor is enforced inside `query_measure()` rather
than written into the agent's instructions. Give the reason, and say what the
agent does when no slice clears it.

<br><br><br>

**6. (2 marks)** March has 14 rows with `RouteKey = -1` and 7 rows with
`StatusKey = -1`, and no row has both. A student's report says *"21 rows could
not be attributed to a lane."* State what is wrong with that sentence and what
the correct statement is.

<br><br><br>

---

*Total: 12*
