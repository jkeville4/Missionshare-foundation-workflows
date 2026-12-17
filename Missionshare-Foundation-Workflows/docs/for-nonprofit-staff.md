# A guide for nonprofit staff

This page is for program staff, managers and executive directors. No technical background is needed.

## What is this?

A free, public library of written-down procedures for paperwork that nonprofits do every day: taking in a family's food pantry form, checking a rental assistance packet, pulling together a funder report, writing a donation thank-you letter. Each procedure, called a **workflow**, describes:

- which documents it reads (an intake form, a pay stub, a lease, a grant agreement),
- which pieces of information it pulls out (household size, income, dates, amounts),
- which checks it runs (for example, "a household has at least one person"),
- what an AI assistant must **never** do on its own (for example, "never turn away a household seeking food"), and
- how the result is laid out for a staff member to review.

There are 176 numbered workflows. Browse them in the [workflow catalog](catalog/README.md).

## What it is not

- **Not an app you can log into.** These are specifications: detailed written instructions in a computer-readable format. A tool, a volunteer developer or a software provider uses them to do the work.
- **Not a replacement for staff judgment.** Every workflow is designed so that a person reviews the result and makes the decision.
- **Not tested with real clients yet.** The workflows were checked with made-up documents only. Expect to test and adjust them before relying on them.
- **Not legal, tax or benefits advice.**

## Why might it help?

If your staff spend hours re-typing information from forms into another system, checking whether a packet is complete, or assembling the same report every quarter, a workflow here may describe that job already. A developer can use it as a ready-made starting point instead of designing from scratch, and you can see exactly what the AI is told to do and not do.

## What it costs

Nothing. The workflows are published under the Apache License 2.0, which lets anyone use, change and share them for free, including inside other software. Using an AI model to run them may have its own cost, depending on which model you choose; some can run on your own computer.

## Questions to ask before using any workflow

1. **Does the workflow match how our program actually works?** Read its page in the catalog. If a rule or field is wrong for your program, it needs to be changed, and we would like to hear about it.
2. **Where will our clients' information go?** If documents are sent to an AI service run by another company, make sure your consent forms, privacy policy and funder agreements allow it. For the most sensitive programs (health, domestic violence, legal aid, immigration), prefer an AI model that runs on your own computers.
3. **Who reviews the results?** Name the staff role that approves each record, and make sure they have time to do it properly.
4. **How will we know it works?** Try it on a set of past cases (with identifying details removed) and compare the results with what your staff entered.
5. **What happens when it is wrong?** Decide how staff correct a record and how you will report problems.

## How to give feedback

You do not need to write code to help. If you see a workflow that is wrong, missing a safeguard, or out of date with a funder's or government's current rules:

- open an issue on this repository using the "Correct a workflow" form, or
- ask someone who uses GitHub to open one for you.

Say which workflow (for example "WF-012"), what is wrong, and how your program handles it. Please do not include any client's real information.

## Words used in this repository

| Word | Meaning |
| --- | --- |
| Workflow | One written-down procedure, numbered WF-001 to WF-176 |
| Contract | The computer-readable file that describes a workflow |
| Pack | A group of related contracts (intake, grants and reporting, community outreach, affordable housing) |
| Field | One piece of information pulled from documents, such as a date or an amount |
| Validation rule | An automatic check on the fields, such as "income cannot be negative" |
| "Never" rule | Something the AI step must not do on its own |
| Review screen | Where a staff member checks and approves the result |
| Micros | How amounts are stored: millionths of a dollar, so $1,200.00 is written 1200000000. It avoids rounding errors in reports. |
| Synthetic | Made up for testing; not about a real person |
