# Traceframe

An AI agent skill for inspecting interfaces, explaining how they work and rebuilding them in runnable stages. Give it a screenshot, image set, recording or live URL.

## Install with npx

With Node.js and Git installed, run this in your project directory and follow the [Skills CLI](https://github.com/vercel-labs/skills) prompts to choose your agent.

```sh
npx skills add KamikazePC/traceframe --skill reconstruct
```

For a project install targeting Codex without prompts, run this instead.

```sh
npx -y skills add KamikazePC/traceframe --skill reconstruct -a codex -y
```

![Live monitor switch in the worked example](skills/reconstruct/example/rebuild/2.png)

## Use the skill

Follow the [setup guide](skills/reconstruct/README.md#setup) for capture dependencies. Start a new agent session in your project. In Codex, try this prompt.

> $reconstruct Inspect the attached reference. Cite the evidence for each finding, show each build stage and test the result against the original.

## Explore the example

Open [the stage viewer](skills/reconstruct/example/index.html) in a browser from the downloaded repository. It includes four runnable stages and a comparison report. Browse the [evidence ledger](skills/reconstruct/example/claims.json) and [stage source](skills/reconstruct/example/stages.json) directly on GitHub.

The agent writes the recreation and assesses evidence. Python scripts record observations, compare pixels and validate citation structure. A screenshot alone cannot establish which framework or design tool produced it. Inferences need confidence, reasons and alternatives.

## Run the offline checks

```sh
python -B skills/reconstruct/scripts/test.py
```

See the [full guide](skills/reconstruct/README.md) for supported inputs, commands, limitations and primary references. Review captures for sensitive data before sharing them.

## License

[MIT License](LICENSE) © 2026 KamikazePC.
