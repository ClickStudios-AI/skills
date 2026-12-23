# Evals

Requests that show whether the skills behave as written. For maintainers only: nothing here is packaged or installed.

## Why

A skill is plain text, and plain text drifts. The unit tests check the files. These scenarios check what the customer sees: which specialist answers, what it asks, when it shows the cost and what it refuses.

## What is here

- [scenarios.md](scenarios.md): one request per skill (two for the guide, the producer and the scriptwriter, three for the ad spy and the video editor, four for the director, eight for the reviewer), a few of them in other languages, the expected behavior and how to score it.
- [triggers.json](triggers.json): short requests with the skill that should answer each one. `null` means no skill of this package should answer.

## How to run a round

There is no automatic runner. A round is run by hand:

1. Install the branch under test in a fresh assistant session, with the Click Studios connection on a test account.
2. Send each request of `scenarios.md` in its own new conversation. Do not generate anything: answer "no" when the skill asks to spend credits, unless the scenario says otherwise.
3. Score each scenario as pass, partial or fail, using its own rubric.
4. For `triggers.json`, send each request in a new conversation and note which skill was loaded.
5. Record the commit, the date, the assistant and model used, and the scores in the pull request.

Run a round before publishing any change to what a skill does, on at least two assistants (Claude and ChatGPT), because customers use both, and with at least two requests in languages other than English.

## When to add a scenario

- A customer or a test shows a wrong behavior: write the scenario first, then fix the skill.
- A new skill ships: at least one scenario and three trigger requests, or the tests fail.
- A boundary between two skills changes: add the request that sits on the boundary to `triggers.json`.

Test what the customer sees. Do not test wording.
