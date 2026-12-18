# Client Notice: Planted Model Races Will Be Sent Back (2026-12-17)

Source: Client Fellow Guide (`planted_model_races_fellow_guide.html`), distributed 2026-12-17.

## Exact Client Notice (Binding Ban)

> Heads up: "planted model race" tasks will be sent back.
>
> We keep seeing one task template. The data is generated, the inputs tell the solver how to pick a model, a formula the author planted wins in each stream, and the streams are added up against a line. Tasks built this way will be sent back.
>
> Changing the industry, the selection method, the formula, or adding more streams doesn't fix it. Reusing the setup as a template, your own or a shared one, comes back too.
>
> Before you submit, ask yourself two questions:
> 1. **Did I generate the data the answer depends on, using a formula I chose?**
> 2. **Does the winning model come from a contest I set up so my formula wins?**
>
> If either answer is yes, rebuild the task before submitting.

## What the Banned Pattern Looks Like

1. **Generate the data from a planted formula:** Author code writes outcome columns from a chosen formula (a kink, a window, a decay, or a planted econometric specification) so that one specific formula wins.
2. **Tell the solver how a model wins:** A rule file (or only the reference answer) sets up a contest (lowest holdout RMSE/MAPE/Brier/deviance, BIC, cross-validation, or diagnostic tests) so the author's planted formula wins.
3. **Repeat across streams:** The same model-selection race repeats stream by stream.
4. **Sum against a line:** Streams are added up and compared against a budget or threshold.

## Mechanical Enforcement

`template_check.py` blocks any shipped governing document, design note, or answer block that sets up a model-selection contest (`template.planted_model_race_contest`).
